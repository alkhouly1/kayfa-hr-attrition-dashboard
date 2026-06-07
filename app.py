
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path
import base64

st.set_page_config(
    page_title="HR Attrition Command Center",
    page_icon="📊",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "cleaned_employee_attrition.csv"

LOGO_CANDIDATES = [
    BASE_DIR / "kayfa_logo.png", BASE_DIR / "kayfa_logo.jpg", BASE_DIR / "kayfa_logo.jpeg",
    BASE_DIR / "logo.png", BASE_DIR / "logo.jpg", BASE_DIR / "logo.jpeg",
    BASE_DIR / "assets" / "kayfa_logo.png", BASE_DIR / "assets" / "logo.png",
]
LOGO_PATH = next((p for p in LOGO_CANDIDATES if p.exists()), None)

BLUE = "#1976D2"
DARK_BLUE = "#0D47A1"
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
    "age_group": ["18-25", "26-35", "36-45", "46-60"],
    "income_group": ["Low Income", "Medium Income", "High Income", "Very High Income"],
    "pay_band_within_level": ["Low pay", "Lower-mid pay", "Upper-mid pay", "High pay"],
    "dependents_group": ["0 dependents", "1-2 dependents", "3+ dependents"],
    "years_company_group": ["0-1 Years", "2-3 Years", "4-7 Years", "8-15 Years", "15+ Years"],
    "promotion_group": ["0 promotions", "1 promotion", "2 promotions", "3+ promotions"],
    "growth_profile": ["Stuck: no promotions/opportunities", "Partial growth signal", "Growth-supported"],
}

st.markdown("""
<style>
html, body, [data-testid="stAppViewContainer"], .stApp {
    background: linear-gradient(135deg, #D8ECFF 0%, #EEF7FF 45%, #FFFFFF 100%) !important;
}
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #BBDFFF 0%, #E3F2FD 100%) !important;
    border-right: 1px solid #90CAF9;
}
.block-container { padding-top: 2rem; }
.header-card {
    background: linear-gradient(90deg, #FFFFFF 0%, #E3F2FD 100%);
    border: 1px solid #90CAF9;
    border-radius: 20px;
    padding: 18px 22px;
    margin-bottom: 16px;
    box-shadow: 0 6px 18px rgba(25, 118, 210, 0.15);
}
h1 { color: #0D47A1 !important; font-weight: 900 !important; }
h2, h3 { color: #1565C0 !important; font-weight: 800 !important; }
[data-testid="stMetric"] {
    background: linear-gradient(180deg, #FFFFFF 0%, #EAF5FF 100%);
    border: 1px solid #90CAF9;
    padding: 18px;
    border-radius: 16px;
    box-shadow: 0px 4px 14px rgba(25, 118, 210, 0.15);
}
[data-testid="stMetricLabel"] { color: #1565C0 !important; font-weight: 700; }
[data-testid="stMetricValue"] { color: #0D47A1 !important; font-weight: 900; }
[data-testid="stPlotlyChart"] {
    background: #FFFFFF;
    border: 1px solid #BBDEFB;
    border-radius: 18px;
    padding: 10px;
    box-shadow: 0px 3px 12px rgba(25, 118, 210, 0.10);
}
hr { border: none; border-top: 2px solid #BBDEFB; }
.insight-card {
    background: #FFFFFF;
    border: 1px solid #90CAF9;
    border-left: 6px solid #1976D2;
    border-radius: 14px;
    padding: 14px 18px;
    margin: 12px 0 18px 0;
}
.action-card {
    background: #E8F5E9;
    border: 1px solid #A5D6A7;
    border-left: 6px solid #2E7D32;
    border-radius: 14px;
    padding: 14px 18px;
    margin: 12px 0 22px 0;
}
.warning-card {
    background: #FFF8E1;
    border: 1px solid #FFE082;
    border-left: 6px solid #F57C00;
    border-radius: 14px;
    padding: 14px 18px;
    margin: 12px 0 22px 0;
}
.logo-fallback {
    background: #FFFFFF;
    border: 2px solid #1976D2;
    color: #0D47A1;
    padding: 18px;
    border-radius: 16px;
    text-align: center;
    font-weight: 900;
}

.logo-dark-card {
    background: linear-gradient(135deg, #0D47A1 0%, #1565C0 55%, #1976D2 100%);
    border: 1px solid #64B5F6;
    border-radius: 18px;
    padding: 14px;
    margin-bottom: 10px;
    box-shadow: 0px 6px 18px rgba(13, 71, 161, 0.25);
    display: flex;
    align-items: center;
    justify-content: center;
}
.logo-dark-card img {
    display: block;
    max-width: 100%;
    height: auto;
    object-fit: contain;
}

</style>
""", unsafe_allow_html=True)


def create_grouped_features(df: pd.DataFrame) -> pd.DataFrame:
    data = df.copy()

    data["age_group"] = pd.cut(
        data["age"], bins=[17, 25, 35, 45, 60],
        labels=["18-25", "26-35", "36-45", "46-60"], include_lowest=True
    )

    data["income_group"] = pd.qcut(
        data["monthly_income"], q=4,
        labels=["Low Income", "Medium Income", "High Income", "Very High Income"],
        duplicates="drop"
    )

    data["distance_group"] = pd.cut(
        data["distance_from_home"],
        bins=[-1, 5, 15, 30, data["distance_from_home"].max()],
        labels=["Very Near", "Near", "Far", "Very Far"]
    )

    data["years_company_group"] = pd.cut(
        data["years_at_company"],
        bins=[-1, 1, 3, 7, 15, data["years_at_company"].max()],
        labels=["0-1 Years", "2-3 Years", "4-7 Years", "8-15 Years", "15+ Years"]
    )

    data["dependents_group"] = pd.cut(
        data["number_of_dependents"],
        bins=[-1, 0, 2, data["number_of_dependents"].max()],
        labels=["0 dependents", "1-2 dependents", "3+ dependents"]
    )

    data["promotion_group"] = pd.cut(
        data["number_of_promotions"],
        bins=[-1, 0, 1, 2, data["number_of_promotions"].max()],
        labels=["0 promotions", "1 promotion", "2 promotions", "3+ promotions"]
    )

    pay_rank = data.groupby("job_level")["monthly_income"].rank(pct=True)
    data["pay_band_within_level"] = pd.cut(
        pay_rank, bins=[0, 0.25, 0.50, 0.75, 1.0],
        labels=["Low pay", "Lower-mid pay", "Upper-mid pay", "High pay"],
        include_lowest=True
    )

    stuck = (
        (data["number_of_promotions"] == 0) &
        (data["leadership_opportunities"] == "No") &
        (data["innovation_opportunities"] == "No")
    )
    growth_supported = (
        (data["number_of_promotions"] > 0) &
        ((data["leadership_opportunities"] == "Yes") | (data["innovation_opportunities"] == "Yes"))
    )
    data["growth_profile"] = "Partial growth signal"
    data.loc[stuck, "growth_profile"] = "Stuck: no promotions/opportunities"
    data.loc[growth_supported, "growth_profile"] = "Growth-supported"

    data["life_stage_profile"] = (
        data["age_group"].astype(str) + " | " +
        data["marital_status"].astype(str) + " | " +
        data["dependents_group"].astype(str)
    )
    data["risk_profile"] = (
        data["job_level"].astype(str) +
        " | Remote: " + data["remote_work"].astype(str) +
        " | WLB: " + data["work_life_balance"].astype(str) +
        " | OT: " + data["overtime"].astype(str)
    )
    return data



def render_logo(width: int = 155):
    """Render the Kayfa logo on a dark-blue card so white logos remain visible."""
    if LOGO_PATH is not None:
        suffix = LOGO_PATH.suffix.lower()
        mime_type = "image/png"
        if suffix in [".jpg", ".jpeg"]:
            mime_type = "image/jpeg"

        encoded_logo = base64.b64encode(LOGO_PATH.read_bytes()).decode("utf-8")
        st.markdown(
            f"""
            <div class="logo-dark-card">
                <img src="data:{mime_type};base64,{encoded_logo}" style="width:{width}px;" />
            </div>
            """,
            unsafe_allow_html=True
        )
    else:
        st.markdown('<div class="logo-fallback">Kayfa<br>كيف</div>', unsafe_allow_html=True)


@st.cache_data
def load_data(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    df.columns = (
        df.columns.str.strip().str.lower().str.replace(" ", "_").str.replace("-", "_")
    )
    df["attrition"] = (
        df["attrition"].replace({"Stayed": 0, "Left": 1, "No": 0, "Yes": 1}).astype(int)
    )
    df["attrition_label"] = df["attrition"].map({0: "Stayed", 1: "Left"})
    return create_grouped_features(df)


def humanize(text: str) -> str:
    return text.replace("_", " ").title()


def insight_box(insight: str, action: str | None = None, warning: str | None = None):
    st.markdown(f'<div class="insight-card"><b>Insight:</b> {insight}</div>', unsafe_allow_html=True)
    if warning:
        st.markdown(f'<div class="warning-card"><b>Important note:</b> {warning}</div>', unsafe_allow_html=True)
    if action:
        st.markdown(f'<div class="action-card"><b>Recommended action:</b> {action}</div>', unsafe_allow_html=True)


def apply_chart_layout(fig):
    fig.update_layout(
        paper_bgcolor="white",
        plot_bgcolor="#F8FBFF",
        font=dict(color="#0D1B2A"),
        title_font=dict(color=DARK_BLUE, size=18),
        xaxis=dict(gridcolor="#D8ECFF"),
        yaxis=dict(gridcolor="#D8ECFF"),
        margin=dict(l=40, r=40, t=70, b=45),
        legend_title_text=""
    )
    return fig


def add_company_average_line(fig, x_values, baseline: float):
    fig.add_scatter(
        x=list(x_values),
        y=[baseline] * len(list(x_values)),
        mode="lines",
        name="Company average",
        line=dict(color=DANGER, dash="dash", width=2),
        hovertemplate="Company average: %{y:.2f}%<extra></extra>"
    )
    return fig


def rate_summary(data: pd.DataFrame, column: str) -> pd.DataFrame:
    summary = (
        data.groupby(column, observed=False)
        .agg(
            employee_count=("employee_id", "count"),
            left_employees=("attrition", "sum"),
            attrition_rate=("attrition", "mean")
        )
        .reset_index()
        .dropna()
    )
    summary["attrition_rate"] = (summary["attrition_rate"] * 100).round(2)
    summary["left_employees"] = summary["left_employees"].astype(int)
    return summary


def attrition_bar(data: pd.DataFrame, column: str, title: str, rate: bool = True, horizontal: bool = False):
    summary = rate_summary(data, column)
    if rate:
        y_col, label = "attrition_rate", "Attrition Rate (%)"
        summary = summary.sort_values(y_col, ascending=False)
        text_template = "%{text:.2f}%"
    else:
        y_col, label = "left_employees", "Employees Who Left"
        summary = summary.sort_values(y_col, ascending=False)
        text_template = "%{text:,.0f}"

    if horizontal:
        plot_data = summary.sort_values(y_col, ascending=True)
        fig = px.bar(
            plot_data, x=y_col, y=column, orientation="h", text=y_col,
            title=title, labels={column: humanize(column), y_col: label},
            category_orders=ORDINAL_ORDERS, color_discrete_sequence=[BLUE],
            hover_data=["employee_count"]
        )
        fig.update_layout(height=max(420, len(plot_data) * 45))
    else:
        plot_data = summary
        fig = px.bar(
            plot_data, x=column, y=y_col, text=y_col, title=title,
            labels={column: humanize(column), y_col: label},
            category_orders=ORDINAL_ORDERS, color_discrete_sequence=[BLUE],
            hover_data=["employee_count"]
        )

    fig.update_traces(
        texttemplate=text_template,
        textposition="outside",
        marker_line_color=DARK_BLUE,
        marker_line_width=0.7
    )
    if rate:
        baseline = data["attrition"].mean() * 100
        fig = add_company_average_line(fig, plot_data[column], baseline)
        fig.update_layout(yaxis_range=[0, max(100, summary[y_col].max() + 10)])
    return apply_chart_layout(fig), summary


def heatmap_rate(data: pd.DataFrame, index_col: str, column_col: str, title: str):
    pivot = (
        data.pivot_table(values="attrition", index=index_col, columns=column_col, aggfunc="mean", observed=False) * 100
    ).round(2)
    if index_col in ORDINAL_ORDERS:
        pivot = pivot.reindex([x for x in ORDINAL_ORDERS[index_col] if x in pivot.index])
    if column_col in ORDINAL_ORDERS:
        pivot = pivot[[x for x in ORDINAL_ORDERS[column_col] if x in pivot.columns]]
    fig = px.imshow(pivot, text_auto=True, aspect="auto", title=title,
                    labels=dict(color="Attrition Rate (%)"), color_continuous_scale="Blues")
    return apply_chart_layout(fig), pivot


def metric_row(data: pd.DataFrame):
    total = len(data)
    left = int(data["attrition"].sum())
    stayed = total - left
    rate = data["attrition"].mean() * 100
    avg_income = data["monthly_income"].mean()
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Total Employees", f"{total:,}")
    c2.metric("Attrition Rate", f"{rate:.2f}%")
    c3.metric("Stayed", f"{stayed:,}")
    c4.metric("Left", f"{left:,}")
    c5.metric("Avg Income", f"${avg_income:,.0f}")


def min_segment_count(data: pd.DataFrame) -> int:
    return max(50, int(len(data) * 0.005))


if not DATA_PATH.exists():
    st.error("The file `cleaned_employee_attrition.csv` was not found.")
    st.info("Put `cleaned_employee_attrition.csv` in the same folder as `app.py`, then run again.")
    st.stop()

df = load_data(DATA_PATH)

with st.sidebar:
    render_logo(width=170)

with st.sidebar.expander("Global filters", expanded=True):
    gender_filter = st.multiselect("Gender", sorted(df["gender"].dropna().unique()), default=sorted(df["gender"].dropna().unique()))
    job_level_filter = st.multiselect("Job Level", sorted(df["job_level"].dropna().unique()), default=sorted(df["job_level"].dropna().unique()))
    remote_filter = st.multiselect("Remote Work", sorted(df["remote_work"].dropna().unique()), default=sorted(df["remote_work"].dropna().unique()))
    wlb_filter = st.multiselect("Work-Life Balance", sorted(df["work_life_balance"].dropna().unique()), default=sorted(df["work_life_balance"].dropna().unique()))
    overtime_filter = st.multiselect("Overtime", sorted(df["overtime"].dropna().unique()), default=sorted(df["overtime"].dropna().unique()))
    job_role_filter = st.multiselect("Job Role", sorted(df["job_role"].dropna().unique()), default=sorted(df["job_role"].dropna().unique()))
    job_satisfaction_filter = st.multiselect("Job Satisfaction", sorted(df["job_satisfaction"].dropna().unique()), default=sorted(df["job_satisfaction"].dropna().unique()))
    marital_status_filter = st.multiselect("Marital Status", sorted(df["marital_status"].dropna().unique()), default=sorted(df["marital_status"].dropna().unique()))
    education_filter = st.multiselect("Education Level", sorted(df["education_level"].dropna().unique()), default=sorted(df["education_level"].dropna().unique()))

filtered_df = df[
    (df["gender"].isin(gender_filter)) &
    (df["job_level"].isin(job_level_filter)) &
    (df["remote_work"].isin(remote_filter)) &
    (df["work_life_balance"].isin(wlb_filter)) &
    (df["overtime"].isin(overtime_filter)) &
    (df["job_role"].isin(job_role_filter)) &
    (df["job_satisfaction"].isin(job_satisfaction_filter)) &
    (df["marital_status"].isin(marital_status_filter)) &
    (df["education_level"].isin(education_filter))
].copy()

if filtered_df.empty:
    st.warning("No employees match the selected filters. Please change the filters from the sidebar.")
    st.stop()


def home_page():
    st.markdown('<div class="header-card">', unsafe_allow_html=True)
    h1, h2 = st.columns([1, 5])
    with h1:
        render_logo(width=155)
    with h2:
        st.title("HR Attrition Command Center")
        st.markdown("### Employee Attrition Analytics Dashboard")
        st.markdown("An interactive dashboard for HR leaders to identify attrition risks, understand employee segments, and choose practical retention actions.")
    st.markdown("</div>", unsafe_allow_html=True)

    metric_row(filtered_df)
    st.divider()

    attrition_counts = filtered_df["attrition_label"].value_counts().reset_index()
    attrition_counts.columns = ["Attrition Status", "Employee Count"]
    fig = px.pie(
        attrition_counts, names="Attrition Status", values="Employee Count",
        title="Overall Stayed vs Left Employees", hole=0.42,
        color="Attrition Status", color_discrete_map={"Stayed": BLUE, "Left": DANGER}
    )
    fig.update_traces(textposition="inside", textinfo="percent+label")
    st.plotly_chart(apply_chart_layout(fig), use_container_width=True, key="home_attrition_pie")
    baseline = filtered_df["attrition"].mean() * 100
    insight_box(
        insight=f"The selected employee population has an attrition rate of {baseline:.2f}%. This is the baseline used across the dashboard to judge which groups are above or below normal attrition.",
        action="Use the question pages to move from overview to business decisions. Each page ends with an action for HR leadership."
    )


def foundations_page():
    st.title("Business Overview")
    metric_row(filtered_df)
    baseline = filtered_df["attrition"].mean() * 100
    st.divider()

    st.header("Overall Attrition and Biggest Role Leak")
    fig, role_summary = attrition_bar(filtered_df, "job_role", "Employees Who Left by Job Role", rate=False, horizontal=True)
    st.plotly_chart(fig, use_container_width=True, key="q1_left_by_role")
    top_role = role_summary.sort_values("left_employees", ascending=False).iloc[0]
    insight_box(
        insight=f"{baseline:.2f}% of employees left overall. The role losing the most people is {top_role['job_role']} with {int(top_role['left_employees']):,} leavers and a {top_role['attrition_rate']:.2f}% attrition rate.",
        action=f"Start with {top_role['job_role']} because it is the largest absolute leak. Run exit-interview reviews and manager workload checks for that role first."
    )

    st.header("Overtime and Workload Pressure")
    fig, overtime_summary = attrition_bar(filtered_df, "overtime", "Attrition Rate for Employees With and Without Overtime", rate=True)
    st.plotly_chart(fig, use_container_width=True, key="q2_overtime")
    rate_yes = overtime_summary.loc[overtime_summary["overtime"] == "Yes", "attrition_rate"].iloc[0] if "Yes" in overtime_summary["overtime"].values else 0
    rate_no = overtime_summary.loc[overtime_summary["overtime"] == "No", "attrition_rate"].iloc[0] if "No" in overtime_summary["overtime"].values else 0
    gap = rate_yes - rate_no
    insight_box(
        insight=f"Employees working overtime have an attrition rate of {rate_yes:.2f}% versus {rate_no:.2f}% for employees without overtime, a difference of {gap:.2f} percentage points.",
        action="Treat overtime as a workload warning signal. Review teams with repeated overtime, rebalance staffing, and track burnout risk."
    )

    st.header("Remote Work and Retention")
    fig, remote_summary = attrition_bar(filtered_df, "remote_work", "Attrition Rate by Remote Work Status", rate=True)
    st.plotly_chart(fig, use_container_width=True, key="q3_remote_work")
    remote_rate = remote_summary.loc[remote_summary["remote_work"] == "Yes", "attrition_rate"].iloc[0] if "Yes" in remote_summary["remote_work"].values else 0
    non_remote_rate = remote_summary.loc[remote_summary["remote_work"] == "No", "attrition_rate"].iloc[0] if "No" in remote_summary["remote_work"].values else 0
    remote_effect = non_remote_rate - remote_rate
    remote_share = filtered_df["remote_work"].eq("Yes").mean() * 100
    insight_box(
        insight=f"Remote employees show {remote_rate:.2f}% attrition compared with {non_remote_rate:.2f}% for non-remote employees. That is a {remote_effect:.2f}-point lower attrition rate for remote employees.",
        warning=f"Only {remote_share:.2f}% of the selected employees work remotely, so this is an association rather than proof that remote work alone causes retention.",
        action="Where roles allow it, test hybrid or remote options for high-attrition employee groups and compare results before and after the policy."
    )


def segmentation_page():
    st.title("Employee Segmentation Insights")
    metric_row(filtered_df)
    st.divider()

    st.header("Pay Fairness Within Job Levels")
    fig, _ = heatmap_rate(filtered_df, "job_level", "pay_band_within_level", "Attrition Rate by Job Level and Pay Band Within Level")
    st.plotly_chart(fig, use_container_width=True, key="q4_pay_fairness_heatmap")
    pay_summary = rate_summary(filtered_df, "pay_band_within_level")
    pay_order = [x for x in ORDINAL_ORDERS["pay_band_within_level"] if x in list(pay_summary["pay_band_within_level"].astype(str))]
    pay_summary = pay_summary.set_index("pay_band_within_level").reindex(pay_order).dropna().reset_index()
    if len(pay_summary) >= 2:
        pay_gap = pay_summary.iloc[0]["attrition_rate"] - pay_summary.iloc[-1]["attrition_rate"]
        plateau = "The benefit of higher pay is not perfectly linear, so pay should be managed as fairness bands rather than the only retention lever."
        if len(pay_summary) >= 4:
            final_drop = pay_summary.iloc[-2]["attrition_rate"] - pay_summary.iloc[-1]["attrition_rate"]
            if abs(final_drop) < 2:
                plateau = "The benefit appears to flatten at the top pay band, so correcting low-band gaps should come first."
    else:
        pay_gap, plateau = 0, "There is not enough filtered data to judge pay-band effects."
    insight_box(
        insight=f"Low-pay employees within the same job level show a {pay_gap:.2f}-point difference versus high-pay employees. {plateau}",
        action="Review pay bands inside each job level. Prioritize employees in low pay bands before broad salary increases."
    )

    st.header("Retention Timeline")
    fig, years_summary = attrition_bar(filtered_df, "years_company_group", "Attrition Rate by Years at Company", rate=True)
    st.plotly_chart(fig, use_container_width=True, key="q5_years_timeline")
    top_years = years_summary.sort_values("attrition_rate", ascending=False).iloc[0]
    insight_box(
        insight=f"The highest attrition stage is {top_years['years_company_group']} with {top_years['attrition_rate']:.2f}% attrition.",
        warning="The cleaning stage found logical inconsistencies in tenure-related fields because the dataset is synthetic, so this timeline should be interpreted carefully.",
        action="Aim retention effort at the highest-risk tenure stage: onboarding for early tenure, career pathing for mid-career, or recognition for long-tenure employees."
    )

    st.header("Engagement Warning Signs")
    fig, engagement_pivot = heatmap_rate(filtered_df, "job_satisfaction", "work_life_balance", "Attrition Rate by Job Satisfaction and Work-Life Balance")
    st.plotly_chart(fig, use_container_width=True, key="q6_engagement_heatmap")
    stacked = engagement_pivot.stack().dropna()
    if not stacked.empty:
        max_idx = stacked.idxmax()
        max_rate = stacked.max()
        text = f"{max_idx[0]} Job Satisfaction + {max_idx[1]} Work-Life Balance"
    else:
        text, max_rate = "Not enough data", 0
    insight_box(
        insight=f"The strongest engagement warning sign is {text}, with {max_rate:.2f}% attrition.",
        action="Managers should watch for employees reporting both weak satisfaction and weak work-life balance, then trigger a retention conversation."
    )

    st.header("Life-Stage Attrition Risk")
    life_summary = rate_summary(filtered_df, "life_stage_profile")
    threshold = min_segment_count(filtered_df)
    life_summary = life_summary[life_summary["employee_count"] >= threshold]
    if life_summary.empty:
        st.warning("Not enough employees per life-stage group after filters.")
    else:
        top_life = life_summary.sort_values("attrition_rate", ascending=False).head(10)
        fig = px.bar(
            top_life.sort_values("attrition_rate", ascending=True),
            x="attrition_rate", y="life_stage_profile", orientation="h", text="attrition_rate",
            title="Highest-Attrition Life-Stage Profiles",
            labels={"attrition_rate": "Attrition Rate (%)", "life_stage_profile": "Age | Marital Status | Dependents"},
            color_discrete_sequence=[BLUE], hover_data=["employee_count"]
        )
        fig.update_traces(texttemplate="%{text:.2f}%", textposition="outside")
        fig.update_layout(height=max(450, len(top_life) * 48))
        fig = add_company_average_line(fig, top_life.sort_values("attrition_rate", ascending=True)["life_stage_profile"], filtered_df["attrition"].mean() * 100)
        st.plotly_chart(apply_chart_layout(fig), use_container_width=True, key="q7_life_stage")
        highest_life = top_life.iloc[0]
        insight_box(
            insight=f"The highest-risk life-stage profile is {highest_life['life_stage_profile']} with {highest_life['attrition_rate']:.2f}% attrition across {int(highest_life['employee_count']):,} employees.",
            action="Use flexible benefits rather than one-size-fits-all retention, combining scheduling, family support, and career mobility depending on the group."
        )


def decisions_page():
    st.title("Retention Decisions")
    metric_row(filtered_df)
    baseline = filtered_df["attrition"].mean() * 100
    st.divider()

    st.header("Career Stagnation and Growth Signals")
    growth_summary = (
        filtered_df.groupby(["job_level", "growth_profile"], observed=False)
        .agg(employee_count=("employee_id", "count"), attrition_rate=("attrition", "mean"))
        .reset_index().dropna()
    )
    growth_summary["attrition_rate"] = (growth_summary["attrition_rate"] * 100).round(2)
    fig = px.bar(
        growth_summary, x="job_level", y="attrition_rate", color="growth_profile",
        barmode="group", text="attrition_rate",
        title="Attrition Rate by Job Level and Growth Signal Profile",
        labels={"job_level": "Job Level", "attrition_rate": "Attrition Rate (%)", "growth_profile": "Growth Profile"},
        category_orders=ORDINAL_ORDERS
    )
    fig.update_traces(texttemplate="%{text:.2f}%", textposition="outside")
    fig = add_company_average_line(fig, growth_summary["job_level"].dropna().unique(), baseline)
    st.plotly_chart(apply_chart_layout(fig), use_container_width=True, key="q8_growth_stagnation")
    stuck_rows = growth_summary[growth_summary["growth_profile"] == "Stuck: no promotions/opportunities"]
    stuck_rate = stuck_rows["attrition_rate"].mean() if not stuck_rows.empty else 0
    stuck_count = stuck_rows["employee_count"].sum() if not stuck_rows.empty else 0
    insight_box(
        insight=f"The stagnation segment combines 0 promotions, no leadership opportunities, and no innovation opportunities. Across job levels, this group averages about {stuck_rate:.2f}% attrition across {int(stuck_count):,} employees.",
        action="Create internal mobility paths: quarterly promotion reviews, stretch projects, leadership rotations, and innovation assignments for employees without growth signals."
    )

    st.header("Highest-Risk Employee Profile")
    risk_summary = rate_summary(filtered_df, "risk_profile")
    risk_summary = risk_summary[risk_summary["employee_count"] >= min_segment_count(filtered_df)]
    if risk_summary.empty:
        st.warning("Not enough employees per risk profile after filters.")
    else:
        top_risks = risk_summary.sort_values("attrition_rate", ascending=False).head(10)
        fig = px.bar(
            top_risks.sort_values("attrition_rate", ascending=True),
            x="attrition_rate", y="risk_profile", orientation="h", text="attrition_rate",
            title="Top High-Risk Employee Profiles by Attrition Rate",
            labels={"attrition_rate": "Attrition Rate (%)", "risk_profile": "Risk Profile"},
            color_discrete_sequence=[BLUE], hover_data=["employee_count"]
        )
        fig.update_traces(texttemplate="%{text:.2f}%", textposition="outside")
        fig.update_layout(height=max(480, len(top_risks) * 55))
        fig = add_company_average_line(fig, top_risks.sort_values("attrition_rate", ascending=True)["risk_profile"], baseline)
        st.plotly_chart(apply_chart_layout(fig), use_container_width=True, key="q9_highest_risk_profile")
        highest = top_risks.iloc[0]
        lift = highest["attrition_rate"] - baseline
        insight_box(
            insight=f"The highest-risk profile is {highest['risk_profile']}. This group has {highest['attrition_rate']:.2f}% attrition, which is {lift:.2f} points above the company average, and includes {int(highest['employee_count']):,} employees.",
            action="Treat this as a targeted retention list. Because the segment size is shown, leadership can judge whether the risk is big enough for immediate intervention."
        )

    st.header("What Moves the Needle")
    driver_features = ["job_level", "work_life_balance", "remote_work", "overtime", "marital_status", "pay_band_within_level", "years_company_group", "growth_profile", "job_satisfaction", "employee_recognition"]
    rows = []
    min_count = min_segment_count(filtered_df)
    for feature in driver_features:
        temp = rate_summary(filtered_df, feature)
        temp = temp[temp["employee_count"] >= min_count]
        if temp.empty:
            continue
        top_group = temp.sort_values("attrition_rate", ascending=False).iloc[0]
        shift = top_group["attrition_rate"] - baseline
        if shift > 0:
            rows.append({
                "driver": humanize(feature),
                "highest_risk_group": str(top_group[feature]),
                "attrition_rate": top_group["attrition_rate"],
                "shift_above_baseline": round(shift, 2),
                "employee_count": int(top_group["employee_count"]),
                "potential_reduction_if_baseline": int(round(top_group["employee_count"] * shift / 100))
            })
    drivers = pd.DataFrame(rows).sort_values("shift_above_baseline", ascending=False).head(3)
    if drivers.empty:
        st.warning("No driver group is above the selected baseline after filters.")
    else:
        drivers["label"] = drivers["driver"] + ": " + drivers["highest_risk_group"]
        fig = px.bar(
            drivers.sort_values("shift_above_baseline", ascending=True),
            x="shift_above_baseline", y="label", orientation="h", text="shift_above_baseline",
            title="Top 3 Drivers Ranked by Attrition Lift Above Company Average",
            labels={"shift_above_baseline": "Percentage Points Above Company Average", "label": "Driver and Highest-Risk Group"},
            color_discrete_sequence=[BLUE],
            hover_data=["attrition_rate", "employee_count", "potential_reduction_if_baseline"]
        )
        fig.update_traces(texttemplate="+%{text:.2f} pts", textposition="outside")
        fig.update_layout(height=420)
        st.plotly_chart(apply_chart_layout(fig), use_container_width=True, key="q10_top_drivers")
        top = drivers.iloc[0]
        insight_box(
            insight=f"The strongest next-quarter lever is {top['driver']} — specifically {top['highest_risk_group']}. This group is {top['shift_above_baseline']:.2f} points above baseline across {int(top['employee_count']):,} employees.",
            action=f"Focus next quarter on {top['highest_risk_group']} within {top['driver']}. If this group were brought down to the company average, the rough potential reduction is about {int(top['potential_reduction_if_baseline']):,} fewer leavers in this selected population."
        )


pages = {
    "Dashboard": [st.Page(home_page, title="Home", icon="🏠")],
    "Dashboard Sections": [
        st.Page(foundations_page, title="Business Overview", icon="📌"),
        st.Page(segmentation_page, title="Employee Segments", icon="👥"),
        st.Page(decisions_page, title="Retention Decisions", icon="🎯"),
    ],
}
navigation = st.navigation(pages)
navigation.run()
