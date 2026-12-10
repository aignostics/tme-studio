# /// script
# requires-python = ">=3.11,<3.15"
# dependencies = [
#     "aignostics-tme-studio>=0.5.0",
#     "huggingface-hub",
#     "lifelines",
#     "marimo",
#     "numpy",
#     "pandas",
# ]
# ///

import marimo

__generated_with = "0.23.0"
app = marimo.App(width="medium", css_file="", html_head_file="")


@app.cell(hide_code=True)
def _():
    # Imports, show logo
    import marimo as mo
    import pandas as pd

    from aignostics_tme_studio.styling import styling_utils

    styling_utils.get_aignx_logo()
    return mo, pd, styling_utils


@app.cell(hide_code=True)
def _(styling_utils):
    styling_utils.load_css()


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    *This demo runs interactively in molab. Forking the notebook is not necessary to run this demo. After some time of
    inactivity, molab may shut down the demo automatically. Refresh the page to restart the notebook.*
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # OpenTME Demo Notebook


    This notebook is an interactive demo exploring tumor microenvironment (TME) data from TCGA H&E whole slide images,
    made available to academic researchers through Aignostics' OpenTME project.

    Readouts are produced with HETA (H&E Tissue Analysis), a computational pathology application that quantifies cell
    classes, tissue composition, and spatial organization via a sequential inference pipeline covering tissue quality
    control, tissue segmentation, cell detection and classification, tumor zones and tertiary lymphoid structures.

    The cohort presented in this notebook comprises 385 diagnostic bladder cancer slides from the TCGA-BLCA project,
    selected from a total of 457 available slides. One slide was chosen per case to avoid duplication across the cohort;
    where multiple diagnostic samples existed for the same patient, a single representative slide was selected. Clinical
    metadata were obtained from cBioPortal and molecular subtype annotations from Robertson et al. (Cell, 2017).
    """)


@app.cell(hide_code=True)
def _(mo):
    hf_token = mo.ui.text(kind="password", label="Your HF Token from hf.co/settings/tokens")
    mo.vstack([
        mo.md("""## Get access to the data
    OpenTME is hosted on [Hugging Face](https://huggingface.co/datasets/Aignostics/OpenTME) 🤗.
    To access the dataset:

    1. Create a Hugging Face account if you don't have one — sign up for free at hf.co/join.
    2. Request access to OpenTME at huggingface.co/datasets/Aignostics/OpenTME and click "Request Access".
    3. Generate an access token at hf.co/settings/tokens and enter it in the field below to load the dataset.
    """),
        mo.accordion({
            "Click here for detailed instructions on how to create an access token": """
    To create a token on hf.co/settings/tokens:
    1. Click "Create new token"
    2. Do one of the following:
        * Choose token type "Read" and simply create a token that grants read access to all your repositories.
        * Choose token type "Fine-grained". Under "Repositories permissions" search for OpenTME, and check the box "Read
          access to contents of selected repos". This creates a token that allows reading the OpenTME repository only.
    3. Click "create token".
    """
        }),
        hf_token,
    ])
    return (hf_token,)


@app.cell(hide_code=True)
def _(hf_token, pd):
    # Download the OpenTME Bladder dataset features
    from collections.abc import Callable

    from huggingface_hub import errors

    from aignostics_tme_studio.utils import config, data_loading

    hf_access_warning = """***⚠️ Enter your Hugging Face token to be able to download the dataset and use this
        notebook.***"""

    def run_with_token(fn: Callable[..., tuple]):
        token = hf_token.value or None  # don't pass an empty string, instead pass None
        try:
            return fn(token=token), None
        except (errors.RepositoryNotFoundError, ValueError):
            return None, hf_access_warning

    def load_data(token: str | None):
        # Load metadata file from the Github repository
        df_meta = pd.read_csv(config.METADATA_FILE_PATH, index_col=0)

        # Load data from Hugging Face, only for the slides in the metadata
        def load_cohort(table: config.Table, columns: list[str] | None = None) -> pd.DataFrame:
            _df = data_loading.load_table(table, token=token, columns=columns)
            return _df[_df[config.SLIDE_ID].isin(df_meta.index)]

        table_specs = data_loading.load_table_specs(token=token)
        tables = {
            table: load_cohort(table)
            for table in [
                config.Table.CELL_AGGREGATES,
                config.Table.TISSUE_SEGMENTATION_CELL_AGGREGATES,
                config.Table.TUMOR_ZONE_CELL_AGGREGATES,
            ]
        }
        # The neighborhood table is large: skip the identifier columns we do not need
        _spec = table_specs[config.Table.CELL_NEIGHBORHOOD_STATS]
        tables[config.Table.CELL_NEIGHBORHOOD_STATS] = load_cohort(
            config.Table.CELL_NEIGHBORHOOD_STATS,
            columns=[config.SLIDE_ID, *_spec.keys, *[feat.column for feat in _spec.features]],
        )

        # One row per slide with the curated features and metadata
        _curated = data_loading.load_curated_features(token=token)
        df_curated = data_loading.to_wide(_curated, values=config.VALUE, columns=config.FEATURE).reset_index()
        df = df_curated.merge(df_meta, left_on=config.SLIDE_ID, right_on="Slide name", how="inner")
        return df, df_meta, tables, table_specs

    _result, _warning = run_with_token(load_data)
    if _result is None:
        df = pd.DataFrame()
        df_meta = pd.DataFrame()
        tables = {}
        table_specs = {}
        _warning
    else:
        df, df_meta, tables, table_specs = _result
    return config, data_loading, df, df_meta, hf_access_warning, table_specs, tables


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Visualize Model Output

    For each included TCGA slide, OpenTME contains thumbnails of the H&E image and all corresponding model outputs,
    including the tumor zones and the tertiary lymphoid structures (TLS).
    Select the slide and thumbnail type from the dropdown to view the results.
    """)


@app.cell(hide_code=True)
def _(config, df, hf_access_warning, mo):
    if len(df) > 0:
        files = list(df[config.SLIDE_ID])
        tcga_file_dropdown = mo.ui.dropdown(options=files, value=files[0])

        thumbnail_dropdown = mo.ui.dropdown(
            options={filename.removesuffix(".png"): filename for filename in config.THUMBNAIL_FILES},
            label="Select image to display",
            value=config.WSI_THUMBNAIL.removesuffix(".png"),
        )
        _res = mo.vstack([tcga_file_dropdown, thumbnail_dropdown])

    else:
        tcga_file_dropdown = None
        thumbnail_dropdown = None
        _res = mo.md(hf_access_warning)
    _res
    return tcga_file_dropdown, thumbnail_dropdown


@app.cell(hide_code=True)
def _(
    data_loading,
    df,
    hf_token,
    mo,
    tcga_file_dropdown,
    thumbnail_dropdown,
):
    import base64
    from pathlib import Path

    if len(df) > 0:
        img_path = data_loading.download_per_slide_file(
            tcga_file_dropdown.value, thumbnail_dropdown.value, token=hf_token.value
        )
        img_b64 = base64.b64encode(Path(img_path).read_bytes()).decode()

        mime = "image/png"
        _res = mo.Html(f"<img src='data:{mime};base64,{img_b64}' style='width: auto; height: 100%' />")
    else:
        _res = None
    _res


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Cohort Overview
    """)


@app.cell(hide_code=True)
def _(df, df_meta, hf_access_warning, mo):
    if len(df) > 0:
        _options = sorted([col for col in df_meta.columns if "Months" not in col])
        grouping_column = mo.ui.dropdown(label="Select grouping column", options=_options)
        _res = grouping_column
    else:
        grouping_column = None
        _res = mo.md(hf_access_warning)
    _res
    return (grouping_column,)


@app.cell(hide_code=True)
def _(df, grouping_column, mo):
    if len(df) > 0:
        _col = grouping_column.value
        summary = ""
        if _col:
            if _col not in df:
                summary += f"{_col} does not exist in dataframe. No grouping was applied."
            else:
                if df[_col].isna().any():
                    summary += f"Column `{_col}` does not have a value for {df[_col].isna().sum()} samples.\n"
                summary += f"Results are shown grouped by `{_col}`.\n"
                summary += f"\n{df.groupby(_col)[_col].count().to_markdown()}"
        else:
            summary += f"The cohort consists of {len(df)} samples. No grouping was applied."
        _res = mo.vstack([mo.md(summary), df])
    else:
        _res = None
    _res


@app.cell(hide_code=True)
def _(config, df, grouping_column):
    # The group of each slide, to group the plots by
    from aignostics_tme_studio.plotting import distributions
    from aignostics_tme_studio.utils import column_selector, ui_constants

    if len(df) > 0 and grouping_column.value in df:
        grouping = df.set_index(config.SLIDE_ID)[grouping_column.value]
        grouping_name = grouping.name
    else:
        grouping = None
        grouping_name = None
    return column_selector, distributions, grouping, grouping_name, ui_constants


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Cell Class Distribution Across Tissue Types
    This section shows cell classes predicted by the cell classification model, distributed across tissue types
    predicted by the tissue segmentation model.
    """)


@app.cell(hide_code=True)
def _(column_selector, config, df, table_specs, tables, ui_constants):
    if len(df) > 0:
        cc_col_selector = column_selector.FeatureSelector(
            tables[config.Table.TISSUE_SEGMENTATION_CELL_AGGREGATES],
            table_specs[config.Table.TISSUE_SEGMENTATION_CELL_AGGREGATES],
            x_key=config.CELL_TYPE,
            overall=(config.TISSUE_TYPE, tables[config.Table.CELL_AGGREGATES]),
            defaults={ui_constants.FEATURE_DROPDOWN: "CELL_FRACTION", config.TISSUE_TYPE: None},
        )
        cc_dropdowns = cc_col_selector.render_dropdowns()
        _res = cc_dropdowns
    else:
        cc_col_selector = None
        cc_dropdowns = None
        _res = None
    _res
    return cc_col_selector, cc_dropdowns


@app.cell(hide_code=True)
def _(cc_col_selector, cc_dropdowns, df, distributions, grouping, grouping_name, hf_access_warning, mo, ui_constants):
    if len(df) > 0:
        _values = cc_dropdowns.value
        _df = cc_col_selector.extract_feature_columns(grouping=grouping, **_values)
        _feat = _values[ui_constants.FEATURE_DROPDOWN]

        _kwargs = {
            "ytitle": str(_feat),
            "xtitle": "Cell class",
            "title": f"{_feat.name} of each cell class per slide",
            "subtitle": cc_col_selector.describe_selection(**_values),
        }

        _res = distributions.plot_distribution(_df, grouping_column=grouping_name, plot_type="box", **_kwargs)
    else:
        _res = mo.md(hf_access_warning)
    _res


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Cells Across Tumor Zones

    This section shows how a cell class is distributed across the tumor zones: the tumor core, the inner and outer
    invasive margin on either side of the tumor border, and the extratumoral tissue. For example, lymphocytes in the
    tumor core indicate an inflamed tumor, while lymphocytes held back in the invasive margin indicate an excluded
    tumor.
    """)


@app.cell(hide_code=True)
def _(column_selector, config, df, table_specs, tables, ui_constants):
    if len(df) > 0:
        tz_col_selector = column_selector.FeatureSelector(
            tables[config.Table.TUMOR_ZONE_CELL_AGGREGATES],
            table_specs[config.Table.TUMOR_ZONE_CELL_AGGREGATES],
            x_key=config.TUMOR_ZONE,
            defaults={ui_constants.FEATURE_DROPDOWN: "CELL_DENSITY", config.CELL_TYPE: "Lymphocyte"},
        )
        tz_dropdowns = tz_col_selector.render_dropdowns()
        _res = tz_dropdowns
    else:
        tz_col_selector = None
        tz_dropdowns = None
        _res = None
    _res
    return tz_col_selector, tz_dropdowns


@app.cell(hide_code=True)
def _(df, distributions, grouping, grouping_name, hf_access_warning, mo, tz_col_selector, tz_dropdowns, ui_constants):
    if len(df) > 0:
        _values = tz_dropdowns.value
        _df = tz_col_selector.extract_feature_columns(grouping=grouping, **_values)
        _feat = _values[ui_constants.FEATURE_DROPDOWN]

        _kwargs = {
            "ytitle": str(_feat),
            "xtitle": "Tumor zone",
            "title": f"{_feat.name} in each tumor zone per slide",
            "subtitle": tz_col_selector.describe_selection(**_values),
        }

        _res = distributions.plot_distribution(_df, grouping_column=grouping_name, plot_type="box", **_kwargs)
    else:
        _res = mo.md(hf_access_warning)
    _res


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Neighborhood Analysis

    This section explores how different cell types are spatially organized relative to one another. For each cell of
    a center cell class, the cells of every target cell class within a defined radius (20 or 40 μm) are counted.
    Results can be filtered by the region of the center cells: a tissue type or a tumor zone.

    Use the drop-downs to select a feature, center cell class, region and radius. The plot displays the selected
    feature between the center cell class and all its neighbors - cells of any type lying within the selected radius
    of a center cell - restricted to center cells in the selected region.
    """)


@app.cell(hide_code=True)
def _(column_selector, config, df, table_specs, tables):
    if len(df) > 0:
        nb_col_selector = column_selector.FeatureSelector(
            tables[config.Table.CELL_NEIGHBORHOOD_STATS],
            table_specs[config.Table.CELL_NEIGHBORHOOD_STATS],
            x_key=config.TARGET_CELL,
            defaults={config.CENTER_CELL: "Carcinoma cell", config.CENTER_CELL_IN_REGION: "Carcinoma"},
        )
        nb_dropdowns = nb_col_selector.render_dropdowns()
        _res = nb_dropdowns
    else:
        nb_col_selector = None
        nb_dropdowns = None
        _res = None
    _res
    return nb_col_selector, nb_dropdowns


@app.cell(hide_code=True)
def _(df, distributions, grouping, grouping_name, hf_access_warning, mo, nb_col_selector, nb_dropdowns, ui_constants):
    if len(df) > 0:
        _values = nb_dropdowns.value
        _df = nb_col_selector.extract_feature_columns(grouping=grouping, **_values)
        _feat = _values[ui_constants.FEATURE_DROPDOWN]

        _kwargs = {
            "ytitle": str(_feat),
            "xtitle": "Target cell class",
            "title": f"{_feat.name} of each cell class per slide",
            "subtitle": nb_col_selector.describe_selection(**_values),
        }

        _res = distributions.plot_distribution(_df, grouping_column=grouping_name, plot_type="box", **_kwargs)
    else:
        _res = mo.md(hf_access_warning)
    _res


@app.cell(hide_code=True)
def _(mo):
    text = mo.md("""# Tumor Immune Phenotype Classification

    The tumor immune phenotype is classified as inflamed, desert of excluded (IDE), based on the tumor-infiltrating
    lymphocytes (TILs) in carcinoma and stroma within the whole tumor region (tumor core and inner invasive margin).
    It is computed as follows:
    ```
    if lymphocyte fraction in carcinoma > carcinoma threshold:
        classification = inflamed

    elif lymphocyte fraction in stroma > stroma threshold:
        classification = excluded

    else:
        classification = desert
    ```
    """)

    df_survival = "Disease free survival"
    oa_survival = "Overall survival"

    dropdown_metric = mo.ui.dropdown(
        options=["Density", "Fraction"],
        label="Select which metric to use to determine presence of lymphocytes in carcinoma and stroma regions.",
        value="Density",
    )

    dropdown_event = mo.ui.dropdown(
        options=[oa_survival, df_survival],
        label="Select which outcome you are interested in",
        value=oa_survival,
    )
    mo.vstack([text, dropdown_metric, dropdown_event])
    return df_survival, dropdown_event, dropdown_metric


@app.cell(hide_code=True)
def _(df, dropdown_metric, hf_access_warning, mo):
    from aignostics_tme_studio.plotting import tip_classification

    # Slides without carcinoma or stroma in the whole tumor region cannot be classified
    til_columns = [
        tip_classification.COLUMN_DENSITY_CARCINOMA,
        tip_classification.COLUMN_DENSITY_STROMA,
        tip_classification.COLUMN_FRACTION_CARCINOMA,
        tip_classification.COLUMN_FRACTION_STROMA,
    ]

    if len(df) > 0:
        _df = df.dropna(subset=til_columns)

        if dropdown_metric.value == "Density":
            carcinoma_col = _df[tip_classification.COLUMN_DENSITY_CARCINOMA]
            stroma_col = _df[tip_classification.COLUMN_DENSITY_STROMA]
        else:
            carcinoma_col = _df[tip_classification.COLUMN_FRACTION_CARCINOMA]
            stroma_col = _df[tip_classification.COLUMN_FRACTION_STROMA]

        carcinoma_thresh = mo.ui.slider(
            start=carcinoma_col.min(),
            stop=carcinoma_col.max(),
            label="Select a threshold for inflamed tumor (lymphocytes in carcinoma).",
            include_input=True,
            full_width=True,
            step=1e-5,
            value=carcinoma_col.median(),
        )
        stroma_thresh = mo.ui.slider(
            start=stroma_col.min(),
            stop=stroma_col.max(),
            label="Select a threshold for excluded tumor (lymphocytes in stroma).",
            include_input=True,
            full_width=True,
            step=1e-5,
            value=stroma_col.median(),
        )

        _res = mo.vstack([carcinoma_thresh, stroma_thresh])
    else:
        carcinoma_thresh = None
        stroma_thresh = None
        _res = mo.md(hf_access_warning)
    _res
    return carcinoma_thresh, stroma_thresh, til_columns, tip_classification


@app.cell(hide_code=True)
def _(
    carcinoma_thresh,
    df,
    df_survival,
    dropdown_event,
    dropdown_metric,
    mo,
    pd,
    stroma_thresh,
    til_columns,
    tip_classification,
):
    import numpy as np
    from lifelines import CoxPHFitter, KaplanMeierFitter

    from aignostics_tme_studio.plotting import kaplan_meier

    def get_survival_df(df, disease_free: bool = False):
        # Encode survival status as binary column
        if disease_free:
            event_col = "Disease Free Status"
            time_col = "Disease Free (Months)"
        else:
            event_col = "Overall Survival Status"
            time_col = "Overall Survival (Months)"

        df = df.dropna(subset=event_col)
        df["event"] = df[event_col].str[0].astype(int)  # First character in column contains 0 or 1
        df["time"] = df[time_col].astype(float)

        return df

    def fit_kaplan_meier(df):
        kmf = KaplanMeierFitter()
        kmf.fit(durations=df.time, event_observed=df.event, label=df.name)
        return kmf

    def fit_cox_model(df):
        dummies = pd.get_dummies(df["group"], drop_first=True)
        df = pd.concat([df, dummies], axis=1)

        cph = CoxPHFitter(penalizer=0.0001)

        if len(dummies.columns) == 1:
            # only one group, get rid of the grouping column as it throws an error
            cph.fit(df[["time", "event"]], duration_col="time", event_col="event")
        else:
            cph.fit(df[["time", "event", *list(dummies.columns)]], duration_col="time", event_col="event")

        return cph

    def plot_kaplan_meier_groupwise(df):
        kmfs = df.groupby("group").apply(fit_kaplan_meier)
        kmp = kaplan_meier.KaplanMeierPlotter(show_censors=True)
        return kmp.render(kmfs, color_map=tip_classification.IDE_COLORS)

    def format_cox_results(cox):
        metrics = mo.hstack(
            [
                mo.vstack([mo.md("""**Cox hazard ratios:**"""), mo.md(cox.hazard_ratios_.to_markdown())]),
                mo.vstack([mo.md("""**95% CI:**"""), mo.md(np.exp(cox.confidence_intervals_).to_markdown())]),
            ],
            align="end",
        )

        footer = """*A hazard ratio above 1 indicates a higher event rate in one group, while below 1 indicates
                a lower event rate.*"""
        return mo.vstack([metrics, mo.md(footer)])

    if len(df) > 0:
        # Get DF with survival encoding and group by tumor immune phenotype
        _disease_free = dropdown_event.value == df_survival
        _df = get_survival_df(df.dropna(subset=til_columns), _disease_free)

        # ************** Computing tumor immune phenotypes ********************

        ide_cls = tip_classification.TIPClassifier(
            df=_df,
            carcinoma_thresh=carcinoma_thresh.value,
            stroma_thresh=stroma_thresh.value,
            metric=dropdown_metric.value,
        )
        _fig_ide = ide_cls.plot_tip_classification()

        # ************** Fitting survival model ********************

        _df["group"] = ide_cls.phenotype_classification

        # drop Nans
        _df = _df.dropna(subset=["group", "event", "time"])

        _fig_kmp = plot_kaplan_meier_groupwise(_df)
        cox = fit_cox_model(_df)

        # ************** Formatting the result ********************

        # Print results as MD string
        _title = "## Kaplan-Meier Curves By Tumor Immune Phenotype"

        _fig_ide.update_layout(
            autosize=False,
            width=520,
            height=400,
        )

        _fig_kmp.update_layout(
            autosize=False,
            width=520,
            height=400,
        )

        _res = mo.hstack([
            mo.vstack([mo.md("## Tumor Immune Phenotype Classification"), _fig_ide], align="center"),
            mo.vstack([mo.md(_title), mo.ui.plotly(_fig_kmp), format_cox_results(cox)], align="center"),
        ])
    else:
        _res = None
    _res


if __name__ == "__main__":
    app.run()
