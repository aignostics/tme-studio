"""Load OpenTME readout tables, settings and per-slide files from Hugging Face."""

import munch
import pandas as pd
from huggingface_hub import hf_hub_download

from . import config, utils
from .data_classes import TableSpec


def download(filename: str, token: str | None = None) -> str:
    """Download a file from the OpenTME dataset, or take it from the local cache.

    Args:
        filename: Path of the file in the dataset repository.
        token: Hugging Face access token. Without one, or with an empty string, the token
            stored by `hf auth login` is used.

    Returns:
        Local path of the downloaded file.
    """
    return hf_hub_download(
        repo_id=config.REPO_ID,
        filename=filename,
        repo_type="dataset",
        revision=config.REVISION,
        token=token or None,
    )


def load_table(
    table: config.Table,
    indication: str = config.DEFAULT_INDICATION,
    token: str | None = None,
    columns: list[str] | None = None,
    nrows: int | None = None,
) -> pd.DataFrame:
    """Load a readout table of one indication.

    Args:
        table: The table to load.
        indication: The indication, one of `config.INDICATIONS`.
        token: Hugging Face access token, see `download`.
        columns: Only load these columns. Saves memory on large tables such as the cell
            neighborhood stats.
        nrows: Only load the first `nrows` rows, e.g. to preview a large table.

    Returns:
        The table in long format: one row per slide and combination of its key columns.
    """
    path = download(config.TABLE_FILE.format(indication=indication, table=table), token)
    return pd.read_csv(path, usecols=columns, nrows=nrows)


def load_curated_features(indication: str = config.DEFAULT_INDICATION, token: str | None = None) -> pd.DataFrame:
    """Load the four curated feature tables of one indication into one table.

    Args:
        indication: The indication, one of `config.INDICATIONS`.
        token: Hugging Face access token, see `download`.

    Returns:
        One row per slide and curated feature, with columns FEATURE, VALUE, UNIT, DESCRIPTION and
        DATA_SOURCE. Pivot it to one row per slide with `to_wide(df, values=VALUE, columns=FEATURE)`.
    """
    return pd.concat(
        [load_table(table, indication=indication, token=token) for table in config.CURATED_TABLES],
        ignore_index=True,
    )


def load_model_variables(token: str | None = None) -> munch.Munch:
    """Load the output classes of the HETA models from `settings/model_variables.yaml`.

    Args:
        token: Hugging Face access token, see `download`.

    Returns:
        The class names, keyed by class type, e.g. "cell_cls" or "tissue_cls".
    """
    return utils.load_munch(download(config.MODEL_SETTINGS_FILENAME, token))


def load_table_specs(token: str | None = None) -> dict[str, TableSpec]:
    """Load the description of each readout table from `settings/tme_features.yaml`.

    Args:
        token: Hugging Face access token, see `download`.

    Returns:
        The key columns and features of each table, keyed by table name.
    """
    return utils.load_features(download(config.FEAT_SETTINGS_FILENAME, token))


def download_per_slide_file(
    slide: str,
    filename: str,
    indication: str = config.DEFAULT_INDICATION,
    token: str | None = None,
) -> str:
    """Download a per-slide file, such as a thumbnail from `config.THUMBNAIL_FILES`.

    Args:
        slide: The slide's TCGA file name.
        filename: Name of the file in the slide's folder.
        indication: The indication of the slide.
        token: Hugging Face access token, see `download`.

    Returns:
        Local path of the downloaded file.
    """
    return download(config.PER_SLIDE_FILE.format(indication=indication, slide=slide, filename=filename), token)


def to_wide(df: pd.DataFrame, values: str, columns: str | list[str], index: str = config.SLIDE_ID) -> pd.DataFrame:
    """Pivot a long-format table to one row per slide.

    Example:
        `to_wide(cell_aggregates, values="CELL_DENSITY", columns="CELL_TYPE")` gives one column per cell
        type, holding its density.

    Args:
        df: The long-format table.
        values: The value column to spread over the new columns.
        columns: The key column(s) whose values become the new column names. With several key
            columns, the new column names join their values with " | ".
        index: The column identifying a row of the result.

    Returns:
        The wide table, indexed by `index`.
    """
    # Unlike pivot_table, pivot raises on duplicate keys instead of silently averaging them.
    wide = df.pivot(index=index, columns=columns, values=values)  # ruff: ignore[pandas-use-of-dot-pivot-or-unstack]
    if isinstance(wide.columns, pd.MultiIndex):
        wide.columns = pd.Index([" | ".join(map(str, column)) for column in wide.columns])
    wide.columns.name = None
    return wide
