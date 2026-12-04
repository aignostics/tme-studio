"""Unit tests for utils.py."""

import pytest
import yaml

from aignostics_tme_studio.utils import data_classes, utils


@pytest.mark.parametrize(
    ("hex_color", "expected_rgb"),
    [
        ("#FFFFFF", (255, 255, 255)),
        ("#000000", (0, 0, 0)),
        ("FF0000", (255, 0, 0)),
        ("#00FF00", (0, 255, 0)),
        ("0000FF", (0, 0, 255)),
    ],
)
@pytest.mark.unit
def test_hex_to_rgb(hex_color: str, expected_rgb: tuple[int, int, int]) -> None:
    """Test correct conversion of a hex color string to an RGB tuple."""
    assert utils.hex_to_rgb(hex_color) == expected_rgb


@pytest.mark.unit
def test_load_features(tmpdir) -> None:
    """Test that the table descriptions are loaded correctly."""
    config = {
        "tables": {
            "tissue_segmentation_cell_aggregates": {
                "description": "Cell count and density per tissue type and cell type.",
                "keys": ["TISSUE_TYPE", "CELL_TYPE"],
                "features": [
                    {"column": "CELL_COUNT", "name": "Cell count", "unit": None},
                    {"column": "CELL_DENSITY", "name": "Cell density", "unit": "cells/mm²"},
                ],
            }
        }
    }
    config_path = tmpdir / "features_config.yaml"
    with config_path.open("w", encoding="utf-8") as stream:
        yaml.dump(config, stream, allow_unicode=True)

    tables = utils.load_features(str(config_path))

    spec = tables["tissue_segmentation_cell_aggregates"]
    assert isinstance(spec, data_classes.TableSpec)
    assert spec.keys == ["TISSUE_TYPE", "CELL_TYPE"]
    assert [feature.column for feature in spec.features] == ["CELL_COUNT", "CELL_DENSITY"]
    assert str(spec.features[0]) == "Cell count"
    assert str(spec.features[1]) == "Cell density (cells/mm²)"
