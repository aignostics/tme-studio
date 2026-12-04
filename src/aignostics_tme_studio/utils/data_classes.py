"""Data classes describing OpenTME features."""

from attr import dataclass


@dataclass
class Feature:
    """Feature: a value column of a readout table, with a readable name and unit."""

    column: str
    name: str
    unit: str | None

    def __str__(self) -> str:
        """Format feature as string, using name and unit.

        Returns:
            Label string, e.g. "Cell density (cells/mm²)" or "Region count".
        """
        label = self.name
        if self.unit is not None:
            label += f" ({self.unit})"
        return label


@dataclass
class TableSpec:
    """Description of a long-format readout table.

    Each row of the table holds one slide and one combination of values of the `keys` columns.
    """

    description: str
    keys: list[str]
    features: list[Feature]
