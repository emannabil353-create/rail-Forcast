"""
UK Train Rides | Performance Dashboard
A Streamlit dashboard for demand forecasting and model evaluation.

Supported data files (place them beside app.py):
  daily_actual.csv or daily_actual.xlsx
  april_predictions.csv or april_predictions.xlsx
  model_scores.csv or model_scores.xlsx
  forecast_may.csv or forecast_may.xlsx

Run:
  python -m streamlit run app.py
"""
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="UK Train Rides | Performance Dashboard",
    page_icon="🚆",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ------------------------------ Theme -----------------------------------------
NAVY = "#172554"
NAVY_DARK = "#0B1638"
BLUE = "#2563EB"
LAVENDER = "#EEF2FF"
TEAL = "#0D9488"
AMBER = "#D97706"
SLATE = "#475569"
INK = "#1E293B"
MUTED = "#64748B"
WHITE = "#FFFFFF"
GRID_COLOR = "#E2E8F0"


def _light_altair_theme():
    return {
        "config": {
            "background": "transparent",
            "view": {"fill": "transparent", "stroke": "transparent"},
            "title": {"color": INK, "font": "Inter, sans-serif"},
            "axis": {
                "labelColor": SLATE,
                "titleColor": INK,
                "gridColor": GRID_COLOR,
                "domainColor": "#CBD5E1",
                "tickColor": "#CBD5E1",
                "labelFont": "Inter, sans-serif",
                "titleFont": "Inter, sans-serif",
            },
            "legend": {
                "labelColor": INK,
                "titleColor": INK,
                "labelFont": "Inter, sans-serif",
                "titleFont": "Inter, sans-serif",
            },
        }
    }


alt.themes.register("uk_rail_light", _light_altair_theme)
alt.themes.enable("uk_rail_light")

TRAIN_SVG_SIDEBAR = """
<svg width="26" height="26" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg" style="flex-shrink:0;">
  <rect x="4" y="3" width="16" height="14" rx="4" fill="#38BDF8" fill-opacity="0.22" stroke="#7DD3FC" stroke-width="1.8"/>
  <path d="M7 7.5H17M7 11.5H17" stroke="#E0F2FE" stroke-width="1.6" stroke-linecap="round"/>
  <circle cx="8.5" cy="14.5" r="1.2" fill="#FBBF24"/>
  <circle cx="15.5" cy="14.5" r="1.2" fill="#FBBF24"/>
  <path d="M7 20L9.5 17M17 20L14.5 17M6 20H18" stroke="#BAE6FD" stroke-width="1.8" stroke-linecap="round"/>
</svg>
"""

TRAIN_SVG_HERO = """
<svg width="118" height="86" viewBox="0 0 120 88" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
  <ellipse cx="60" cy="79" rx="44" ry="5" fill="#060D24" fill-opacity="0.45"/>
  <rect x="24" y="14" width="72" height="50" rx="14" fill="#FFFFFF" fill-opacity="0.14" stroke="#93C5FD" stroke-width="2.4"/>
  <rect x="33" y="23" width="54" height="18" rx="6" fill="#0F172A" fill-opacity="0.45" stroke="#BFDBFE" stroke-width="1.5"/>
  <line x1="51" y1="23" x2="51" y2="41" stroke="#93C5FD" stroke-width="1.4"/>
  <line x1="69" y1="23" x2="69" y2="41" stroke="#93C5FD" stroke-width="1.4"/>
  <rect x="33" y="47" width="54" height="7" rx="3.5" fill="#60A5FA" fill-opacity="0.45"/>
  <circle cx="40" cy="58" r="3.5" fill="#FBBF24"/>
  <circle cx="80" cy="58" r="3.5" fill="#FBBF24"/>
  <path d="M36 74L45 64M84 74L75 64M26 74H94" stroke="#DBEAFE" stroke-width="2.6" stroke-linecap="round"/>
</svg>
"""

st.markdown(
    f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
    html, body, [class*="css"] {{ font-family: Inter, sans-serif; color-scheme: light; }}
    .stApp {{ background: #F4F5FA; color: {INK}; }}
    [data-testid="stHeader"] {{ background: transparent; }}
    [data-testid="stSidebar"] {{
        background: linear-gradient(180deg, {NAVY_DARK} 0%, {NAVY} 100%);
        border-right: 1px solid rgba(255,255,255,.08);
    }}
    [data-testid="stSidebar"] * {{ color: #F5F7FF !important; }}
    [data-testid="stSidebar"] [data-testid="stRadio"] label {{
        padding: 9px 12px; border-radius: 9px; margin: 3px 0;
    }}
    [data-testid="stSidebar"] [data-testid="stRadio"] label:hover {{
        background: rgba(255,255,255,.10);
    }}
    .block-container {{ padding: 1.3rem 2rem 2.5rem 2rem; max-width: 1600px; }}
    .hero {{
        background: linear-gradient(105deg, {NAVY_DARK} 0%, #1E3A8A 58%, #3B5998 100%);
        color: white; border-radius: 16px; padding: 22px 28px;
        margin: 0 0 18px 0; display: flex; align-items: center; justify-content: space-between;
        gap: 16px; box-shadow: 0 8px 24px rgba(16,32,75,.16);
    }}
    .hero-kicker {{ font-size: .72rem; letter-spacing: 2px; font-weight: 700; opacity: .82; }}
    .hero-title {{ font-size: 1.8rem; font-weight: 800; margin-top: 4px; line-height: 1.2; }}
    .hero-sub {{ font-size: .88rem; opacity: .86; margin-top: 5px; }}
    .hero-icon {{ opacity: .92; flex-shrink: 0; }}
    .section-title {{
        font-size: 1.02rem; font-weight: 800; color: {NAVY};
        margin: 15px 0 10px 0; padding-bottom: 7px;
        border-bottom: 2px solid #DDE2F0;
    }}
    .kpi-card {{
        background: {WHITE}; border: 1px solid #E6E9F2; border-radius: 13px;
        padding: 15px 16px 13px 16px; min-height: 112px;
        box-shadow: 0 3px 12px rgba(20,35,75,.055);
    }}
    .kpi-label {{ color: {MUTED}; font-size: .70rem; font-weight: 800;
        letter-spacing: .7px; text-transform: uppercase; }}
    .kpi-value {{ color: {NAVY}; font-size: 1.65rem; font-weight: 800;
        margin-top: 7px; line-height: 1.15; }}
    .kpi-help {{ color: {MUTED}; font-size: .73rem; margin-top: 5px; }}
    .panel {{
        background: white; border: 1px solid #E6E9F2; border-radius: 13px;
        padding: 14px 16px; box-shadow: 0 3px 12px rgba(20,35,75,.045);
        margin-bottom: 12px;
    }}
    .panel-heading {{ color: {NAVY}; font-size: .92rem; font-weight: 800; margin-bottom: 2px; }}
    .panel-caption {{ color: {MUTED}; font-size: .73rem; margin-bottom: 10px; }}
    .insight {{
        background: {LAVENDER}; border-left: 4px solid {BLUE};
        border-radius: 8px; padding: 11px 14px; color: {INK};
        font-size: .83rem; margin: 8px 0 12px 0;
    }}
    .sidebar-brand-wrap {{ display: flex; align-items: center; gap: 10px; }}
    .sidebar-brand {{ font-size: 1.03rem; font-weight: 800; letter-spacing: .5px; }}
    .sidebar-caption {{ font-size: .70rem; opacity: .75; margin-top: 2px; }}

    /* Force light background & crisp dark text on tables and download button */
    div[data-testid="stDataFrame"], div[data-testid="stTable"] {{
        background: {WHITE} !important;
        color: {INK} !important;
        border: 1px solid #E6E9F2;
        border-radius: 10px;
        overflow: hidden;
    }}
    div[data-testid="stTable"] table {{
        width: 100%;
        background: {WHITE} !important;
        color: {INK} !important;
        border-collapse: collapse;
    }}
    div[data-testid="stTable"] th {{
        background: #F1F5F9 !important;
        color: {NAVY} !important;
        font-weight: 700 !important;
        border-bottom: 1px solid #CBD5E1 !important;
        text-align: left !important;
    }}
    div[data-testid="stTable"] td {{
        background: {WHITE} !important;
        color: {INK} !important;
        border-bottom: 1px solid #E2E8F0 !important;
    }}
    div[data-testid="stTable"] tr:nth-child(even) td {{
        background: #F8FAFC !important;
    }}
    div[data-testid="stDownloadButton"] button {{
        background: {BLUE} !important;
        color: {WHITE} !important;
        border: none !important;
        border-radius: 8px !important;
        font-weight: 600 !important;
    }}
    div[data-testid="stDownloadButton"] button:hover {{
        background: {NAVY} !important;
        color: {WHITE} !important;
    }}

    footer {{ visibility: hidden; }}
    @media (max-width: 768px) {{
        .hero-icon {{ display: none; }}
    }}
    </style>
    """,
    unsafe_allow_html=True,
)

# ------------------------------ Chart helpers ---------------------------------
PALETTE = [NAVY_DARK, TEAL, BLUE, AMBER, SLATE]


def make_line_chart(df: pd.DataFrame, height: int = 300, colors: list[str] | None = None):
    """Render a clean multi-series or single-series line chart on a transparent/light background."""
    melted = (
        df.reset_index()
        .rename(columns={df.index.name or "index": "Date"})
        .melt(id_vars="Date", var_name="Series", value_name="Value")
        .dropna(subset=["Value"])
    )
    active_colors = colors if colors else PALETTE[: max(1, melted["Series"].nunique())]
    domain = list(dict.fromkeys(melted["Series"].tolist()))

    chart = (
        alt.Chart(melted)
        .mark_line(strokeWidth=2.5)
        .encode(
            x=alt.X(
                "Date:T",
                title="Date",
                axis=alt.Axis(labelColor=SLATE, titleColor=INK, gridColor=GRID_COLOR),
            ),
            y=alt.Y(
                "Value:Q",
                title="Journeys",
                scale=alt.Scale(zero=False),
                axis=alt.Axis(labelColor=SLATE, titleColor=INK, gridColor=GRID_COLOR),
            ),
            color=alt.Color(
                "Series:N",
                title="Series",
                scale=alt.Scale(domain=domain, range=active_colors[: len(domain)]),
                legend=alt.Legend(labelColor=INK, titleColor=INK),
            ),
            tooltip=[
                alt.Tooltip("Date:T", title="Date"),
                alt.Tooltip("Series:N", title="Series"),
                alt.Tooltip("Value:Q", title="Journeys", format=",.1f"),
            ],
        )
        .properties(height=height, background="transparent")
        .configure_view(fill="transparent", stroke="transparent")
        .interactive()
    )
    st.altair_chart(chart, use_container_width=True)


def make_mae_bar_chart(scores_df: pd.DataFrame, height: int = 290, bar_color: str = BLUE):
    bar_df = (
        scores_df[["MAE"]]
        .dropna()
        .sort_values("MAE", ascending=True)
        .reset_index()
        .rename(columns={scores_df.index.name or "index": "Model"})
    )
    chart = (
        alt.Chart(bar_df)
        .mark_bar(cornerRadiusEnd=6, color=bar_color)
        .encode(
            x=alt.X(
                "MAE:Q",
                title="MAE (lower is better)",
                axis=alt.Axis(labelColor=SLATE, titleColor=INK, gridColor=GRID_COLOR),
            ),
            y=alt.Y(
                "Model:N",
                sort=alt.EncodingSortField(field="MAE", order="ascending"),
                title="Model",
                axis=alt.Axis(labelColor=INK, titleColor=INK, gridColor=GRID_COLOR),
            ),
            tooltip=[
                alt.Tooltip("Model:N", title="Model"),
                alt.Tooltip("MAE:Q", title="MAE", format=",.2f"),
            ],
        )
        .properties(height=height, background="transparent")
        .configure_view(fill="transparent", stroke="transparent")
    )
    st.altair_chart(chart, use_container_width=True)


# ------------------------------ Sidebar ---------------------------------------
with st.sidebar:
    st.markdown(
        f'<div class="sidebar-brand-wrap">{TRAIN_SVG_SIDEBAR}'
        f'<div><div class="sidebar-brand">UK TRAIN RIDES</div>'
        f'<div class="sidebar-caption">PERFORMANCE & DEMAND INSIGHTS</div></div></div>',
        unsafe_allow_html=True,
    )
    st.markdown("---")
    page = st.radio(
        "NAVIGATION",
        ["Overview", "Model performance", "May forecast"],
        label_visibility="visible",
    )
    st.markdown("---")
    st.caption("Forecasting dashboard · 2024")

# ------------------------------ Data loading ----------------------------------
BASE_DIR = Path(__file__).resolve().parent
DATA_FILES = {
    "actual": ("daily_actual.csv", "daily_actual.xlsx"),
    "april": ("april_predictions.csv", "april_predictions.xlsx"),
    "scores": ("model_scores.csv", "model_scores.xlsx"),
    "may": ("forecast_may.csv", "forecast_may.xlsx"),
}


def read_table(base_names, **kwargs):
    """Read the CSV version when present, otherwise use the Excel version."""
    for filename in base_names:
        path = BASE_DIR / filename
        if path.exists():
            if path.suffix.lower() == ".csv":
                return pd.read_csv(path, **kwargs)
            return pd.read_excel(path, **kwargs)
    raise FileNotFoundError(f"{base_names[0]} (or {base_names[1]})")


@st.cache_data
def load_data():
    actual_df = read_table(DATA_FILES["actual"], index_col=0)
    actual_df.index = pd.to_datetime(actual_df.index, errors="coerce")
    actual = pd.to_numeric(actual_df.iloc[:, 0], errors="coerce").dropna().sort_index()

    april = read_table(DATA_FILES["april"], index_col=0)
    april.index = pd.to_datetime(april.index, errors="coerce")
    april = april.apply(pd.to_numeric, errors="coerce").dropna(how="all").sort_index()

    scores = read_table(DATA_FILES["scores"], index_col=0)
    scores.index = scores.index.astype(str)
    scores = scores.apply(pd.to_numeric, errors="coerce")

    may = read_table(DATA_FILES["may"])
    if "date" in may.columns:
        may["date"] = pd.to_datetime(may["date"], errors="coerce")
        may = may.set_index("date")
    else:
        may.index = pd.to_datetime(may.index, errors="coerce")
    if "forecast" not in may.columns:
        numeric_cols = may.select_dtypes(include="number").columns
        if len(numeric_cols) == 0:
            raise ValueError("forecast_may needs a numeric 'forecast' column.")
        may = may.rename(columns={numeric_cols[0]: "forecast"})
    may["forecast"] = pd.to_numeric(may["forecast"], errors="coerce")
    return actual, april, scores, may.dropna(subset=["forecast"]).sort_index()


try:
    actual, april, scores, may = load_data()
except Exception as exc:
    st.markdown(
        f'<div class="hero"><div><div class="hero-kicker">UK TRAIN RIDES</div>'
        f'<div class="hero-title">Performance & Demand Dashboard</div>'
        f'<div class="hero-sub">Railway demand forecasting and model evaluation</div></div>'
        f'<div class="hero-icon">{TRAIN_SVG_HERO}</div></div>',
        unsafe_allow_html=True,
    )
    st.error(f"Could not load the project data: {exc}")
    st.info(
        "Make sure app.py is in the same folder as the four data files. "
        "Both .csv and .xlsx formats are supported."
    )
    st.stop()

if "MAE" not in scores.columns or scores["MAE"].dropna().empty:
    st.error("The model_scores file must contain a numeric MAE column.")
    st.stop()

best_model = scores["MAE"].idxmin()
best_mae = float(scores.loc[best_model, "MAE"])
baseline_mae = scores.loc["Mean Baseline", "MAE"] if "Mean Baseline" in scores.index else None
may_total = float(may["forecast"].sum())
may_average = float(may["forecast"].mean())
april_actual = actual.loc["2024-04-01":"2024-04-30"]
april_total = float(april_actual.sum()) if not april_actual.empty else None

# ------------------------------ Header -----------------------------------------
st.markdown(
    f'<div class="hero">'
    f'<div><div class="hero-kicker">OPERATIONS, PUNCTUALITY & SERVICE RELIABILITY</div>'
    f'<div class="hero-title">UK Train Rides</div>'
    f'<div class="hero-sub">Railway Performance Overview · Demand forecasting dashboard</div></div>'
    f'<div class="hero-icon">{TRAIN_SVG_HERO}</div>'
    f'</div>',
    unsafe_allow_html=True,
)


def kpi(label, value, help_text, accent=BLUE):
    st.markdown(
        f'<div class="kpi-card" style="border-top:4px solid {accent}">'
        f'<div class="kpi-label">{label}</div>'
        f'<div class="kpi-value">{value}</div>'
        f'<div class="kpi-help">{help_text}</div></div>',
        unsafe_allow_html=True,
    )


def section(title):
    st.markdown(f'<div class="section-title">{title}</div>', unsafe_allow_html=True)


# ------------------------------ Overview ---------------------------------------
if page == "Overview":
    section("Railway performance overview")
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        kpi("Best performing model", str(best_model), "Lowest MAE on April test data", BLUE)
    with c2:
        kpi("Average model error", f"{best_mae:,.1f}", "Journeys per day · MAE", TEAL)
    with c3:
        kpi("May forecast total", f"{may_total:,.0f}", "Predicted journeys for the month", NAVY)
    with c4:
        kpi("May daily average", f"{may_average:,.0f}", "Predicted journeys per day", AMBER)

    left, right = st.columns([1.35, 1])
    with left:
        st.markdown(
            '<div class="panel"><div class="panel-heading">Journey demand · April actual vs predictions</div>'
            '<div class="panel-caption">Compare real April journeys with selected model predictions</div>',
            unsafe_allow_html=True,
        )
        models = [col for col in april.columns if col != "Actual"]
        defaults = [m for m in ["Mean Baseline", best_model] if m in models]
        selected = st.multiselect("Models to display", models, default=defaults, key="overview_models")
        plot_cols = (["Actual"] if "Actual" in april.columns else []) + selected
        if plot_cols:
            make_line_chart(april[plot_cols], height=275, colors=[NAVY_DARK, AMBER, TEAL, BLUE, SLATE])
        else:
            st.info("No prediction columns were found in april_predictions.")
        st.markdown("</div>", unsafe_allow_html=True)

    with right:
        st.markdown(
            '<div class="panel"><div class="panel-heading">Model error comparison</div>'
            '<div class="panel-caption">Lower MAE means a more accurate model</div>',
            unsafe_allow_html=True,
        )
        make_mae_bar_chart(scores, height=325, bar_color=BLUE)
        st.markdown("</div>", unsafe_allow_html=True)

    left2, right2 = st.columns([1, 1])
    with left2:
        section("May demand forecast")
        make_line_chart(may[["forecast"]].rename(columns={"forecast": "May forecast"}), height=230, colors=[TEAL])
    with right2:
        section("Key insights")
        st.markdown(
            f'<div class="insight"><b>Best model:</b> {best_model} achieved the lowest April MAE '
            f'({best_mae:,.1f} journeys per day).</div>',
            unsafe_allow_html=True,
        )
        if baseline_mae is not None and pd.notna(baseline_mae):
            base_val = float(baseline_mae)
            improvement = ((base_val - best_mae) / base_val * 100) if base_val else 0.0
            st.markdown(
                f'<div class="insight"><b>Baseline comparison:</b> the simple average model MAE '
                f'was {base_val:,.1f} journeys per day ({improvement:.1f}% error reduction).</div>',
                unsafe_allow_html=True,
            )
        if april_total is not None:
            st.markdown(
                f'<div class="insight"><b>April actual demand:</b> {april_total:,.0f} journeys '
                f'were recorded across the available April dates.</div>',
                unsafe_allow_html=True,
            )

# ------------------------------ Model performance -----------------------------
elif page == "Model performance":
    section("Model performance · April holdout test")
    st.write(
        "Models were trained using January–March data and evaluated against actual April demand."
    )
    c1, c2, c3 = st.columns(3)
    with c1:
        kpi("Best model", str(best_model), "Lowest MAE", BLUE)
    with c2:
        kpi("Best MAE", f"{best_mae:,.2f}", "Journeys per day", NAVY)
    with c3:
        rmse_best = scores.loc[best_model, "RMSE"] if "RMSE" in scores.columns else float("nan")
        kpi("Best model RMSE", f"{rmse_best:,.2f}" if pd.notna(rmse_best) else "—",
            "Penalises larger errors", TEAL)

    left, right = st.columns([1, 1])
    with left:
        section("Evaluation metrics")
        st.table(scores.round(2))
    with right:
        section("MAE by model")
        make_mae_bar_chart(scores, height=300, bar_color=BLUE)

    section("April actual vs model predictions")
    models = [col for col in april.columns if col != "Actual"]
    selected = st.multiselect("Choose models", models, default=models[:3], key="performance_models")
    plot_cols = (["Actual"] if "Actual" in april.columns else []) + selected
    if plot_cols:
        make_line_chart(april[plot_cols], height=360, colors=[NAVY_DARK, TEAL, BLUE, AMBER, SLATE])

    st.caption(
        "MAE is the average absolute error. RMSE gives more weight to large errors. "
        "MAPE expresses the error as a percentage."
    )

# ------------------------------ May forecast -----------------------------------
else:
    section("May demand forecast")
    st.write(
        f"The selected model, **{best_model}**, was retrained on the available January–April "
        "data and used to forecast May."
    )
    c1, c2, c3 = st.columns(3)
    with c1:
        kpi("Forecast total · May", f"{may_total:,.0f}", "Predicted journeys", BLUE)
    with c2:
        kpi("Average per day", f"{may_average:,.0f}", "Predicted journeys", NAVY)
    with c3:
        kpi("April actual total", f"{april_total:,.0f}" if april_total is not None else "—",
            "Recorded journeys", TEAL)

    section("Actual demand and May forecast")
    combined = pd.concat(
        [actual.rename("Actual demand"), may["forecast"].rename("May forecast")],
        axis=1,
    )
    make_line_chart(combined, height=370, colors=[NAVY_DARK, TEAL])

    section("Daily forecast details")
    may_display = may[["forecast"]].rename(columns={"forecast": "Predicted journeys"}).copy()
    may_display.index = may_display.index.strftime("%Y-%m-%d")
    may_display.index.name = "date"
    may_display["Predicted journeys"] = may_display["Predicted journeys"].round(0).astype(int)
    st.table(may_display)
    st.download_button(
        "⬇ Download May forecast CSV",
        may.reset_index().to_csv(index=False).encode("utf-8"),
        file_name="forecast_may.csv",
        mime="text/csv",
    )

st.markdown(
    '<div style="text-align:center;color:#8992A8;font-size:.72rem;padding-top:22px">'
    'UK Train Rides · Demand Forecast Dashboard</div>',
    unsafe_allow_html=True,
)
