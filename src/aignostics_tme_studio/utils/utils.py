"""Helpers to load feature definitions from YAML and format their names and colors."""

import munch
import yaml

from .data_classes import Feature, TableSpec


def load_munch(path: str) -> munch.Munch:
    """Load a YAML file and return a Munch object.

    Returns:
        The parsed YAML content, attribute-accessible.
    """
    with open(path, encoding="utf-8") as stream:
        return munch.Munch(yaml.safe_load(stream))


def load_features(path: str) -> dict[str, TableSpec]:
    """Load the table descriptions from the OpenTME features file.

    The file holds a mapping `tables`, from table name to its description, key columns and
    value columns ("features").

    Returns:
        The description of each table, keyed by table name.
    """
    tables = load_munch(path)["tables"]
    return {
        name: TableSpec(
            description=table["description"],
            keys=list(table["keys"]),
            features=[Feature(**feature) for feature in table["features"]],
        )
        for name, table in tables.items()
    }


def hex_to_rgb(h: str) -> tuple[int, ...]:
    """Convert hexadecimal string to RBG tuple.

    Returns:
        R, G, B integer values.
    """
    if h[0] == "#":
        h = h[1:]
    return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4))
