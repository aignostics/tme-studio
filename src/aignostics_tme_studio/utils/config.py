"""Data sourcing configuration."""

from enum import StrEnum

REPO_ID = "aignostics/OpenTME"

# Git revision of the OpenTME dataset on Hugging Face. Pin it to a commit to protect the notebooks from
# breaking changes in future dataset releases.
REVISION = "b88ec2c9a71c8035309fe187f5686d66e60871b4"  # pragma: allowlist secret (dataset commit hash)

INDICATIONS = [
    "bladder_cancer",
    "breast_cancer",
    "colorectal_cancer",
    "head_neck_cancer",
    "liver_cancer",
    "lung_cancer",
    "ovarian_cancer",
    "pancreatic_cancer",
    "prostate_cancer",
    "stomach_cancer",
]

DEFAULT_INDICATION = INDICATIONS[0]


class Table(StrEnum):
    """The readout tables in OpenTME, one file per table and indication."""

    WHOLE_SLIDE_STATS = "whole_slide_stats"
    QC_STATS = "qc_stats"
    CELL_AGGREGATES = "cell_aggregates"
    TISSUE_SEGMENTATION_STATS = "tissue_segmentation_stats"
    TISSUE_SEGMENTATION_CELL_AGGREGATES = "tissue_segmentation_cell_aggregates"
    TUMOR_ZONE_STATS = "tumor_zone_stats"
    TUMOR_ZONE_CELL_AGGREGATES = "tumor_zone_cell_aggregates"
    TISSUE_SEGMENTATION_AND_TUMOR_ZONE_STATS = "tissue_segmentation_and_tumor_zone_stats"
    TISSUE_SEGMENTATION_AND_TUMOR_ZONE_CELL_AGGREGATES = "tissue_segmentation_and_tumor_zone_cell_aggregates"
    CELL_NEIGHBORHOOD_STATS = "cell_neighborhood_stats"
    TLS_SLIDE_STATS = "tertiary_lymphoid_structure_slide_stats"
    TLS_SLIDE_CELL_AGGREGATES = "tertiary_lymphoid_structure_slide_cell_aggregates"
    CURATED_TUMOR_COMPOSITION = "curated_tumor_composition_features"
    CURATED_CELL_MORPHOLOGY_PROLIFERATION = "curated_cell_morphology_proliferation_features"
    CURATED_IMMUNE_CONTEXTURE = "curated_immune_contexture_features"
    CURATED_VASCULARIZATION = "curated_vascularization_features"


CURATED_TABLES = [
    Table.CURATED_TUMOR_COMPOSITION,
    Table.CURATED_CELL_MORPHOLOGY_PROLIFERATION,
    Table.CURATED_IMMUNE_CONTEXTURE,
    Table.CURATED_VASCULARIZATION,
]

TABLE_FILE = "data/{indication}/combined_features/{table}_RUO.csv"
PER_SLIDE_FILE = "data/{indication}/per_slide_results/{slide}/{filename}"

# Identifier columns at the start of every table. TCGA_FILE_NAME identifies the slide.
SLIDE_ID = "TCGA_FILE_NAME"
ID_COLUMNS = [SLIDE_ID, "TCGA_SLIDE_UUID", "TCGA_CASE_ID", "TCGA_PROJECT_ID", "INDICATION"]

# Key columns: in long-format tables, each row is one slide and one combination of these.
CELL_TYPE = "CELL_TYPE"
TISSUE_TYPE = "TISSUE_TYPE"
TUMOR_ZONE = "TUMOR_ZONE"
QC_REGION = "QC_REGION"
TLS_CLASS = "TLS_CLASS"
CENTER_CELL = "CENTER_CELL"
TARGET_CELL = "TARGET_CELL"
CENTER_CELL_IN_REGION = "CENTER_CELL_IN_REGION"
NEIGHBORHOOD_RADIUS = "NEIGHBORHOOD_RADIUS"
FEATURE = "FEATURE"

# Value column of the curated feature tables.
VALUE = "VALUE"

WSI_THUMBNAIL = "wsi.png"
THUMBNAIL_FILES = [
    WSI_THUMBNAIL,
    "tissue_qc.png",
    "tissue_segmentation.png",
    "cell_classification.png",
    "tumor_zones.png",
    "tertiary_lymphoid_structures.png",
]

MODEL_SETTINGS_FILENAME = "settings/model_variables.yaml"
FEAT_SETTINGS_FILENAME = "settings/tme_features.yaml"

# Files need to be loaded over HTTP to allow loading in molab
METADATA_FILE_PATH = "https://github.com/aignostics/tme-studio/blob/main/src/aignostics_tme_studio/notebooks/tutorials/public/metadata.csv?raw=true"
LOGO_FILE_PATH = "https://github.com/aignostics/tme-studio/blob/main/src/aignostics_tme_studio/styling/images/logo_lavender.png?raw=true"
CSS_FILE_PATH = (
    "https://github.com/aignostics/tme-studio/blob/main/src/aignostics_tme_studio/styling/style.css?raw=true"
)
