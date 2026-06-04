import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# =========================
# Page Configuration
# =========================
st.set_page_config(
    page_title="Kayfa HR Attrition Dashboard",
    page_icon="📊",
    layout="wide"
)

# =========================
# Constants
# =========================
BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "cleaned_employee_attrition.csv"

LOGO_CANDIDATES = [
    BASE_DIR / "kayfa_logo.png",
    BASE_DIR / "kayfa_logo.jpg",
    BASE_DIR / "kayfa_logo.jpeg",
    BASE_DIR / "logo.png",
    BASE_DIR / "logo.jpg",
    BASE_DIR / "logo.jpeg",
    BASE_DIR / "Kayfa_logo.png",
    BASE_DIR / "Kayfa_Logo.png",
    BASE_DIR / "KAYFA_LOGO.png",
    BASE_DIR / "assets" / "kayfa_logo.png",
    BASE_DIR / "assets" / "logo.png",
]

LOGO_PATH = next((p for p in LOGO_CANDIDATES if p.exists()), None)

BLUE = "#1976D2"
DARK_BLUE = "#0D47A1"
LIGHT_BLUE = "#D8ECFF"
VERY_LIGHT_BLUE = "#EEF7FF"
DANGER = "#EF5350"

ORDINAL_ORDERS = {
    "work_life_balance": ["Poor", "Fair", "Good", "Excellent"],
    "job_satisfaction": ["Low", "Medium", "High", "Very High"],
    "performance_rating": ["Low", "Below Average", "Average", "High"],
    "education_level": ["High School", "Associate Degree", "Bachelor’s Degree", "Master’s Degree", "PhD"],
    "job_level": ["Entry", "Mid", "Senior"],
    "company_size": ["Small", "Medium", "Large"],
    "company_reputation": ["Poor", "Fair", "Good", "Excellent"],
    "employee_recognition": ["Low", "Medium", "High", "Very High"],
}

# =========================
# Strong Blue CSS
# =========================
st.markdown("""
<style>
/* Force full app background */
html, body, [data-testid="stAppViewContainer"], .stApp {
    background: linear-gradient(135deg, #D8ECFF 0%, #EEF7FF 45%, #FFFFFF 100%) !important;
}

/* Main content area */
[data-testid="stMain"], .main, .block-container {
    background: transparent !important;
}

/* Main content padding */
.block-container {
    padding-top: 2rem;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #BBDFFF 0%, #E3F2FD 100%) !important;
    border-right: 1px solid #90CAF9;
}

/* Header card */
.header-card {
    background: linear-gradient(90deg, #FFFFFF 0%, #E3F2FD 100%);
    border: 1px solid #90CAF9;
    border-radius: 20px;
    padding: 18px 22px;
    margin-bottom: 16px;
    box-shadow: 0 6px 18px rgba(25, 118, 210, 0.15);
}

/* Titles */
h1 {
    color: #0D47A1 !important;
    font-weight: 900 !important;
}
h2, h3 {
    color: #1565C0 !important;
    font-weight: 800 !important;
}

/* Metrics */
[data-testid="stMetric"] {
    background: linear-gradient(180deg, #FFFFFF 0%, #EAF5FF 100%);
    border: 1px solid #90CAF9;
    padding: 18px;
    border-radius: 16px;
    box-shadow: 0px 4px 14px rgba(25, 118, 210, 0.15);
}
[data-testid="stMetricLabel"] {
    color: #1565C0 !important;
    font-weight: 700;
}
[data-testid="stMetricValue"] {
    color: #0D47A1 !important;
    font-weight: 900;
}

/* Plotly chart container */
[data-testid="stPlotlyChart"] {
    background: #FFFFFF;
    border: 1px solid #BBDEFB;
    border-radius: 18px;
    padding: 10px;
    box-shadow: 0px 3px 12px rgba(25, 118, 210, 0.10);
}

/* Dataframe */
[data-testid="stDataFrame"] {
    background: #FFFFFF;
    border: 1px solid #BBDEFB;
    border-radius: 14px;
}

/* Divider */
hr {
    border: none;
    border-top: 2px solid #BBDEFB;
}

/* Markdown cards */
.blue-note {
    background: #E3F2FD;
    border-left: 5px solid #1976D2;
    border-radius: 12px;
    padding: 14px 16px;
    margin: 12px 0 18px 0;
    color: #0D1B2A;
}

/* Logo fallback */
.logo-fallback {
    background: #FFFFFF;
    border: 2px solid #1976D2;
    color: #0D47A1;
    padding: 18px;
    border-radius: 16px;
    text-align: center;
    font-weight: 900;
    box-shadow: 0px 4px 14px rgba(25, 118, 210, 0.15);
}
</style>
""", unsafe_allow_html=True)

# =========================
# Helper Functions
# =========================
@st.cache_data
def load_data(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)

    df.columns = (
        df.columns
        .str.strip()
        .str.lower()
        .str.replace(" ", "_")
        .str.replace("-", "_")
    )

    if "attrition" in df.columns:
        df["attrition"] = (
            df["attrition"]
            .replace({"Stayed": 0, "Left": 1, "No": 0, "Yes": 1})
            .astype(int)
        )

    df["attrition_label"] = df["attrition"].map({0: "Stayed", 1: "Left"})
    return df


def make_filter(label: str, column: str, data: pd.DataFrame):
    options = sorted(data[column].dropna().unique().tolist())
    return st.sidebar.multiselect(
        label,
        options=options,
        default=options,
        key=f"filter_{column}"
    )


def apply_plotly_blue_layout(fig):
    fig.update_layout(
        paper_bgcolor="white",
        plot_bgcolor="#F8FBFF",
        font=dict(color="#0D1B2A"),
        title_font=dict(color=DARK_BLUE, size=18),
        xaxis=dict(gridcolor="#D8ECFF"),
        yaxis=dict(gridcolor="#D8ECFF"),
        margin=dict(l=40, r=40, t=70, b=40)
    )
    return fig


def attrition_rate_by_category(data: pd.DataFrame, column: str, title: str | None = None):
    if data.empty:
        return px.bar(title="No data available after applying filters"), pd.DataFrame()

    summary = (
        data.groupby(column, observed=False)
        .agg(
            employee_count=("employee_id", "count"),
            attrition_rate=("attrition", "mean")
        )
        .reset_index()
        .dropna()
    )

    summary["attrition_rate"] = (summary["attrition_rate"] * 100).round(2)
    summary = summary.sort_values("attrition_rate", ascending=False)

    fig = px.bar(
        summary,
        x=column,
        y="attrition_rate",
        text="attrition_rate",
        hover_data=["employee_count"],
        title=title or f"Attrition Rate by {column.replace('_', ' ').title()}",
        labels={
            column: column.replace("_", " ").title(),
            "attrition_rate": "Attrition Rate (%)",
            "employee_count": "Employee Count"
        },
        category_orders=ORDINAL_ORDERS,
        color_discrete_sequence=[BLUE]
    )

    fig.update_traces(
        texttemplate="%{text}%",
        textposition="outside",
        marker_line_color=DARK_BLUE,
        marker_line_width=0.7
    )

    max_rate = summary["attrition_rate"].max() if not summary.empty else 100
    fig.update_layout(yaxis_range=[0, max(100, max_rate + 10)])

    baseline = data["attrition"].mean() * 100
    fig.add_hline(
        y=baseline,
        line_dash="dash",
        line_color=DANGER,
        annotation_text=f"Filtered Overall: {baseline:.2f}%",
        annotation_position="top right"
    )

    return apply_plotly_blue_layout(fig), summary


def build_heatmap(data: pd.DataFrame, index_col: str, column_col: str, title: str):
    if data.empty:
        return px.imshow([[0]], text_auto=True, title="No data available after applying filters")

    pivot = (
        data.pivot_table(
            values="attrition",
            index=index_col,
            columns=column_col,
            aggfunc="mean",
            observed=False
        ) * 100
    ).round(2)

    if index_col in ORDINAL_ORDERS:
        existing_index = [x for x in ORDINAL_ORDERS[index_col] if x in pivot.index]
        pivot = pivot.reindex(existing_index)

    if column_col in ORDINAL_ORDERS:
        existing_cols = [x for x in ORDINAL_ORDERS[column_col] if x in pivot.columns]
        pivot = pivot[existing_cols]

    fig = px.imshow(
        pivot,
        text_auto=True,
        aspect="auto",
        title=title,
        labels=dict(color="Attrition Rate (%)"),
        color_continuous_scale="Blues"
    )

    return apply_plotly_blue_layout(fig)


def create_grouped_features(data: pd.DataFrame) -> pd.DataFrame:
    df = data.copy()

    if "age_group" not in df.columns:
        df["age_group"] = pd.cut(
            df["age"],
            bins=[17, 25, 35, 45, 60],
            labels=["18-25", "26-35", "36-45", "46-60"]
        )

    if "income_group" not in df.columns:
        df["income_group"] = pd.qcut(
            df["monthly_income"],
            q=4,
            labels=["Low Income", "Medium Income", "High Income", "Very High Income"],
            duplicates="drop"
        )

    if "distance_group" not in df.columns:
        df["distance_group"] = pd.cut(
            df["distance_from_home"],
            bins=[-1, 5, 15, 30, df["distance_from_home"].max()],
            labels=["Very Near", "Near", "Far", "Very Far"]
        )

    if "years_company_group" not in df.columns:
        df["years_company_group"] = pd.cut(
            df["years_at_company"],
            bins=[-1, 1, 3, 7, 15, df["years_at_company"].max()],
            labels=["0-1 Years", "2-3 Years", "4-7 Years", "8-15 Years", "15+ Years"]
        )

    return df

# =========================
# Data Loading
# =========================
if not DATA_PATH.exists():
    st.error("The file `cleaned_employee_attrition.csv` was not found.")
    st.info(
        "Put `cleaned_employee_attrition.csv` in the same folder as `app.py`, "
        "then run the app again."
    )
    st.stop()

df = load_data(DATA_PATH)
df = create_grouped_features(df)

# =========================
# Header
# =========================
st.markdown('<div class="header-card">', unsafe_allow_html=True)
header_col1, header_col2 = st.columns([1, 5])

with header_col1:
    if LOGO_PATH is not None:
        st.image(str(LOGO_PATH), width=150)
    else:
        st.markdown('<div class="logo-fallback">Kayfa<br>كيف</div>', unsafe_allow_html=True)

with header_col2:
    st.title("Employee Attrition Analytics Dashboard")
    st.markdown("### Kayfa — Data Analytics Track")
    st.markdown(
        "This dashboard explores employee attrition patterns and highlights key factors "
        "associated with employees leaving the company."
    )

st.markdown('</div>', unsafe_allow_html=True)

# =========================
# Sidebar Filters
# =========================
if LOGO_PATH is not None:
    st.sidebar.image(str(LOGO_PATH), width=180)
else:
    st.sidebar.markdown("### Kayfa — كيف")
    st.sidebar.caption("Logo file not found. Use `kayfa_logo.png` or `logo.png`.")

st.sidebar.header("Filters")

gender_filter = make_filter("Gender", "gender", df)
job_level_filter = make_filter("Job Level", "job_level", df)
remote_filter = make_filter("Remote Work", "remote_work", df)
wlb_filter = make_filter("Work-Life Balance", "work_life_balance", df)
overtime_filter = make_filter("Overtime", "overtime", df)
job_role_filter = make_filter("Job Role", "job_role", df)
job_satisfaction_filter = make_filter("Job Satisfaction", "job_satisfaction", df)
marital_status_filter = make_filter("Marital Status", "marital_status", df)
education_filter = make_filter("Education Level", "education_level", df)

filtered_df = df[
    (df["gender"].isin(gender_filter)) &
    (df["job_level"].isin(job_level_filter)) &
    (df["remote_work"].isin(remote_filter)) &
    (df["work_life_balance"].isin(wlb_filter)) &
    (df["overtime"].isin(overtime_filter)) &
    (df["job_role"].isin(job_role_filter))
    & (df["job_satisfaction"].isin(job_satisfaction_filter)) &
    (df["marital_status"].isin(marital_status_filter)) &
    (df["education_level"].isin(education_filter))
].copy()

if filtered_df.empty:
    st.warning("No data matches the selected filters. Please change the filters from the sidebar.")
    st.stop()

# =========================
# KPIs
# =========================
total_employees = len(filtered_df)
left_employees = int(filtered_df["attrition"].sum())
stayed_employees = int(total_employees - left_employees)
attrition_rate = filtered_df["attrition"].mean() * 100
avg_income = filtered_df["monthly_income"].mean()

col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("Total Employees", f"{total_employees:,}")
col2.metric("Attrition Rate", f"{attrition_rate:.2f}%")
col3.metric("Stayed", f"{stayed_employees:,}")
col4.metric("Left", f"{left_employees:,}")
col5.metric("Avg Income", f"${avg_income:,.0f}")

st.divider()

# =========================
# Attrition Overview
# =========================
st.header("Attrition Overview")

attrition_counts = (
    filtered_df["attrition_label"]
    .value_counts()
    .reset_index()
)
attrition_counts.columns = ["attrition_status", "employee_count"]

fig_attrition = px.pie(
    attrition_counts,
    names="attrition_status",
    values="employee_count",
    title="Stayed vs Left Employees",
    hole=0.4,
    color="attrition_status",
    color_discrete_map={
        "Stayed": BLUE,
        "Left": DANGER
    }
)
fig_attrition.update_traces(textposition="inside", textinfo="percent+label")
fig_attrition = apply_plotly_blue_layout(fig_attrition)

st.plotly_chart(fig_attrition, use_container_width=True, key="attrition_overview_pie")

# =========================
# Key Attrition Patterns
# =========================
st.header("Key Attrition Patterns")

col1, col2 = st.columns(2)

with col1:
    fig_wlb, summary_wlb = attrition_rate_by_category(filtered_df, "work_life_balance")
    st.plotly_chart(fig_wlb, use_container_width=True, key="chart_work_life_balance")

with col2:
    fig_remote, summary_remote = attrition_rate_by_category(filtered_df, "remote_work")
    st.plotly_chart(fig_remote, use_container_width=True, key="chart_remote_work")

col3, col4 = st.columns(2)

with col3:
    fig_job_level, summary_job_level = attrition_rate_by_category(filtered_df, "job_level")
    st.plotly_chart(fig_job_level, use_container_width=True, key="chart_job_level")

with col4:
    fig_overtime, summary_overtime = attrition_rate_by_category(filtered_df, "overtime")
    st.plotly_chart(fig_overtime, use_container_width=True, key="chart_overtime")

# =========================
# Additional Patterns
# =========================
st.header("Additional Patterns")

col5, col6 = st.columns(2)

with col5:
    fig_age, summary_age = attrition_rate_by_category(filtered_df, "age_group", "Attrition Rate by Age Group")
    st.plotly_chart(fig_age, use_container_width=True, key="chart_age_group")

with col6:
    fig_income, summary_income = attrition_rate_by_category(filtered_df, "income_group", "Attrition Rate by Income Group")
    st.plotly_chart(fig_income, use_container_width=True, key="chart_income_group")

# =========================
# Advanced Pattern Discovery
# =========================
st.header("Advanced Pattern Discovery")

st.markdown(
    """
    <div class="blue-note">
    The heatmaps below show combined patterns between two variables.
    Each cell represents the attrition rate for that specific employee segment.
    </div>
    """,
    unsafe_allow_html=True
)

fig_wlb_remote = build_heatmap(
    filtered_df,
    index_col="work_life_balance",
    column_col="remote_work",
    title="Attrition Rate by Work-Life Balance and Remote Work"
)
st.plotly_chart(fig_wlb_remote, use_container_width=True, key="heatmap_wlb_remote")

fig_job_remote = build_heatmap(
    filtered_df,
    index_col="job_level",
    column_col="remote_work",
    title="Attrition Rate by Job Level and Remote Work"
)
st.plotly_chart(fig_job_remote, use_container_width=True, key="heatmap_job_remote")

fig_job_wlb = build_heatmap(
    filtered_df,
    index_col="job_level",
    column_col="work_life_balance",
    title="Attrition Rate by Job Level and Work-Life Balance"
)
st.plotly_chart(fig_job_wlb, use_container_width=True, key="heatmap_job_wlb")

# =========================
# EDA Summary Table
# =========================
st.header("EDA Summary Table")

features_to_check = [
    "gender",
    "job_role",
    "work_life_balance",
    "job_satisfaction",
    "performance_rating",
    "overtime",
    "education_level",
    "marital_status",
    "job_level",
    "company_size",
    "remote_work",
    "leadership_opportunities",
    "innovation_opportunities",
    "company_reputation",
    "employee_recognition",
    "age_group",
    "income_group",
    "distance_group",
    "years_company_group",
]

summary_rows = []

for col in features_to_check:
    if col not in filtered_df.columns:
        continue

    temp = (
        filtered_df.groupby(col, observed=False)
        .agg(
            employee_count=("employee_id", "count"),
            attrition_rate=("attrition", "mean")
        )
        .reset_index()
        .dropna()
    )

    if temp.empty:
        continue

    temp["attrition_rate"] = (temp["attrition_rate"] * 100).round(2)

    highest = temp.sort_values("attrition_rate", ascending=False).iloc[0]
    lowest = temp.sort_values("attrition_rate", ascending=True).iloc[0]

    summary_rows.append({
        "feature": col,
        "highest_attrition_group": highest[col],
        "highest_attrition_rate": highest["attrition_rate"],
        "lowest_attrition_group": lowest[col],
        "lowest_attrition_rate": lowest["attrition_rate"],
        "attrition_gap": round(highest["attrition_rate"] - lowest["attrition_rate"], 2)
    })

eda_summary = pd.DataFrame(summary_rows).sort_values("attrition_gap", ascending=False)

st.dataframe(eda_summary, use_container_width=True, hide_index=True)

# =========================
# Key Findings and Recommendations
# =========================
st.header("Key Findings")

st.markdown("""
- The dashboard shows a high overall attrition rate, which makes employee retention an important HR priority.
- Poor work-life balance is associated with higher attrition.
- Remote employees show lower attrition compared with non-remote employees.
- Entry-level employees show higher attrition compared with senior employees.
- Overtime is associated with higher attrition, but its effect appears weaker than job level, remote work, and work-life balance.
""")

st.header("HR Recommendations")

st.markdown("""
- Improve work-life balance policies through flexible schedules and better workload management.
- Expand remote or hybrid work options where possible.
- Focus on entry-level employee retention through onboarding, mentoring, and career development.
- Monitor overtime levels, especially for employees with poor or fair work-life balance.
- Treat company tenure carefully because data validation showed logical inconsistencies in this synthetic dataset.
""")

st.caption("Kayfa — Data Analytics Track | Employee Attrition Analytics")
