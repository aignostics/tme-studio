"""Test module for the FeatureSelector element."""

from typing import Any, cast

import pandas as pd
import pytest

from aignostics_tme_studio.utils import column_selector, config, data_classes
from aignostics_tme_studio.utils.ui_constants import ALL_OPTION_LABELS, FEATURE_DROPDOWN

SLIDES = ["slide-1", "slide-2", "slide-3"]
CELL_TYPES = ["Carcinoma cell", "Lymphocyte", "Fibroblast"]
TISSUE_TYPES = ["Carcinoma", "Stroma"]
STROMA = "Stroma"
CELL_DENSITY = "CELL_DENSITY"
GROUP = "group"

CELL_COUNT_FEATURE = data_classes.Feature(column="CELL_COUNT", name="Cell count", unit=None)
CELL_DENSITY_FEATURE = data_classes.Feature(column=CELL_DENSITY, name="Cell density", unit="cells/mm²")
SPEC = data_classes.TableSpec(
    description="Cells per tissue type.",
    keys=[config.TISSUE_TYPE, config.CELL_TYPE],
    features=[CELL_COUNT_FEATURE, CELL_DENSITY_FEATURE],
)


def dropdown_values(selector: column_selector.FeatureSelector) -> dict[str, Any]:
    """Selected dropdown values, typed for keyword unpacking (marimo types them as `object`).

    Returns:
        The values of all dropdowns in the batch, keyed by dropdown name.
    """
    return cast("dict[str, Any]", selector.render_dropdowns().value)


def density(slide: int, tissue: int, cell: int) -> float:
    """Unique dummy density for a slide, tissue type and cell type.

    Returns:
        A number encoding the three indices.
    """
    return 100.0 * slide + 10.0 * tissue + cell


@pytest.fixture(name="ts_cells")
def fixture_ts_cells() -> pd.DataFrame:
    """Long-format table with one row per slide, tissue type and cell type."""
    rows = [
        {
            config.SLIDE_ID: slide,
            config.TISSUE_TYPE: tissue,
            config.CELL_TYPE: cell,
            "CELL_COUNT": 1,
            CELL_DENSITY: density(s, t, c),
        }
        for s, slide in enumerate(SLIDES)
        for t, tissue in enumerate(TISSUE_TYPES)
        for c, cell in enumerate(CELL_TYPES)
    ]
    return pd.DataFrame(rows)


@pytest.fixture(name="cells")
def fixture_cells() -> pd.DataFrame:
    """Long-format table with one row per slide and cell type, over the whole slide."""
    rows = [
        {config.SLIDE_ID: slide, config.CELL_TYPE: cell, "CELL_COUNT": 2, CELL_DENSITY: -1 - density(s, 0, c)}
        for s, slide in enumerate(SLIDES)
        for c, cell in enumerate(CELL_TYPES)
    ]
    return pd.DataFrame(rows)


@pytest.mark.unit
def test_dropdowns_from_data(ts_cells) -> None:
    """Test that there is a feature dropdown, and one dropdown per key column but `x_key`, with values from the data."""
    selector = column_selector.FeatureSelector(ts_cells, SPEC, x_key=config.CELL_TYPE)

    assert set(selector.dropdowns) == {FEATURE_DROPDOWN, config.TISSUE_TYPE}
    assert cast("Any", selector.dropdowns[config.TISSUE_TYPE]).options == {t: t for t in TISSUE_TYPES}
    values = dropdown_values(selector)
    assert values[FEATURE_DROPDOWN] == CELL_COUNT_FEATURE
    assert values[config.TISSUE_TYPE] == TISSUE_TYPES[0]


@pytest.mark.unit
def test_default_values(ts_cells) -> None:
    """Test that the defaults select the initial feature, by column, and the initial value of a key column."""
    selector = column_selector.FeatureSelector(
        ts_cells,
        SPEC,
        x_key=config.CELL_TYPE,
        defaults={FEATURE_DROPDOWN: CELL_DENSITY, config.TISSUE_TYPE: STROMA},
    )
    values = dropdown_values(selector)
    assert values[FEATURE_DROPDOWN] == CELL_DENSITY_FEATURE
    assert values[config.TISSUE_TYPE] == STROMA


@pytest.mark.unit
def test_extract_feature_columns(ts_cells) -> None:
    """Test that the selected feature is extracted with one column per value of `x_key`, for the selected tissue."""
    selector = column_selector.FeatureSelector(ts_cells, SPEC, x_key=config.CELL_TYPE)
    values = dropdown_values(selector) | {FEATURE_DROPDOWN: CELL_DENSITY_FEATURE, config.TISSUE_TYPE: STROMA}

    df = selector.extract_feature_columns(**values)

    assert list(df.index) == SLIDES
    assert sorted(df.columns) == sorted(CELL_TYPES)
    stroma = TISSUE_TYPES.index(STROMA)
    assert df.loc["slide-2", "Lymphocyte"] == density(1, stroma, CELL_TYPES.index("Lymphocyte"))
    assert selector.describe_selection(**values) == f"{CELL_DENSITY}, {config.TISSUE_TYPE} = {STROMA}"


@pytest.mark.unit
def test_overall_option(ts_cells, cells) -> None:
    """Test that the overall option is added, selected by default and takes the values from the overall table."""
    selector = column_selector.FeatureSelector(
        ts_cells,
        SPEC,
        x_key=config.CELL_TYPE,
        overall=(config.TISSUE_TYPE, cells),
        defaults={config.TISSUE_TYPE: None},
    )
    values = dropdown_values(selector) | {FEATURE_DROPDOWN: CELL_DENSITY_FEATURE}
    assert values[config.TISSUE_TYPE] is None

    df = selector.extract_feature_columns(**values)

    assert (df < 0).all().all()
    assert selector.describe_selection(**values).endswith(ALL_OPTION_LABELS[config.TISSUE_TYPE])


@pytest.mark.unit
def test_grouping_column_kept(ts_cells) -> None:
    """Test that the grouping is added as a column, with N/A for slides without a group."""
    selector = column_selector.FeatureSelector(ts_cells, SPEC, x_key=config.CELL_TYPE)
    grouping = pd.Series({"slide-1": "A", "slide-2": "B"}, name=GROUP)

    df = selector.extract_feature_columns(grouping=grouping, **dropdown_values(selector))

    assert GROUP in df.columns
    assert df[GROUP].isna().sum() == 1


@pytest.mark.unit
def test_invalid_x_key(ts_cells) -> None:
    """Test that a column that is not a key column cannot be the x variable."""
    with pytest.raises(ValueError, match="not a key column"):
        column_selector.FeatureSelector(ts_cells, SPEC, x_key=CELL_DENSITY)
