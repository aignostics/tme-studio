"""UI label constants for dropdowns and selectors."""

from aignostics_tme_studio.utils import config

# Key of the feature dropdown in a feature selector.
FEATURE_DROPDOWN = "feat"

# Dropdown labels, keyed by the key column the dropdown selects a value for. Key columns without
# a label here get a label derived from their name.
DROPDOWN_LABELS = {
    FEATURE_DROPDOWN: "Select feature",
    config.CELL_TYPE: "Select cell type",
    config.TISSUE_TYPE: "Select tissue type",
    config.TUMOR_ZONE: "Select tumor zone",
    config.QC_REGION: "Select QC region",
    config.TLS_CLASS: "Select TLS class",
    config.CENTER_CELL: "Select center cell type",
    config.TARGET_CELL: "Select target cell type",
    config.CENTER_CELL_IN_REGION: "Select region of the center cells",
    config.NEIGHBORHOOD_RADIUS: "Select radius (μm)",
}

# Label of the option that selects all values of a key column at once, keyed by key column.
ALL_OPTION_LABELS = {
    config.TISSUE_TYPE: "All tissue types",
    config.TUMOR_ZONE: "All tumor zones",
}
