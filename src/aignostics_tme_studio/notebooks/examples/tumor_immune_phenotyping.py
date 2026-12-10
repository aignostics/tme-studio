# /// script
# requires-python = ">=3.11,<3.15"
# dependencies = [
#     "aignostics-tme-studio>=0.5.0",
#     "huggingface-hub",
#     "marimo",
#     "pandas",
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
def _(hf_token):
    # Load the curated immune contexture features of the OpenTME bladder dataset, one row per slide
    from aignostics_tme_studio.plotting import tip_classification
    from aignostics_tme_studio.utils import config, data_loading

    _df_long = data_loading.load_table(config.Table.CURATED_IMMUNE_CONTEXTURE, token=hf_token.value)
    df_all = data_loading.to_wide(_df_long, values=config.VALUE, columns=config.FEATURE)

    # Slides without carcinoma or stroma in the whole tumor region cannot be classified
    til_columns = [
        tip_classification.COLUMN_DENSITY_CARCINOMA,
        tip_classification.COLUMN_DENSITY_STROMA,
        tip_classification.COLUMN_FRACTION_CARCINOMA,
        tip_classification.COLUMN_FRACTION_STROMA,
    ]
    df = df_all.dropna(subset=til_columns)
    return df, df_all, til_columns, tip_classification


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    # Tumor immune phenotype classification 🫚

    Tumor immune phenotype classification is a method for classifying slides based on their
    inflammation status.

    We can use the curated immune contexture features `TIL_DENSITY_CARCINOMA` and `TIL_DENSITY_STROMA` to classify
    our slides into the three groups. They hold the density of tumor-infiltrating lymphocytes (TILs) in carcinoma
    and in stroma, within the whole tumor region (tumor core and inner invasive margin). Stroma far from the tumor
    therefore does not count.
    The tumor immune phenotype classification of a slide is computed as follows:

    ```
    if TIL_DENSITY_CARCINOMA > threshold_carcinoma:
        classification = inflamed

    elif TIL_DENSITY_STROMA > threshold_stroma:
        classification = excluded

    else:
        classification = desert
    ```
    """)


@app.cell(hide_code=True)
def _(df, df_all, mo, til_columns):
    mo.md(f"""
    We leave out the {len(df_all) - len(df)} of {len(df_all)} slides that have no value for one of
    `{til_columns}`, because they have no carcinoma or no stroma in the whole tumor region.
    """)


@app.cell(hide_code=True)
def _(mo):
    _md = mo.md(
        """First choose which metric to use to determine presence of lymphocytes in carcinoma and stroma regions."""
    )
    dropdown = mo.ui.dropdown(options=["Density", "Fraction"], label="metric", value="Density")
    mo.vstack([_md, dropdown])
    return (dropdown,)


@app.cell(hide_code=True)
def _(df, dropdown, mo, tip_classification):
    if dropdown.value == "Density":
        carcinoma_col = df[tip_classification.COLUMN_DENSITY_CARCINOMA]
        stroma_col = df[tip_classification.COLUMN_DENSITY_STROMA]
    else:
        carcinoma_col = df[tip_classification.COLUMN_FRACTION_CARCINOMA]
        stroma_col = df[tip_classification.COLUMN_FRACTION_STROMA]

    carcinoma_thresh = mo.ui.slider(
        start=carcinoma_col.min(),
        stop=carcinoma_col.max(),
        label="Select threshold for inflamed tumor (lymphocytes in carcinoma).",
        include_input=True,
        full_width=True,
        step=1e-5,
        value=carcinoma_col.median(),
    )
    stroma_thresh = mo.ui.slider(
        start=stroma_col.min(),
        stop=stroma_col.max(),
        label="Select threshold for excluded tumor (lymphocytes in stroma).",
        include_input=True,
        full_width=True,
        step=1e-5,
        value=stroma_col.median(),
    )
    _md = mo.md("""Use the sliders below to select a threshold for the lymphocyte density (or fraction)
    in carcinoma and stroma, and see how this classifies your slide into the tumor immune phenotypes.""")
    mo.vstack([_md, carcinoma_thresh, stroma_thresh])
    return carcinoma_thresh, stroma_thresh


@app.cell
def _(carcinoma_thresh, df, dropdown, mo, stroma_thresh, tip_classification):
    ide_cls = tip_classification.TIPClassifier(
        df=df, carcinoma_thresh=carcinoma_thresh.value, stroma_thresh=stroma_thresh.value, metric=dropdown.value
    )

    fig = ide_cls.plot_tip_classification()
    tab = ide_cls.get_distribution_table()

    tab = tab.assign(count=tab["count"].map("{:.2%}".format)).to_markdown()
    mo.hstack([fig, mo.md(tab)], align="start", widths=[0.7, 0.3])


if __name__ == "__main__":
    app.run()
