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
    # Load the curated features of the OpenTME bladder dataset
    from aignostics_tme_studio.utils import config, data_loading

    df_curated = data_loading.load_curated_features(token=hf_token.value)
    return config, data_loading, df_curated


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Clustering

    This tutorial shows how you can run a clustering algorithm on the features in OpenTME. We use the curated
    features: a selection of biologically relevant slide-level features covering tumor composition, cell morphology
    and proliferation, immune contexture, and vascularization.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Pre-processing the dataframe

    We start by preparing the dataframe for clustering purposes.

    ### One row per slide
    The curated feature tables hold one row per slide and feature, with the feature name in column `FEATURE` and its
    value in column `VALUE`. We pivot them to one row per slide and one column per feature.
    """)


@app.cell
def _(config, data_loading, df_curated):
    df_wide = data_loading.to_wide(df_curated, values=config.VALUE, columns=config.FEATURE)
    df_wide
    return (df_wide,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Drop absolute values
    Some features contain absolute values, such as `CARCINOMA_CELL_COUNT` or `CARCINOMA_NUCLEAR_AREA`.
    Since these features simply depend on the size of the slide, they are not meaningful for us in this context. We
    find them by their unit, given in column `UNIT`: counts and areas in mm². We drop them.
    """)


@app.cell
def _(config, df_curated, df_wide):
    absolute_units = ["count", "mm2"]
    absolute_features = df_curated.loc[df_curated["UNIT"].isin(absolute_units), config.FEATURE].unique()

    df_feat = df_wide.drop(columns=absolute_features)
    list(absolute_features)
    return (df_feat,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Dealing with `NaN`s
    K-means clustering cannot handle `NaN` values in the dataframe. OpenTME reports values that cannot be computed as
    `N/A`, for example the tumor-stroma ratio of a slide without carcinoma and stroma in the whole tumor region.
    For our purpose, we simply set all `NaN` values to zero.

    ### Standardization
    The features have very different scales: densities in cells per mm² reach thousands, while fractions lie between
    0 and 1. Without standardization, the densities would dominate the clustering. We scale every feature to zero
    mean and unit variance.
    """)


@app.cell
def _(df_feat):
    from sklearn import preprocessing

    df_feat_no_nans = df_feat.fillna(0)
    features_scaled = preprocessing.StandardScaler().fit_transform(df_feat_no_nans)
    return (features_scaled,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Clustering the dataframe
    """)


@app.cell(hide_code=True)
def _(mo):
    dropdown = mo.ui.dropdown(options=range(2, 10), label="Select number of clusters:", value=5)
    dropdown
    return (dropdown,)


@app.cell
def _(dropdown, features_scaled):
    from sklearn import cluster

    k_means = cluster.KMeans(n_clusters=dropdown.value)
    k_means = k_means.fit(features_scaled)
    return (k_means,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Visualizing the clustering

    To visualize the clustering, let's embed our dataframe into 2-D space using Principle Component Analysis (PCA).
    """)


@app.cell
def _(features_scaled, k_means, styling_utils):
    import numpy as np
    import plotly.express as px
    from sklearn import decomposition

    # Run PCA with 2 components
    pca = decomposition.PCA(n_components=2).fit_transform(features_scaled)

    # Create a color map for the labels
    labels = k_means.labels_.astype(str)
    color_map = styling_utils.get_color_map(np.unique(labels))

    # Plot as a scatter plot
    px.scatter(x=pca[:, 0], y=pca[:, 1], color=labels, color_discrete_map=color_map)


if __name__ == "__main__":
    app.run()
