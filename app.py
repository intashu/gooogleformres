import io
from typing import Optional, Tuple

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import requests
import streamlit as st
from streamlit_autorefresh import st_autorefresh

st.set_page_config(
    page_title="Stormwater Training Feedback Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# -----------------------------
# Defaults
# -----------------------------
DEFAULT_SHEET_ID = "1r2T2VBSXNc0n94_IGX6KLk_KQ55c4zFH08Z9wxN9P_g"
DEFAULT_GID = "1766704549"
DEFAULT_TITLE = "Integrated Stormwater Drainage Planning & Dashboard"
DEFAULT_SUBTITLE = "Interactive live dashboard for the GIZ - GOPA Tech training feedback responses."

# -----------------------------
# Styling
# -----------------------------
CUSTOM_CSS = """
<style>
:root {
  --bg: #061225;
  --card: rgba(15, 25, 53, 0.86);
  --card-2: rgba(18, 31, 64, 0.92);
  --stroke: rgba(135, 170, 255, 0.18);
  --text: #f7fbff;
  --muted: #95a8cb;
  --aqua: #53e0d5;
  --blue: #7aa2ff;
  --green: #39d98a;
  --amber: #f5c451;
}

[data-testid="stAppViewContainer"] {
  background:
    radial-gradient(circle at 18% 8%, rgba(67, 93, 255, 0.16), transparent 30%),
    radial-gradient(circle at 78% 22%, rgba(83, 224, 213, 0.14), transparent 24%),
    linear-gradient(180deg, #081427 0%, #05101f 100%);
  color: var(--text);
}

[data-testid="stHeader"] { background: transparent; }
[data-testid="stSidebar"] {
  background: linear-gradient(180deg, rgba(8,20,39,0.98) 0%, rgba(6,14,30,0.98) 100%);
  border-right: 1px solid rgba(135,170,255,0.12);
}

/* Download button styling */
div[data-testid="stDownloadButton"] > button {
  background: #ffffff !important;
  color: #000000 !important;
  border: 1px solid rgba(255,255,255,0.9) !important;
  border-radius: 999px !important;
  font-weight: 700 !important;
  box-shadow: 0 10px 24px rgba(0,0,0,0.18);
}
div[data-testid="stDownloadButton"] > button:hover {
  background: #f2f2f2 !important;
  color: #000000 !important;
  border-color: #ffffff !important;
}
div[data-testid="stDownloadButton"] > button:focus:not(:active) {
  color: #000000 !important;
  border-color: #ffffff !important;
  box-shadow: 0 0 0 0.2rem rgba(255,255,255,0.25) !important;
}

.block-container {
  padding-top: 1.1rem;
  padding-bottom: 2rem;
  max-width: 1400px;
}

.hero-card, .glass-card {
  background: linear-gradient(180deg, rgba(16, 26, 53, 0.92) 0%, rgba(9, 18, 37, 0.94) 100%);
  border: 1px solid var(--stroke);
  box-shadow: 0 22px 50px rgba(0, 0, 0, 0.28);
  border-radius: 24px;
}

.hero-card {
  padding: 1.2rem 1.4rem 1.15rem 1.4rem;
  min-height: 220px;
  position: relative;
  overflow: hidden;
}
.hero-card::after {
  content: "";
  position: absolute;
  right: -50px;
  bottom: -50px;
  width: 210px;
  height: 210px;
  background: radial-gradient(circle, rgba(83,224,213,0.28) 0%, rgba(83,224,213,0.03) 45%, transparent 68%);
}

.section-title {
  font-size: 1.22rem;
  font-weight: 700;
  margin-bottom: 0.75rem;
}
.hero-title {
  font-size: 2.05rem;
  line-height: 1.05;
  font-weight: 800;
  margin: 0 0 0.55rem 0;
}
.hero-subtitle {
  color: var(--muted);
  font-size: 0.98rem;
  line-height: 1.6;
  max-width: 92%;
}
.pill-row { margin-top: 1rem; display: flex; flex-wrap: wrap; gap: 0.55rem; }
.pill {
  display: inline-flex;
  padding: 0.42rem 0.8rem;
  border-radius: 999px;
  background: rgba(122,162,255,0.11);
  color: #edf3ff;
  border: 1px solid rgba(122,162,255,0.18);
  font-size: 0.78rem;
}
.snapshot {
  display: inline-flex;
  margin-top: 0.75rem;
  padding: 0.55rem 0.88rem;
  border-radius: 999px;
  background: rgba(255,255,255,0.05);
  color: #d9e6ff;
  border: 1px solid rgba(255,255,255,0.08);
  font-size: 0.78rem;
}
.kpi-card {
  background: linear-gradient(180deg, rgba(13, 22, 46, 0.9) 0%, rgba(8, 15, 30, 0.92) 100%);
  border: 1px solid var(--stroke);
  border-radius: 20px;
  padding: 0.92rem 1rem 0.88rem 1rem;
  min-height: 122px;
  box-shadow: 0 12px 28px rgba(0, 0, 0, 0.18);
}
.kpi-label {
  color: #7f95bd;
  font-size: 0.72rem;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  margin-bottom: 0.45rem;
}
.kpi-value {
  font-size: 2rem;
  line-height: 1;
  font-weight: 800;
  margin-bottom: 0.35rem;
}
.kpi-note {
  color: #cfe1ff;
  font-size: 0.8rem;
}
.glass-card {
  padding: 1rem 1.1rem 1.1rem 1.1rem;
  min-height: 100%;
}
.feedback-box {
  background: rgba(255,255,255,0.045);
  border: 1px solid rgba(255,255,255,0.08);
  border-radius: 16px;
  padding: 0.85rem 0.95rem;
  margin-bottom: 0.7rem;
}
.feedback-label {
  color: #b5c7e8;
  font-size: 0.8rem;
  margin-bottom: 0.2rem;
}
.feedback-text {
  color: #f8fbff;
  font-size: 0.96rem;
}
.summary-item { margin-bottom: 0.95rem; }
.summary-label-row {
  display: flex; justify-content: space-between; gap: 0.75rem; margin-bottom: 0.25rem;
  font-size: 0.88rem;
}
.summary-label { color: #dce8ff; }
.summary-value { color: #f5fbff; font-weight: 700; }
.summary-bar {
  height: 9px;
  background: rgba(255,255,255,0.08);
  border-radius: 999px;
  overflow: hidden;
}
.summary-fill {
  height: 100%;
  border-radius: 999px;
  background: linear-gradient(90deg, var(--aqua) 0%, var(--blue) 100%);
}
.table-shell {
  background: linear-gradient(180deg, rgba(10, 18, 38, 0.96) 0%, rgba(7, 14, 28, 0.98) 100%);
  border: 1px solid var(--stroke);
  border-radius: 22px;
  padding: 1rem 1rem 0.2rem 1rem;
  box-shadow: 0 22px 50px rgba(0,0,0,0.28);
}
.small-caption { color: var(--muted); font-size: 0.82rem; }
hr.soft {
  border: none;
  border-top: 1px solid rgba(255,255,255,0.08);
  margin: 0.6rem 0 1rem;
}
</style>
"""

st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# -----------------------------
# Utilities
# -----------------------------


def deduplicate_columns(columns) -> list[str]:
    seen = {}
    output = []
    for col in columns:
        base = str(col).strip() if str(col).strip() else "Unnamed"
        count = seen.get(base, 0)
        if count == 0:
            output.append(base)
        else:
            output.append(f"{base} ({count+1})")
        seen[base] = count + 1
    return output


def get_series(df: pd.DataFrame, col: Optional[str]) -> pd.Series:
    if not col or col not in df.columns:
        return pd.Series(dtype=object)
    data = df[col]
    if isinstance(data, pd.DataFrame):
        if data.shape[1] == 0:
            return pd.Series(dtype=object)
        return data.iloc[:, 0]
    return data


def scalar_float(value, default: float = 0.0) -> float:
    if value is None:
        return default
    if isinstance(value, pd.DataFrame):
        if value.empty:
            return default
        value = value.iloc[0, 0]
    elif isinstance(value, pd.Series):
        if value.empty:
            return default
        non_null = value.dropna()
        if non_null.empty:
            return default
        value = non_null.iloc[0]
    try:
        value = float(value)
    except (TypeError, ValueError):
        return default
    if pd.isna(value):
        return default
    return value


def clamp_pct(value) -> float:
    return max(0.0, min(100.0, scalar_float(value, 0.0)))
def normalize_col_map(df: pd.DataFrame) -> dict:
    return {c.lower().strip(): c for c in df.columns}


def find_col(df: pd.DataFrame, keywords: list[str]) -> Optional[str]:
    cmap = normalize_col_map(df)
    for key in keywords:
        for lower, orig in cmap.items():
            if key in lower:
                return orig
    return None


def to_yes_pct(series: pd.Series) -> float:
    if series is None or series.empty:
        return 0.0
    s = series.astype(str).str.strip().str.lower()
    valid = s[s.ne("")]
    if valid.empty:
        return 0.0
    yes = valid.isin(["yes", "y", "true", "1"]).sum()
    return round((yes / len(valid)) * 100, 1)


def to_good_pct(series: pd.Series) -> float:
    if series is None or series.empty:
        return 0.0
    s = series.astype(str).str.strip().str.lower()
    valid = s[s.ne("")]
    if valid.empty:
        return 0.0
    good = valid.isin(["good", "very good", "excellent", "useful", "high"])
    return round((good / len(valid)) * 100, 1)


def export_csv_url(sheet_id: str, gid: str) -> str:
    return f"https://docs.google.com/spreadsheets/d/{sheet_id}/export?format=csv&gid={gid}"


@st.cache_data(ttl=2, show_spinner=False)
def load_google_sheet_csv(sheet_id: str, gid: str) -> pd.DataFrame:
    url = export_csv_url(sheet_id, gid)
    r = requests.get(url, timeout=25)
    r.raise_for_status()
    df = pd.read_csv(io.StringIO(r.text))
    return df


@st.cache_data(ttl=2, show_spinner=False)
def load_apps_script_json(apps_script_url: str) -> pd.DataFrame:
    r = requests.get(apps_script_url, timeout=25)
    r.raise_for_status()
    payload = r.json()
    if isinstance(payload, dict) and "data" in payload:
        data = payload["data"]
    elif isinstance(payload, list):
        data = payload
    else:
        raise ValueError("Unsupported JSON structure from Apps Script endpoint")
    return pd.DataFrame(data)


def load_data(source_mode: str, sheet_id: str, gid: str, apps_script_url: str) -> Tuple[pd.DataFrame, str]:
    if source_mode == "Google Sheet CSV":
        return load_google_sheet_csv(sheet_id, gid), export_csv_url(sheet_id, gid)
    return load_apps_script_json(apps_script_url), apps_script_url


def clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out.columns = deduplicate_columns(out.columns)
    for col in out.columns:
        series = get_series(out, col)
        if series.dtype == object:
            out[col] = series.fillna("").astype(str).str.strip()
    ts_col = find_col(out, ["timestamp", "date", "time"])
    if ts_col:
        out[ts_col] = pd.to_datetime(get_series(out, ts_col), errors="coerce")
    return out


def latest_non_empty(df: pd.DataFrame, col: Optional[str]) -> str:
    vals = get_series(df, col).dropna().astype(str)
    vals = vals[vals.str.strip().ne("")]
    if vals.empty:
        return "—"
    return vals.iloc[-1]


def build_gauge(value: float) -> go.Figure:
    value = clamp_pct(value)
    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=value,
            number={"suffix": "%", "font": {"size": 34, "color": "#F7FBFF"}},
            title={"text": "Positive response", "font": {"size": 16, "color": "#B5C7E8"}},
            gauge={
                "axis": {"range": [0, 100], "tickwidth": 0, "tickcolor": "rgba(0,0,0,0)", "showticklabels": False},
                "bar": {"color": "#53E0D5", "thickness": 0.25},
                "bgcolor": "rgba(255,255,255,0.06)",
                "borderwidth": 0,
                "steps": [
                    {"range": [0, 50], "color": "rgba(255,255,255,0.04)"},
                    {"range": [50, 100], "color": "rgba(255,255,255,0.04)"},
                ],
            },
        )
    )
    fig.update_layout(
        margin=dict(l=20, r=20, t=40, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=260,
    )
    return fig


def render_summary_bar(label: str, pct: float):
    pct = clamp_pct(pct)
    st.markdown(
        f"""
        <div class="summary-item">
          <div class="summary-label-row">
            <div class="summary-label">{label}</div>
            <div class="summary-value">{pct:.0f}%</div>
          </div>
          <div class="summary-bar"><div class="summary-fill" style="width:{pct:.0f}%;"></div></div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def make_table_df(df: pd.DataFrame) -> pd.DataFrame:
    name_col = find_col(df, ["participant", "name"])
    designation_col = find_col(df, ["designation", "office"])
    useful_col = find_col(df, ["training & workshop useful", "training useful"])
    daily_use_col = find_col(df, ["daily field", "daily task"])
    future_col = find_col(df, ["future trainings", "future workshop"])
    email_col = find_col(df, ["email"])

    cols = [c for c in [name_col, email_col, designation_col, useful_col, daily_use_col, future_col] if c and c in df.columns]
    table = df[cols].copy() if cols else df.copy()
    rename_map = {}
    if name_col: rename_map[name_col] = "Name"
    if email_col: rename_map[email_col] = "Email"
    if designation_col: rename_map[designation_col] = "Designation / Office"
    if useful_col: rename_map[useful_col] = "Training Useful"
    if daily_use_col: rename_map[daily_use_col] = "Daily Task Usefulness"
    if future_col: rename_map[future_col] = "Future Workshops"
    return table.rename(columns=rename_map)


# -----------------------------
# Sidebar
# -----------------------------
st.sidebar.markdown("## Live source settings")
source_mode = st.sidebar.radio("Data source", ["Google Sheet CSV", "Apps Script JSON"], horizontal=False)

sheet_id = st.sidebar.text_input("Google Sheet ID", DEFAULT_SHEET_ID)
gid = st.sidebar.text_input("Sheet GID", DEFAULT_GID)
apps_script_url = st.sidebar.text_input("Apps Script URL", "")
refresh_sec = st.sidebar.slider("Refresh every (seconds)", 5, 60, 5, 5)
show_raw = st.sidebar.checkbox("Show raw response table", True)

st.sidebar.markdown("---")
st.sidebar.markdown("### Notes")
st.sidebar.caption(
    "For direct Google Sheet updates, publish the sheet tab or allow CSV export access. "
    "If the sheet is private, use an Apps Script JSON endpoint instead."
)

st_autorefresh(interval=refresh_sec * 1000, key="dashboard_refresh")

# -----------------------------
# Load data
# -----------------------------
error_message = None
try:
    raw_df, source_url = load_data(source_mode, sheet_id, gid, apps_script_url)
    df = clean_dataframe(raw_df)
except Exception as e:
    df = pd.DataFrame()
    source_url = ""
    error_message = str(e)

# -----------------------------
# Derived metrics
# -----------------------------
ts_col = find_col(df, ["timestamp", "date", "time"])
learning_col = find_col(df, ["learning did you gain", "learning"])
daily_use_col = find_col(df, ["daily field", "daily task"])
outcome_col = find_col(df, ["planning to use the outcomes", "outcomes of the dgps survey"])
integration_col = find_col(df, ["integrated with dashboard", "domain experts", "tool results useful"])
update_plan_col = find_col(df, ["update the dashboards", "data update"])
training_useful_col = find_col(df, ["training & workshop useful", "training useful"])
future_training_col = find_col(df, ["future trainings", "future workshop"])
name_col = find_col(df, ["participants name", "participant", "name"])
designation_col = find_col(df, ["designation", "office"])

positive_pct = to_yes_pct(get_series(df, training_useful_col)) if training_useful_col else 0.0
future_pct = to_yes_pct(get_series(df, future_training_col)) if future_training_col else 0.0
integration_pct = to_yes_pct(get_series(df, integration_col)) if integration_col else 0.0
readiness_pct = to_good_pct(get_series(df, daily_use_col)) if daily_use_col else 0.0

snapshot_date = pd.Timestamp.now().strftime("%d %b %Y, %I:%M:%S %p")

# -----------------------------
# Header / hero
# -----------------------------
left, right = st.columns([1.5, 1], gap="large")
with left:
    st.markdown('<div class="hero-card">', unsafe_allow_html=True)
    st.markdown(f'<div class="hero-title">{DEFAULT_TITLE}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="hero-subtitle">{DEFAULT_SUBTITLE} This live dashboard is refreshed automatically from the connected Google Sheet and summarizes participation, usefulness, future training demand, dashboard integration readiness, and the most recent qualitative responses.</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="pill-row">'
        '<span class="pill">Program: DGPS Training Workshop</span>'
        '<span class="pill">Response Set: Live Google Sheet</span>'
        '</div>',
        unsafe_allow_html=True,
    )
    st.markdown(f'<div class="snapshot">Auto-refresh every {refresh_sec} sec • Snapshot: {snapshot_date}</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)
with right:
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.plotly_chart(build_gauge(positive_pct), width="stretch", config={"displayModeBar": False})
    st.markdown(
        f"<div class='small-caption' style='text-align:center;'>"
        f"{positive_pct:.0f}% of captured responses marked the training as useful. "
        f"This panel refreshes automatically from the linked Google Sheet.</div>",
        unsafe_allow_html=True,
    )
    st.markdown('</div>', unsafe_allow_html=True)

# -----------------------------
# Errors / source status
# -----------------------------
if error_message:
    st.error(f"Could not load data from the selected source. {error_message}")
    st.stop()

status_cols = st.columns(4, gap="medium")
status_cards = [
    ("Total Responses", f"{len(df)}", "Live feedback entries analysed"),
    ("Training Useful", f"{positive_pct:.0f}%", "Workshop usefulness marked Yes"),
    ("Future Training Demand", f"{future_pct:.0f}%", "Participants requesting more sessions"),
    ("Tool Integration Support", f"{integration_pct:.0f}%", "DGPS integration into dashboard supported"),
]
for col, (label, value, note) in zip(status_cols, status_cards):
    with col:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-label">{label}</div>
                <div class="kpi-value">{value}</div>
                <div class="kpi-note">{note}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

# -----------------------------
# Middle section
# -----------------------------
col1, col2 = st.columns([1.2, 1], gap="large")
with col1:
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown('<div class="section-title">Graphical Summary</div>', unsafe_allow_html=True)
    st.markdown('<div class="small-caption">Distribution across the currently available response set.</div>', unsafe_allow_html=True)
    st.markdown('<hr class="soft">', unsafe_allow_html=True)
    render_summary_bar("Training & workshop useful", positive_pct)
    render_summary_bar("Future trainings requested", future_pct)
    render_summary_bar("Useful for future tool integration", integration_pct)
    render_summary_bar("Daily planning usefulness rated Good", readiness_pct)

    ts_series = get_series(df, ts_col)
    if ts_col and not ts_series.dropna().empty:
        trend = df.assign(ResponseDate=ts_series.dt.date).groupby("ResponseDate").size().reset_index(name="Responses")
        fig = px.area(trend, x="ResponseDate", y="Responses")
        fig.update_traces(line_color="#7AA2FF", fillcolor="rgba(83,224,213,0.24)")
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=10, r=10, t=28, b=10), height=280,
            font=dict(color="#EAF2FF"),
            xaxis_title="", yaxis_title="Responses",
        )
        fig.update_xaxes(showgrid=False)
        fig.update_yaxes(gridcolor="rgba(255,255,255,0.08)")
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
    st.markdown('</div>', unsafe_allow_html=True)

with col2:
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown('<div class="section-title">Key Qualitative Feedback</div>', unsafe_allow_html=True)
    items = [
        ("Learning gained", latest_non_empty(df, learning_col)),
        ("Use of DGPS survey outcome", latest_non_empty(df, outcome_col)),
        ("Dashboard data update approach", latest_non_empty(df, update_plan_col)),
    ]
    for label, text in items:
        st.markdown(
            f"""
            <div class="feedback-box">
              <div class="feedback-label">{label}</div>
              <div class="feedback-text">“{text}”</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    st.markdown('</div>', unsafe_allow_html=True)

# -----------------------------
# Participant table / charts
# -----------------------------
st.markdown('<div class="table-shell">', unsafe_allow_html=True)
st.markdown('<div class="section-title">Participant Details</div>', unsafe_allow_html=True)
st.markdown(f'<div class="small-caption">Source: {source_mode} {source_url}</div>', unsafe_allow_html=True)

if show_raw and not df.empty:
    table_df = make_table_df(df)
    st.dataframe(table_df, width="stretch", hide_index=True)
    csv = table_df.to_csv(index=False).encode("utf-8")
    st.download_button("Download current view as CSV", csv, file_name="training_feedback_live.csv", mime="text/csv")
else:
    st.info("No records to display.")

st.markdown('</div>', unsafe_allow_html=True)
