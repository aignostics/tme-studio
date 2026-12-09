"""Unit tests for data_loading.py."""

from pathlib import Path

import pandas as pd
import pytest

from aignostics_tme_studio.utils import config, data_loading

SLIDE = "TCGA-XX-0001-01Z-00-DX1"
INDICATION = "lung_cancer"
LYMPHOCYTE = "Lymphocyte"
STROMA = "Stroma"
CELL_DENSITY = "CELL_DENSITY"


class FakeHub:
    """Stand-in for `hf_hub_download`: records the requests and serves a small CSV for every file."""

    def __init__(self, directory: Path) -> None:
        """Serve files from `directory`."""
        self.directory = directory
        self.calls: list[dict] = []

    def __call__(self, **kwargs) -> str:
        """Record the request and serve a CSV naming the requested file.

        Returns:
            Path of the CSV.
        """
        self.calls.append(kwargs)
        path = self.directory / f"{len(self.calls)}.csv"
        pd.DataFrame({config.SLIDE_ID: [SLIDE], config.FEATURE: [kwargs["filename"]], config.VALUE: [1.0]}).to_csv(
            path, index=False
        )
        return str(path)


@pytest.fixture(name="hub")
def fixture_hub(tmp_path, monkeypatch) -> FakeHub:
    """Replace the Hugging Face download with a fake."""
    hub = FakeHub(tmp_path)
    monkeypatch.setattr(data_loading, "hf_hub_download", hub)
    return hub


@pytest.mark.unit
def test_load_table(hub) -> None:
    """Test that a table is downloaded from the configured revision of the dataset and read."""
    df = data_loading.load_table(config.Table.CELL_AGGREGATES, indication=INDICATION, token="secret")  # ruff: ignore[hardcoded-password-func-arg]

    (call,) = hub.calls
    assert call["repo_id"] == config.REPO_ID
    assert call["repo_type"] == "dataset"
    assert call["revision"] == config.REVISION
    assert call["token"] == "secret"  # ruff: ignore[hardcoded-password-string]
    assert call["filename"] == f"data/{INDICATION}/combined_features/cell_aggregates_RUO.csv"
    assert list(df[config.SLIDE_ID]) == [SLIDE]


@pytest.mark.unit
def test_empty_token_uses_stored_token(hub) -> None:
    """Test that an empty token, as given by an empty marimo text field, is passed as None."""
    data_loading.load_table(config.Table.QC_STATS, token="")
    assert hub.calls[0]["token"] is None


@pytest.mark.unit
def test_load_table_columns(hub) -> None:
    """Test that only the requested columns are loaded."""
    df = data_loading.load_table(config.Table.CELL_NEIGHBORHOOD_STATS, columns=[config.SLIDE_ID])
    assert list(df.columns) == [config.SLIDE_ID]


@pytest.mark.unit
def test_load_table_nrows(hub) -> None:
    """Test that only the requested number of rows is loaded."""
    df = data_loading.load_table(config.Table.CELL_NEIGHBORHOOD_STATS, nrows=0)
    assert df.empty
    assert config.SLIDE_ID in df.columns


@pytest.mark.unit
def test_load_curated_features(hub) -> None:
    """Test that the four curated tables are loaded into one."""
    df = data_loading.load_curated_features()

    assert len(hub.calls) == len(config.CURATED_TABLES)
    assert all(table.value in feature for table, feature in zip(config.CURATED_TABLES, df[config.FEATURE], strict=True))


@pytest.mark.unit
def test_download_per_slide_file(hub) -> None:
    """Test that per-slide files are requested from the slide's folder."""
    data_loading.download_per_slide_file(SLIDE, config.WSI_THUMBNAIL, indication=INDICATION)
    assert hub.calls[0]["filename"] == f"data/{INDICATION}/per_slide_results/{SLIDE}/{config.WSI_THUMBNAIL}"


@pytest.mark.unit
def test_to_wide() -> None:
    """Test pivoting a long table to one row per slide, by one and by two key columns."""
    df = pd.DataFrame({
        config.SLIDE_ID: [SLIDE, SLIDE, "other"],
        config.CELL_TYPE: [LYMPHOCYTE, "Fibroblast", LYMPHOCYTE],
        config.TISSUE_TYPE: [STROMA, STROMA, STROMA],
        CELL_DENSITY: [1.0, 2.0, 3.0],
    })

    wide = data_loading.to_wide(df, values=CELL_DENSITY, columns=config.CELL_TYPE)
    assert wide.loc[SLIDE, LYMPHOCYTE] == pytest.approx(1.0)
    assert pd.isna(wide.loc["other", "Fibroblast"])

    wide = data_loading.to_wide(df, values=CELL_DENSITY, columns=[config.TISSUE_TYPE, config.CELL_TYPE])
    assert wide.loc["other", f"{STROMA} | {LYMPHOCYTE}"] == pytest.approx(3.0)
