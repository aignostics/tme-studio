"""Helper module to select a feature from a long-format readout table using marimo UI functions."""

from typing import Any

import marimo as mo
import pandas as pd

from aignostics_tme_studio.utils import data_loading
from aignostics_tme_studio.utils.data_classes import Feature, TableSpec
from aignostics_tme_studio.utils.ui_constants import ALL_OPTION_LABELS, DROPDOWN_LABELS, FEATURE_DROPDOWN


def _dropdown_label(key: str) -> str:
    """Get the label of the dropdown for a key column.

    Returns:
        The label from `DROPDOWN_LABELS`, or one derived from the column name.
    """
    return DROPDOWN_LABELS.get(key, f"Select {key.lower().replace('_', ' ')}")


def _value_label(key: str, value: object) -> str:
    """Get the label of a selected value; the "all" option has value None.

    Returns:
        The label shown in the dropdown for the value.
    """
    if value is None:
        return ALL_OPTION_LABELS.get(key, "All")
    return str(value)


class FeatureSelector:
    """Select one feature of a long-format readout table, for every value of one key column.

    The selector renders a dropdown to select a feature, and one dropdown for every key column of the
    table except `x_key`, filled with the values found in the table. Given the selected values,
    `extract_feature_columns` returns one row per slide and one column per value of `x_key`.

    Example:
        The table `tissue_segmentation_cell_aggregates` has key columns TISSUE_TYPE and CELL_TYPE.
        With `x_key="CELL_TYPE"`, the selector renders a feature dropdown and a tissue type dropdown.
        When the user selects "Cell density" and "Stroma", `extract_feature_columns` returns the
        density of every cell type in stroma: one column per cell type.

        With `overall=("TISSUE_TYPE", cell_aggregates)`, the tissue type dropdown gets an extra option
        "All tissue types", which takes the values from `cell_aggregates`, the same measurements over
        the whole slide.
    """

    def __init__(
        self,
        df: pd.DataFrame,
        spec: TableSpec,
        x_key: str,
        overall: tuple[str, pd.DataFrame] | None = None,
        defaults: dict[str, Any] | None = None,
    ) -> None:
        """Init feature selector.

        Args:
            df: The long-format table to select from.
            spec: The description of the table: its key columns and features.
            x_key: The key column whose values become the columns of the extracted table,
                e.g. "CELL_TYPE" to plot one distribution per cell type.
            overall: Optional pair of a key column and a table holding the same measurements as `df`
                aggregated over all values of that key column. Adds an option to select all values.
            defaults: Initially selected value per key column, and the column of the initially selected
                feature under key `FEATURE_DROPDOWN`. Without one, the first value is selected.

        Raises:
            ValueError: If `x_key` or the key column of `overall` is not a key column of the table.
        """
        if x_key not in spec.keys:
            msg = f"{x_key} is not a key column of the table. Key columns: {spec.keys}."
            raise ValueError(msg)
        if overall is not None and overall[0] not in spec.keys:
            msg = f"{overall[0]} is not a key column of the table. Key columns: {spec.keys}."
            raise ValueError(msg)

        self.df = df
        self.spec = spec
        self.x_key = x_key
        self.overall = overall
        self.defaults = defaults or {}
        self.dropdown_keys = [key for key in spec.keys if key != x_key]
        self.dropdowns = self._create_dropdowns()

    def render_dropdowns(self) -> mo.ui.batch:
        """Render dropdowns.

        Returns:
            Marimo batch holding all dropdowns, one per line.
        """
        text = "<br>".join([f"{{{key}}}" for key in self.dropdowns])
        return mo.md(text).batch(**self.dropdowns)

    def extract_feature_columns(self, grouping: pd.Series | None = None, **dropdown_args) -> pd.DataFrame:
        """Extract the selected feature, one column per value of `x_key`.

        Args:
            grouping: Optional group of each slide, indexed by slide ID (TCGA file name). Added as a
                column named after the series, to group the data by in plots. Slides without a
                group get N/A.
            **dropdown_args: Values selected by the user with the dropdowns created by
                `render_dropdowns()`.

        Returns:
            One row per slide and one column per value of `x_key`, plus the grouping column if given.
        """
        feature: Feature = dropdown_args[FEATURE_DROPDOWN]
        df = self._select_rows(dropdown_args)
        wide = data_loading.to_wide(df, values=feature.column, columns=self.x_key)
        if grouping is not None:
            wide = wide.join(grouping)
        return wide

    def describe_selection(self, **dropdown_args) -> str:
        """Describe where the selected values come from, e.g. to show in a plot subtitle.

        Returns:
            The value column and the selected value of every key column,
            e.g. "CELL_DENSITY, TISSUE_TYPE = Stroma".
        """
        feature: Feature = dropdown_args[FEATURE_DROPDOWN]
        selection = [f"{key} = {_value_label(key, dropdown_args[key])}" for key in self.dropdown_keys]
        return ", ".join([feature.column, *selection])

    def _select_rows(self, dropdown_args: dict[str, Any]) -> pd.DataFrame:
        """Select the rows matching the value selected for every key column.

        Returns:
            The rows of the selected values, from the overall table if "all" was selected.
        """
        df = self.df
        keys = self.dropdown_keys
        if self.overall is not None and dropdown_args[self.overall[0]] is None:
            df = self.overall[1]
            keys = [key for key in keys if key != self.overall[0]]

        mask = pd.Series(True, index=df.index)
        for key in keys:
            mask &= df[key] == dropdown_args[key]
        return df[mask]

    def _create_dropdowns(self) -> dict[str, mo.ui.dropdown]:
        """Create dropdowns to select the feature and a value for each key column but `x_key`.

        Returns:
            The feature dropdown and one dropdown per key column but `x_key`, keyed by
            `FEATURE_DROPDOWN` and the key column.
        """
        features = {feature.name: feature for feature in self.spec.features}
        default_feature = next(
            (feature.name for feature in self.spec.features if feature.column == self.defaults.get(FEATURE_DROPDOWN)),
            next(iter(features)),
        )
        dropdowns = {
            FEATURE_DROPDOWN: mo.ui.dropdown(
                options=features, label=_dropdown_label(FEATURE_DROPDOWN), value=default_feature
            )
        }
        for key in self.dropdown_keys:
            options: dict[str, Any] = {}
            if self.overall is not None and key == self.overall[0]:
                options[_value_label(key, None)] = None
            options |= {_value_label(key, value): value for value in sorted(self.df[key].dropna().unique())}

            default = _value_label(key, self.defaults[key]) if key in self.defaults else next(iter(options))
            dropdowns[key] = mo.ui.dropdown(
                options=options, label=_dropdown_label(key), value=default, allow_select_none=False
            )
        return dropdowns
