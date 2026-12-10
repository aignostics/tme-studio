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
    # Imports, show logo
    import marimo as mo

    from aignostics_tme_studio.styling import styling_utils
    from aignostics_tme_studio.utils import config

    styling_utils.get_aignx_logo()
    return config, mo, styling_utils


@app.cell(hide_code=True)
def _(styling_utils):
    styling_utils.load_css()


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Welcome! 🌈

    Welcome to the **getting started** tutorial on the **OpenTME** dataset.


    ### What is OpenTME?
    OpenTME is the output of comprehensive tumor-microenvironment analysis of TCGA using
    [HETA](https://www.aignostics.com/life-sciences/heta) (H&E Tissue Analysis), Aignostics' computational pathology
    application. You can find the dataset on [Hugging Face](https://huggingface.co/datasets/Aignostics/OpenTME) 🤗.


    This tutorial is part of the [`TME Studio 🎨`](https://github.com/aignostics/tme-studio)
    repository, which provides a set of tutorials and examples to get you familiar with the OpenTME
    dataset, and a glimpse of the types of analyses that are possible with it.


    *These tutorials are marimo notebooks.
    Not familiar with Marimo? Get started with
    [this tutorial](https://molab.marimo.io/notebooks/nb_TWVGCgZZK4L8zj5ziUBNVL)*
    """)


@app.cell(hide_code=True)
def _(mo):
    # Get Hugging Face token
    _md = mo.md("""Enter your hugging face token in the below box to enable access to OpenTME.""")

    _hf_instructions = """Create an access token by going to [hf.co/settings/tokens](https://hf.co/settings/tokens)
        1. Go to "Repositories permissions".
        2. Select "datasets/Aignostics/OpenTME" and check boxes for read and view access.
        3. Click "create token". Enter your hugging face token in the below box to enable access to OpenTME.
                         """
    _acc = mo.accordion({"Click here for instructions to create a Hugging Face token": _hf_instructions})
    hf_token = mo.ui.text(kind="password", label="Your HF Token from hf.co/settings/tokens")
    mo.vstack([_md, _acc, hf_token])
    return (hf_token,)


@app.cell(hide_code=True)
def _(config, mo):
    mo.md(rf"""
    # What's inside OpenTME?

    OpenTME contains data for {len(config.INDICATIONS)} indications: bladder, breast, colorectal, head and neck, liver,
    lung, ovarian, pancreatic, prostate and stomach cancer.

    For each indication, OpenTME contains the following (see directory tree below):
    * A folder `combined_features` with the readout tables: one `.csv` file per table, holding the rows of all
      slides of the indication. The workbook `HETA Readouts_RUO.xlsx` holds the same tables, one per worksheet.
    * A folder `per_slide_results` containing, for each WSI, a folder `<TCGA_FILE_NAME>` with the readouts of that
      slide in `HETA Readouts_RUO.xlsx`, and a set of thumbnails: one being the WSI itself, and five visualizing the
      outputs of the HETA models, allowing you to verify the model predictions:
      * `wsi.png`: The TCGA WSI at 42 mpp.
      * `tissue_qc.png`: The output of the tissue quality control model.
      * `tissue_segmentation.png`: The output of the tissue segmentation model.
      * `cell_classification.png`: The output of the cell classification model, showing cell centers colored
          by cell type.
      * `tumor_zones.png`: The tumor zones: tumor core, inner and outer invasive margin, and extratumoral tissue.
      * `tertiary_lymphoid_structures.png`: The detected mature and immature tertiary lymphoid structures (TLS).

    OpenTME additionally contains a `settings/` folder, containing
    * `{config.MODEL_SETTINGS_FILENAME}`: The output classes of the HETA models, such as all tissue types.
    * `{config.FEAT_SETTINGS_FILENAME}`: The readout tables, with their key columns and features.
    """)


@app.cell(hide_code=True)
def _(mo):
    _dir = mo.md("""
    ```text
    OpenTME/
    |-- data/
        |-- indication A/
            |-- combined_features/
                |-- HETA Readouts_RUO.xlsx
                |-- whole_slide_stats_RUO.csv
                |-- qc_stats_RUO.csv
                |-- tissue_segmentation_stats_RUO.csv
                |-- cell_aggregates_RUO.csv
                |-- ...
            |-- per_slide_results/
                |-- TCGA-XX.../
                    |-- HETA Readouts_RUO.xlsx
                    |-- wsi.png
                    |-- tissue_qc.png
                    |-- tissue_segmentation.png
                    |-- cell_classification.png
                    |-- tumor_zones.png
                    |-- tertiary_lymphoid_structures.png
                |-- TCGA-YY.../
                |-- TCGA-ZZ.../
                |-- ...
        |-- indication B/
            |-- combined_features/
            |-- per_slide_results/
        |-- indication C/
        |-- ...
    |-- settings/
        |-- model_variables.yaml
        |-- tme_features.yaml
    ```
    """)
    mo.accordion({"View directory structure of OpenTME": _dir})


@app.cell(hide_code=True)
def _(config, mo):
    _md = mo.md(f"""# Indications
    There are {len(config.INDICATIONS)} indications available in OpenTME. Select one from
    the dropdown to view some details from this indication below.
    """)  # ruff: ignore[hardcoded-sql-expression]

    indication_selector = mo.ui.dropdown(
        options=list(config.INDICATIONS),
        label="Select indication",
        value=config.DEFAULT_INDICATION,
    )
    mo.vstack([_md, indication_selector])
    return (indication_selector,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Readout tables

    The readouts are organized in tables, such as `tissue_segmentation_stats`: area and shape of each tissue type.
    All tables are in *long format*: each row holds one slide and one combination of the table's *key columns*.
    In `tissue_segmentation_stats`, the key column is `TISSUE_TYPE`, so there is one row per slide and tissue type.

    Every row starts with the TCGA identifiers of its slide, such as `TCGA_FILE_NAME`.
    Let's load `tissue_segmentation_stats` for the selected indication and view what's inside...
    """)


@app.cell
def _(config, hf_token, indication_selector):
    from aignostics_tme_studio.utils import data_loading

    df = data_loading.load_table(
        config.Table.TISSUE_SEGMENTATION_STATS, indication=indication_selector.value, token=hf_token.value
    )
    df
    return data_loading, df


@app.cell(hide_code=True)
def _(config, df, mo):
    _md = mo.md(f"""
    # Thumbnails

    The thumbnails for each slide and its model outputs can be downloaded from the path
    `data/{{indication}}/per_slide_results/{{TCGA_FILE_NAME}}/{{image name}}.png`

    Let's have a look at the thumbnails for the first slide in the dataframe, `{df.iloc[0][config.SLIDE_ID]}`.
    """)
    dropdown = mo.ui.dropdown(
        options={filename.removesuffix(".png"): filename for filename in config.THUMBNAIL_FILES},
        label="Select image to display",
        value="wsi",
    )

    mo.vstack([_md, dropdown])
    return (dropdown,)


@app.cell
def _(config, data_loading, df, dropdown, hf_token, indication_selector, mo):
    img_path = data_loading.download_per_slide_file(
        df.iloc[0][config.SLIDE_ID],
        dropdown.value,
        indication=indication_selector.value,
        token=hf_token.value,
    )

    mo.image(img_path, style={"width": "auto", "height": "100%"})


@app.cell(hide_code=True)
def _(config, mo):
    mo.md(f"""
    # Settings

    The `settings/` folder contains two files.

    - `{config.MODEL_SETTINGS_FILENAME}` lists the output classes of the individual HETA models.

    - `{config.FEAT_SETTINGS_FILENAME}` lists all readout tables, with their key columns and features.

    You will learn how to use these files in
    [tutorial 2 - description of all OpenTME features](
          /?file=src/aignostics_tme_studio/notebooks/tutorials/2_description_opentme_features.py).
    """)


@app.cell(hide_code=True)
def _(config, mo):
    mo.md(f"""
    Let's load `{config.MODEL_SETTINGS_FILENAME}` to find all available tissue classes:
    """)


@app.cell
def _(data_loading, hf_token):
    # Load model output class settings
    model_variables = data_loading.load_model_variables(token=hf_token.value)
    model_variables["tissue_cls"]


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Example: Tissue areas
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Let's plot the tissue areas! In `tissue_segmentation_stats`, the column `AREA_FRACTION` holds the area of each
    tissue type as a fraction (between 0 and 1) of the summed area of all tissue types.

    Because the table is in long format, we can plot it directly: one box per value of the key column
    `TISSUE_TYPE`, showing the distribution over all slides in the dataset.
    """)


@app.cell
def _(config, df):
    import plotly.express as px

    px.box(df, x=config.TISSUE_TYPE, y="AREA_FRACTION", labels={"AREA_FRACTION": "Area fraction"})


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    And that's it! You find details on all readout tables in
    [tutorial 2 - description of all OpenTME features](
          /?file=src/aignostics_tme_studio/notebooks/tutorials/2_description_opentme_features.py)
    """)


if __name__ == "__main__":
    app.run()
