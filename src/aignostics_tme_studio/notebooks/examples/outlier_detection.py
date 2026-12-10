# /// script
# requires-python = ">=3.11,<3.15"
# dependencies = [
#     "aignostics-tme-studio>=0.5.0",
#     "huggingface-hub",
#     "marimo",
#     "numpy",
#     "pandas",
#     "plotly",
#     "scikit-learn",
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
    # Load the QC statistics of the OpenTME bladder dataset
    from aignostics_tme_studio.utils import config, data_loading

    df_qc_long = data_loading.load_table(config.Table.QC_STATS, token=hf_token.value)
    return config, data_loading, df_qc_long


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Outlier detection 🕵️‍♀️
    In this tutorial, we show you how to detect some outliers from QC features, and how to use the **model output
    thumbnails** to diagnose the problem behind these outlier slides.


    ## Loading the data
    The `qc_stats` table holds one row per slide and QC region. We take the `AREA_FRACTION` of each QC region: the
    fraction (between 0 and 1) of the tissue area it covers. The region `No Tissue`, the area outside the tissue, has no
    fraction, so we leave it out.

    We pivot the table to one row per slide and one column per QC region.
    """)


@app.cell
def _(config, data_loading, df_qc_long):
    # One row per slide, one column per QC region
    _in_tissue = df_qc_long[df_qc_long[config.QC_REGION] != "No Tissue"]
    df_qc = data_loading.to_wide(_in_tissue, values="AREA_FRACTION", columns=config.QC_REGION)
    df_qc
    return (df_qc,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Pre-processing

    The magnitude of the QC features can vary between large numbers (`Valid Tissue`) and small numbers
    (`Marker`), so standardization of the features is necessary.

    Additionally, we replace any `NaN` values with zero to allow sklearn estimators to process empty features.
    """)


@app.cell
def _(df_qc):
    from sklearn import preprocessing

    scaler = preprocessing.StandardScaler()
    qc_normalized = scaler.fit_transform(df_qc.fillna(0))
    return (qc_normalized,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Outlier detection
    To detect outliers, we use an [IsolationForest](
    https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.IsolationForest.
    html#sklearn.ensemble.IsolationForest) and set the dataset contamination to 0.01, meaning we expect 1% of our data
    to be outliers.
    """)


@app.cell
def _(qc_normalized):
    from sklearn import ensemble

    estimator = ensemble.IsolationForest(contamination=0.01).fit(qc_normalized)
    y = estimator.predict(qc_normalized)
    return (y,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Visualization
    ## Principal Component Analysis (PCA)
    We visualize the outliers by performing a dimensional reduction of the data via PCA. We plot the first two
    components, and color the datapoint by whether they are in-distribution or outliers.
    """)


@app.cell
def _(qc_normalized, styling_utils, y):
    import numpy as np
    import plotly.express as px
    from sklearn import decomposition

    # Run PCA with 2 components
    pca = decomposition.PCA().fit_transform(qc_normalized)

    labels = np.where(y == 1, "in distribution", "outlier")
    # Create color map for the labels
    color_map = styling_utils.get_color_map(np.unique(labels.astype(str)))

    # Plot as a scatter plot
    px.scatter(x=pca[:, 0], y=pca[:, 1], color=labels.astype(str), color_discrete_map=color_map)
    return (labels,)


@app.cell
def _(df_qc, labels, mo):
    md = mo.md(f"""## QC segmentation
    To find out why these slides are marked as outliers, let's have a look at the QC segmentation maps our outliers.
    Select a slide from the dropdown for visual inspection. On average, `Valid Tissue` covers
    {df_qc["Valid Tissue"].mean():.0%} of the tissue in these slides. We expect our outliers to have large invalid
    tissue regions.
    """)  # ruff: ignore[hardcoded-sql-expression]
    outliers = list(df_qc.index[labels == "outlier"])
    dropdown = mo.ui.dropdown(options=outliers, value=outliers[0])

    mo.vstack([md, dropdown])
    return (dropdown,)


@app.cell
def _(data_loading, dropdown, hf_token, mo):
    img_path = data_loading.download_per_slide_file(dropdown.value, "tissue_qc.png", token=hf_token.value)

    mo.image(img_path, style={"height": "100%", "width": "auto"})


if __name__ == "__main__":
    app.run()
