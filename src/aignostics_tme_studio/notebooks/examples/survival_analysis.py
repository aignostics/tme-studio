# /// script
# requires-python = ">=3.11,<3.15"
# dependencies = [
#     "aignostics-tme-studio>=0.5.0",
#     "huggingface-hub",
#     "lifelines",
#     "marimo",
#     "numpy",
#     "pandas",
#     "plotly",
#     "scipy",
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
    # Load the curated features of the OpenTME bladder dataset, with metadata
    import pandas as pd

    from aignostics_tme_studio.utils import config, data_loading

    # One row per slide and curated feature; pivot to one row per slide and one column per feature
    df_curated = data_loading.load_curated_features(token=hf_token.value)
    df_tme = data_loading.to_wide(df_curated, values=config.VALUE, columns=config.FEATURE).reset_index()
    tme_feat = df_tme.columns.drop(config.SLIDE_ID)
    descriptions = df_curated.groupby(config.FEATURE)["DESCRIPTION"].first()

    # Load metadata file from the Github repository
    df_meta = pd.read_csv(config.METADATA_FILE_PATH, index_col=0)

    df = df_tme.merge(df_meta, left_on=config.SLIDE_ID, right_on="Slide name", how="inner")
    return descriptions, df, pd, tme_feat


@app.cell(hide_code=True)
def _(df, mo):
    survival_columns = [
        "Disease Free (Months)",
        "Disease Free Status",
        "Overall Survival (Months)",
        "Overall Survival Status",
    ]

    mo.vstack([
        mo.md(f"""# Survival analysis 📈

    This notebook shows how one can find features in OpenTME that correlate with survival,
    and how to plot Kaplan-Meier curves stratified by such a feature. We search the curated features:
    a selection of biologically relevant slide-level features.


    For the purpose of this example we need survival data. This is not included in OpenTME, but may be extracted from
    TCGA directly.
    We extracted survival data for a small subset of TCGA slides and add this to the dataframe.

    The survival data can be found in columns `{survival_columns}`
    """),
        df[survival_columns],
    ])


@app.cell(hide_code=True)
def _(mo):
    overall = "Overall Survival"
    disease_free = "Disease Free Survival"

    _text = mo.md("""Select which survival type you are interested in from the dropdown""")
    dropdown = mo.ui.dropdown(options=[overall, disease_free], value=overall)
    mo.vstack([_text, dropdown])
    return dropdown, overall


@app.cell(hide_code=True)
def _(df, dropdown, mo, overall):
    # Pick event and time columns based on dropdown selection
    event_col = "Overall Survival Status" if dropdown.value == overall else "Disease Free Status"
    time_col = "Overall Survival (Months)" if dropdown.value == overall else "Disease Free (Months)"

    # Encode survival status as binary column
    df_survival = df.copy().dropna(subset=[event_col, time_col])
    df_survival[event_col] = df_survival[event_col].str[0]  # Extract first char, 0 or 1 indicating survival status

    mo.vstack([
        mo.md(
            "We join the survival data with our OpenTME features,"
            " and group by 'event' to see how many slides we have for the survival categories."
        ),
        mo.md(df_survival.groupby(event_col).TCGA_FILE_NAME.count().to_markdown()),
    ])
    return df_survival, event_col, time_col


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Get most correlated feature

    We use the column `Overall Survival Status` and find the feature that correlates most strongly with it.
    """)


@app.cell
def _(descriptions, df_survival, event_col, mo, pd, tme_feat):
    import numpy as np
    from scipy.stats import pointbiserialr

    correlations = np.zeros((len(tme_feat),))

    for i, _feat_col in enumerate(tme_feat):
        # Only select rows that have a value for this feature
        mask = ~df_survival[_feat_col].isna()

        # Convert binary survival status to boolean
        # This has to go via int conversion, as a string "0" also gives boolean "True"
        e = df_survival[event_col][mask].astype(int).astype(bool)
        f = df_survival[_feat_col][mask]

        # Skip features that N/A for many cases, as well as non-numeric features
        if len(e) < 100 or not pd.api.types.is_numeric_dtype(f) or len(e.unique()) == 1:
            continue

        # Compute correlation and store
        correlation, _ = pointbiserialr(x=e, y=f.astype(float))
        correlations[i] = correlation

    # Get most correlated features
    feat = tme_feat[np.abs(correlations).argmax()]
    mo.md(f"""Most correlated feature with survival: `{feat}`

    *{descriptions[feat]}*""")
    return feat, np


@app.cell
def _(df, event_col, feat, mo):
    import plotly.express as px

    fig = px.box(df, x=event_col, y=feat)

    mo.vstack([mo.md("""## Distribution of most correlated feature vs. survival status"""), mo.ui.plotly(fig)])


@app.cell(hide_code=True)
def _(df, feat, mo):
    _text = mo.md(f"""## Kaplan-Meier
    Now that we've found the feature that correlates most strongly with survival,
    let's try to see how it affects the Kaplan-Meier analysis.

    We split the patients into two groups, having a value for `{feat}` either above of below
    the value of the slider. We then plot the Kaplan-Meier curves for both groups.
    """)
    slider = mo.ui.slider(
        start=df[feat].min(),
        stop=df[feat].max(),
        label=f"Select a value of `{feat}` to split patients by.",
        include_input=True,
        step=1e-5,
        full_width=True,
        value=df[feat].median(),
    )
    mo.vstack([_text, slider])
    return (slider,)


@app.cell
def _(df_survival, event_col, feat, mo, np, slider, time_col):
    from lifelines import KaplanMeierFitter

    from aignostics_tme_studio.plotting import kaplan_meier

    def fit_kaplan_meier(df):
        kmf = KaplanMeierFitter()
        kmf.fit(durations=df[time_col].astype(float), event_observed=df[event_col].astype(int), label=df.name)
        return kmf

    def plot_kaplan_meier_groupwise(df):
        kmfs = df.groupby("group").apply(fit_kaplan_meier)
        kmp = kaplan_meier.KaplanMeierPlotter(show_censors=True)
        return kmp.render(kmfs)

    def split_by_value(df, col: str, value: float):
        return np.where(df[col] > value, f"{col} > {value:.2e}", f"{col} < {value:.2e}")

    # Split patients into two groups, having feature above or below the value given by the slider
    df_survival["group"] = split_by_value(df_survival, feat, slider.value)

    # Fit Kaplan-Meier estimator and plot for each group
    _fig = plot_kaplan_meier_groupwise(df_survival.dropna(subset=["group", event_col, time_col]))

    # Display results
    _title = f"Overall survival for patients split by `{feat}` larger or smaller than {slider.value:.2e}. \n"
    mo.vstack([mo.md(_title), mo.ui.plotly(_fig)])


if __name__ == "__main__":
    app.run()
