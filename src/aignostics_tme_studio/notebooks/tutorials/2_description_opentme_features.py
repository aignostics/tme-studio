# /// script
# requires-python = ">=3.11,<3.15"
# dependencies = [
#     "aignostics-tme-studio>=0.5.0",
#     "huggingface-hub",
#     "marimo",
#     "pandas",
#     "plotly",
# ]
# ///

import marimo

__generated_with = "0.23.0"
app = marimo.App(width="medium")


@app.cell(hide_code=True)
def _():
    # Show logo
    from aignostics_tme_studio.styling import styling_utils

    styling_utils.get_aignx_logo()
    return (styling_utils,)


@app.cell(hide_code=True)
def _(styling_utils):
    styling_utils.load_css()


@app.cell(hide_code=True)
def _():
    # Get Hugging Face token
    import marimo as mo

    _md = mo.md("""Enter your hugging face token in the below box to enable access to OpenTME.""")

    _hf_instructions = """Create an access token by going to [hf.co/settings/tokens](https://hf.co/settings/tokens)
        1. Go to "Repositories permissions".
        2. Select "datasets/Aignostics/OpenTME" and check boxes for read and view access.
        3. Click "create token". Enter your hugging face token in the below box to enable access to OpenTME.
                         """
    _acc = mo.accordion({"Click here for instructions to create a Hugging Face token": _hf_instructions})
    hf_token = mo.ui.text(kind="password", label="Your HF Token from hf.co/settings/tokens")
    mo.vstack([_md, _acc, hf_token])
    return hf_token, mo


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # A guide through the OpenTME features 🗺️

    OpenTME contains thousands of TME features for every TCGA slide, and is fully open source.
    OpenTME was created by applying HETA (H&E Tissue Analysis), Aignostics' computational pathology application,
    to TCGA. HETA runs the following steps:
    1. 🛁 **Tissue Quality Control (QC):** QC models precisely flag areas that should be excluded
    from downstream analyses.
    2. 🖼️ **Tissue Segmentation:** Tissue segmentation models group relevant sections of each
    whole slide image into one of 9 different tissue types.
    3. 🎈 **Cell Detection & 🎨 Classification:** Cell detection models flag individual cells
    and classify each into one of 11 different cell types.
    4. 🎯 **Tumor Zones:** The tissue is divided into zones relative to the tumor border: tumor core, inner and
    outer invasive margin, and extratumoral tissue.
    5. 🫧 **Tertiary Lymphoid Structures (TLS):** Mature and immature TLS are detected.

    Each of these steps produces a set of features which are included in OpenTME.
    Additionally, **neighborhood analysis** 🪄 combines the outputs of multiple models into neighborhood features,
    and **curated features** ✨ summarize the outputs into a selection of biologically relevant slide-level features.

    For a full description of the features and how they were computed, see the [OpenTME user guide](https://huggingface.co/datasets/Aignostics/OpenTME/blob/main/OpenTME_User_Guide.pdf)
    """)


@app.cell(hide_code=True)
def _(mo):
    md = mo.md("""*The following schematic shows which models produce which features. Additionally, it shows how the
    outputs of some models act as a filter for the features produced by the next model. For example, tissue features are
    only computed inside `Valid Tissue` regions produced by the QC model.*""")
    loc = mo.notebook_location()
    img = mo.image(loc / "public" / "models_schematic.svg", height="540")
    mo.vstack([md, img])


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # The readout tables

    OpenTME organizes the readouts of each indication in tables, one `.csv` file per table. All tables follow the same
    conventions:

    - **Long format.** Each table has one row per slide and combination of its *key columns*. The key columns name
      what a row describes (for example a cell type and a tissue type), and the *value columns* hold its
      measurements, the features. Every row starts with the TCGA identifiers of its slide.
    - **Units.** Areas of regions are given in mm², nucleus areas in μm², lengths in μm, densities per mm², and
      fractions as values between 0 and 1.
    - **Missing values.** A value that cannot be computed, such as a mean over zero cells, is `N/A`.
    - **Cells.** Cells are not detected in `Necrosis`, so `Necrosis` does not appear in the tables that count cells.
    - **Whole tumor region.** The tables report the four tumor zones separately. Values for the whole tumor region
      are obtained by combining the `Tumor Core` and `Inner Invasive Margin` rows.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## The settings files
    The `settings/` folder describes the tables:
    - `model_variables.yaml` lists the output classes of the models, the values of the key columns.
    - `tme_features.yaml` lists all tables, with their key columns and features.

    Let's load them, and list all tables:
    """)


@app.cell
def _(hf_token):
    import pandas as pd

    from aignostics_tme_studio.utils import config, data_loading

    model_variables = data_loading.load_model_variables(token=hf_token.value)
    table_specs = data_loading.load_table_specs(token=hf_token.value)

    pd.DataFrame([
        {
            "Table": name,
            "Key columns": ", ".join(spec.keys),
            "Number of features": len(spec.features),
            "Description": spec.description,
        }
        for name, spec in table_specs.items()
    ])
    return config, data_loading, model_variables, pd, table_specs


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # How to find features with `TME Studio` 🎨

    ## **Example**: Cell densities for each cell type
    The table `cell_aggregates` holds one row per slide and cell type. Let's look at its features in
    `table_specs["cell_aggregates"]`:
    """)


@app.cell
def _(table_specs):
    table_specs["cell_aggregates"].features


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Each feature has a `column`, the value column in the table, and a readable `name` and `unit`.
    The cell types are listed in `model_variables["cell_cls"]`:
    """)


@app.cell
def _(model_variables):
    model_variables["cell_cls"]


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Let's load `cell_aggregates`:
    """)


@app.cell
def _(config, data_loading, hf_token):
    df_cells = data_loading.load_table(config.Table.CELL_AGGREGATES, token=hf_token.value)
    df_cells
    return (df_cells,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Let's plot our features!

    Because the table is in long format, we can plot the distribution of the cell density over all slides directly:
    one box per cell type.
    """)


@app.cell
def _(config, df_cells, table_specs):
    import plotly.express as px

    feat = table_specs["cell_aggregates"].features[2]
    px.box(df_cells, x=config.CELL_TYPE, y=feat.column, labels={feat.column: str(feat)})


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### One row per slide
    For analyses that need one row per slide, such as clustering, pivot the table so that each value of a key column
    gets its own column. `data_loading.to_wide` does this:
    """)


@app.cell
def _(config, data_loading, df_cells):
    data_loading.to_wide(df_cells, values="CELL_DENSITY", columns=config.CELL_TYPE)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    And that's it! Below you will find a description of every table in OpenTME.

    Find out how to add TCGA metadata in
    [tutorial 3 - including TCGA metadata](
          /?file=src/aignostics_tme_studio/notebooks/tutorials/3_including_TCGA_metadata.py).
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.accordion({
        "# Instructions for each table with `TME Studio` 🎨": mo.md("""

    *Below you will find working examples for each table in OpenTME.*
    """)
    })


@app.cell(hide_code=True)
def _(config, data_loading, hf_token, mo, table_specs):
    def describe_table(table: str, df) -> mo.Html:
        """Describe a table: its key columns with their values, and its features."""
        spec = table_specs[table]
        keys = [f"`{key}`: `{sorted(df[key].dropna().unique().tolist())}`" for key in spec.keys]
        return mo.md(
            f"**`{table}`**: {spec.description}<br>"
            + (f"Key columns: <br>{'<br>'.join(keys)}<br>" if keys else "One row per slide.<br>")
            + f"Features: `{[str(feat) for feat in spec.features]}`"
        )

    def load(table: config.Table, nrows: int | None = None):
        """Load a table of the default indication."""
        return data_loading.load_table(table, token=hf_token.value, nrows=nrows)

    return describe_table, load


@app.cell(hide_code=True)
def _(config, describe_table, load, mo):
    _df = load(config.Table.WHOLE_SLIDE_STATS)
    _text = mo.md(f"""
    Every table starts with the identifiers of the slide: <br>
    `{config.ID_COLUMNS}` <br>
    The `TCGA_FILE_NAME` and `TCGA_CASE_ID` can be used to map the OpenTME features
    to metadata available in TCGA.
    """)

    mo.accordion({
        "### Identifiers and whole slide statistics 🧰": mo.vstack([
            _text,
            describe_table(config.Table.WHOLE_SLIDE_STATS, _df),
            _df.head(),
        ])
    })


@app.cell(hide_code=True)
def _(config, describe_table, load, mo):
    _df = load(config.Table.QC_STATS)
    _text = mo.md("""The QC model divides the slide into regions of valid tissue, and regions to exclude from the
    analysis. The area outside the tissue is reported as `No Tissue`.""")

    mo.accordion({
        "### Tissue Quality Control (QC) 🛁": mo.vstack([
            _text,
            describe_table(config.Table.QC_STATS, _df),
            _df.head(),
        ])
    })


@app.cell(hide_code=True)
def _(config, describe_table, load, mo):
    _df = load(config.Table.TISSUE_SEGMENTATION_STATS)
    _text = mo.md("""The Tissue Segmentation model segments all `Valid Tissue` into tissue types.""")

    mo.accordion({
        "### Tissue Segmentation 🖼️": mo.vstack([
            _text,
            describe_table(config.Table.TISSUE_SEGMENTATION_STATS, _df),
            _df.head(),
        ])
    })


@app.cell(hide_code=True)
def _(config, describe_table, df_cells, mo):
    _text = mo.md("""The Cell Classification model classifies each detected cell into a cell type.
    `cell_aggregates` holds the counts and densities of each cell type over the whole slide, and the morphometry of
    their nuclei: area, circularity and eccentricity.

    **Note:** Cells are only detected inside `Valid Tissue`, and not in `Necrosis`.
    """)

    mo.accordion({
        "### Cell Classification 🎨": mo.vstack([
            _text,
            describe_table(config.Table.CELL_AGGREGATES, df_cells),
            df_cells.head(),
        ])
    })


@app.cell(hide_code=True)
def _(config, describe_table, load, mo):
    _df = load(config.Table.TISSUE_SEGMENTATION_CELL_AGGREGATES)
    _text = mo.md("""All previous features were computed using outputs of individual models.
    What we are really interested in, is combining model outputs.
    *What is the number of lymphocytes inside carcinoma regions*? We can find an answer to this
    question by combining tissue and cell features.

    ***Note:** recall that no cells are detected in `Necrosis`. It is thus not a tissue type in this table.*
    """)

    mo.accordion({
        "### Tissue Segmentation + Cell Classification 🌈": mo.vstack([
            _text,
            describe_table(config.Table.TISSUE_SEGMENTATION_CELL_AGGREGATES, _df),
            _df.head(),
        ])
    })


@app.cell(hide_code=True)
def _(config, describe_table, load, mo):
    _tables = [
        config.Table.TUMOR_ZONE_STATS,
        config.Table.TUMOR_ZONE_CELL_AGGREGATES,
        config.Table.TISSUE_SEGMENTATION_AND_TUMOR_ZONE_STATS,
        config.Table.TISSUE_SEGMENTATION_AND_TUMOR_ZONE_CELL_AGGREGATES,
    ]
    _text = mo.md("""Tumor zones divide the tissue by its distance to the tumor border: the `Tumor Core`, the
    `Inner Invasive Margin` and `Outer Invasive Margin` on either side of the tumor border, and the
    `Extratumoral Tissue`. The *whole tumor region* is the `Tumor Core` plus the `Inner Invasive Margin`.

    Four tables describe the tumor zones: their area and shape, the cells in each zone, and both again for each
    tissue type within each zone. Note that `CELL_FRACTION` in
    `tissue_segmentation_and_tumor_zone_cell_aggregates` is a fraction of all cells on the slide.
    """)

    _sections = []
    for _table in _tables:
        _df = load(_table)
        _sections.extend([describe_table(_table, _df), _df.head()])

    mo.accordion({"### Tumor Zones 🎯": mo.vstack([_text, *_sections])})


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Example: the whole tumor region
    The area of the whole tumor region is the sum of the `Tumor Core` and `Inner Invasive Margin` areas:
    """)


@app.cell
def _(config, data_loading, hf_token):
    _df = data_loading.load_table(config.Table.TUMOR_ZONE_STATS, token=hf_token.value)
    _in_whole_tumor_region = _df[config.TUMOR_ZONE].isin(["Tumor Core", "Inner Invasive Margin"])
    _df[_in_whole_tumor_region].groupby(config.SLIDE_ID)["AREA_ABSOLUTE"].sum().rename("Whole tumor region area (mm²)")


@app.cell(hide_code=True)
def _(config, describe_table, load, mo):
    # The neighborhood table is large: only load a preview
    _df = load(config.Table.CELL_NEIGHBORHOOD_STATS, nrows=10_000)
    _text = mo.md("""Now it gets interesting! What if we want to know the number of lymphocytes
    in the neighborhood of carcinoma cells, inside carcinoma regions?

    To answer these types of questions OpenTME contains neighborhood features, the result of neighborhood
    analysis. They describe the neighborhood of each cell of a type A (the *center cell*) with respect to cells of
    type B (the *target cell*): all cells within a certain distance, the *radius*, of the center cell. The region
    of the center cells is a tissue type (except `Necrosis`) or a tumor zone.

    *The table is large, so we only load its first rows here. The key values below are those found in these rows.*
    """)

    mo.accordion({
        "### Neighborhood features 🪄": mo.vstack([
            _text,
            describe_table(config.Table.CELL_NEIGHBORHOOD_STATS, _df),
            _df.head(),
        ])
    })


@app.cell(hide_code=True)
def _(config, describe_table, load, mo):
    _tables = [config.Table.TLS_SLIDE_STATS, config.Table.TLS_SLIDE_CELL_AGGREGATES]
    _text = mo.md("""Tertiary lymphoid structures (TLS) are organized aggregates of immune cells. HETA detects
    `Mature TLS` and `Immature TLS`; the class `ALL` covers all TLS on the slide. The tables hold the number,
    density, size and shape of the TLS of each class, and their mean cell composition. On a slide without TLS of
    a class, the means are `N/A`.
    """)

    _sections = []
    for _table in _tables:
        _df = load(_table)
        _sections.extend([describe_table(_table, _df), _df.head()])

    mo.accordion({"### Tertiary Lymphoid Structures 🫧": mo.vstack([_text, *_sections])})


@app.cell(hide_code=True)
def _(config, data_loading, hf_token, mo):
    _df = data_loading.load_curated_features(token=hf_token.value)
    _text = mo.md("""The curated features are a selection of biologically relevant slide-level features, computed
    from the tables above, in four tables: tumor composition, cell morphology and proliferation, immune contexture,
    and vascularization. They hold one row per slide and feature, with the feature name in column `FEATURE` and its
    value in column `VALUE`. The columns `UNIT` and `DESCRIPTION` describe each feature:
    """)
    _features = _df.groupby(config.FEATURE, sort=False)[["UNIT", "DESCRIPTION", "DATA_SOURCE"]].first()

    mo.accordion({"### Curated features ✨": mo.vstack([_text, _features, _df.head()])})


@app.cell(hide_code=True)
def _(mo, pd):
    # v1 columns, the v2 table holding them, and the v2 columns
    _mapping = [
        (
            "ABSOLUTE_AREA, CELL_N_TOTAL, IMAGE_RESOLUTION",
            "whole_slide_stats",
            "AREA_ABSOLUTE, CELL_COUNT, IMAGE_RESOLUTION",
        ),
        ("RELATIVE_AREA_{qc_cls}, ABSOLUTE_AREA_{qc_cls}", "qc_stats", "AREA_FRACTION, AREA_ABSOLUTE"),
        (
            "RELATIVE_AREA_{tissue_cls}, ABSOLUTE_AREA_{tissue_cls}, REGION_COUNT_{tissue_cls}",
            "tissue_segmentation_stats",
            "AREA_FRACTION, AREA_ABSOLUTE, REGION_COUNT",
        ),
        (
            "CELL_COUNT_{cell_cls}, CELL_PERCENTAGE_{cell_cls}, CELL_DENSITY_{cell_cls}",
            "cell_aggregates",
            "CELL_COUNT, CELL_FRACTION, CELL_DENSITY",
        ),
        ("NUCLEUS_AVG_AREA_{cell_cls}, ...", "cell_aggregates", "NUCLEUS_MEAN_AREA, ..."),
        (
            "CELL_COUNT_{cell_cls}_IN_{tissue_cls}, ...",
            "tissue_segmentation_cell_aggregates",
            "CELL_COUNT, CELL_FRACTION, CELL_DENSITY",
        ),
        (
            "NUMBER_OF_CELLS_WITH_{cell_cls_b}_NEIGHBORS_AROUND_{cell_cls}_IN_{tissue_cls}_{radius}",
            "cell_neighborhood_stats",
            "CENTER_CELLS_WITH_TARGET_NEIGHBOR",
        ),
        (
            "NUMBER_OF_{cell_cls_b}S_AROUND_{cell_cls}_IN_{tissue_cls}_{radius}",
            "cell_neighborhood_stats",
            "TARGET_NEIGHBOR_COUNT",
        ),
        (
            "DENSITY_OF_..., RATIO_OF_..., AVG_MIN_DISTANCE_OF_...",
            "cell_neighborhood_stats",
            "TARGET_NEIGHBOR_DENSITY, TARGET_NEIGHBOR_FRACTION, MEAN_MIN_DISTANCE_TO_TARGET_NEIGHBOR",
        ),
    ]

    _text_before = mo.md(r"""
    OpenTME v2.0 replaced the file `tme_features_<indication>_RUO.csv`, with one column per feature, by the tables
    above. Most v1 columns have a counterpart:
    """)
    _text_after = mo.md(r"""
    Note the changes in units: areas are now in mm², densities per mm², and percentages became fractions between
    0 and 1. Some classes changed too: `Granulocyte` is replaced by `Neutrophil` and `Eosinophil`,
    `Epithelial tissue` is renamed `Epithelium`, and `Mitosis`, `Fat` and `Nerve` are new.
    See the [changelog](https://huggingface.co/datasets/Aignostics/OpenTME/blob/main/CHANGELOG.md) for all changes.
    """)
    _table = pd.DataFrame(_mapping, columns=["v1 columns", "v2 table", "v2 columns"])

    mo.accordion({"### Coming from OpenTME v1? 🧭": mo.vstack([_text_before, _table, _text_after])})


if __name__ == "__main__":
    app.run()
