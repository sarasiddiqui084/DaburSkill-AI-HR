
import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="DaburSkill AI", page_icon="🌿", layout="wide")

st.markdown("""
<style>
.stApp {background-color:#f6f8f4;}
[data-testid="stMetric"] {
    background:white; padding:18px; border-radius:12px;
    border:1px solid #e2e8df;
}
h1,h2,h3 {color:#174b32;}
</style>
""", unsafe_allow_html=True)

st.title("🌿 DaburSkill AI")
st.subheader("AI-Supported Employee Training & Learning Analytics")
st.caption("Academic prototype | Demonstration data — not actual Dabur employee records")

@st.cache_data
def load_default():
    return pd.read_csv("dabur_training_data.csv")

uploaded = st.sidebar.file_uploader("Upload updated employee data", type=["csv", "xlsx"])

if uploaded:
    if uploaded.name.endswith(".xlsx"):
        df = pd.read_excel(uploaded)
    else:
        df = pd.read_csv(uploaded)
else:
    df = load_default()

required = [
    "Employee_ID", "Department", "Training_Program",
    "Training_Hours", "Completion_Status",
    "Pre_Training_Score", "Post_Training_Score",
    "Feedback_Score", "Training_Cost"
]

missing = [c for c in required if c not in df.columns]
if missing:
    st.error("Missing required columns: " + ", ".join(missing))
    st.stop()

df["Score_Improvement"] = (
    df["Post_Training_Score"] - df["Pre_Training_Score"]
)

st.sidebar.header("Dashboard Filters")
departments = st.sidebar.multiselect(
    "Select department",
    sorted(df["Department"].dropna().unique()),
    default=sorted(df["Department"].dropna().unique())
)
programs = st.sidebar.multiselect(
    "Select training programme",
    sorted(df["Training_Program"].dropna().unique()),
    default=sorted(df["Training_Program"].dropna().unique())
)

filtered = df[
    df["Department"].isin(departments) &
    df["Training_Program"].isin(programs)
].copy()

if filtered.empty:
    st.warning("No records match your filters.")
    st.stop()

total = len(filtered)
completed = filtered["Completion_Status"].astype(str).str.lower().eq("completed").sum()
completion = completed / total * 100
improvement = filtered["Score_Improvement"].mean()
feedback = filtered["Feedback_Score"].mean()
investment = filtered["Training_Cost"].sum()

st.header("HR Performance Overview")
c1,c2,c3,c4,c5 = st.columns(5)
c1.metric("Employees analysed", f"{total:,}")
c2.metric("Completion rate", f"{completion:.1f}%")
c3.metric("Score improvement", f"{improvement:.1f} points")
c4.metric("Average feedback", f"{feedback:.2f}/5")
c5.metric("Training investment", f"₹{investment:,.0f}")

st.divider()
left,right = st.columns(2)

with left:
    st.subheader("Training effectiveness by department")
    dept = filtered.groupby("Department", as_index=False)["Score_Improvement"].mean()
    fig = px.bar(dept, x="Department", y="Score_Improvement",
                 color="Score_Improvement", title="Average score improvement")
    st.plotly_chart(fig, use_container_width=True)

with right:
    st.subheader("Training completion status")
    status = filtered["Completion_Status"].value_counts().reset_index()
    status.columns = ["Status", "Employees"]
    fig = px.pie(status, names="Status", values="Employees", hole=0.45)
    st.plotly_chart(fig, use_container_width=True)

left,right = st.columns(2)
with left:
    st.subheader("Programme-wise learning outcomes")
    prog = filtered.groupby("Training_Program", as_index=False)["Score_Improvement"].mean()
    fig = px.bar(prog, x="Training_Program", y="Score_Improvement",
                 color="Score_Improvement")
    st.plotly_chart(fig, use_container_width=True)

with right:
    st.subheader("Training investment by department")
    spend = filtered.groupby("Department", as_index=False)["Training_Cost"].sum()
    fig = px.bar(spend, x="Department", y="Training_Cost",
                 labels={"Training_Cost":"Investment (₹)"})
    st.plotly_chart(fig, use_container_width=True)

st.divider()
st.header("Skill-Gap Analysis")
gaps = filtered.groupby(
    ["Department","Training_Program"], as_index=False
).agg(
    Average_Pre_Score=("Pre_Training_Score","mean"),
    Average_Post_Score=("Post_Training_Score","mean"),
    Employees=("Employee_ID","count")
)
gaps["Priority"] = gaps["Average_Pre_Score"].apply(
    lambda x: "High" if x < 50 else ("Medium" if x < 60 else "Low")
)
gaps = gaps.sort_values("Average_Pre_Score")
st.dataframe(gaps, use_container_width=True)

st.header("Automated HR Recommendations")
if completion < 75:
    st.warning("Completion is below 75%. HR should investigate barriers to course completion.")
else:
    st.success("Training completion is at or above the 75% benchmark.")

if feedback < 3.5:
    st.warning("Feedback is below 3.5/5. Review course relevance, trainers and delivery methods.")

if improvement < 10:
    st.warning("Average score improvement is low. Review programme content and learning methods.")
else:
    st.success("The data indicates a positive average improvement in assessment scores.")

high_priority = gaps[gaps["Priority"] == "High"]
if not high_priority.empty:
    st.info("Prioritise learning interventions for the department and programmes with lower pre-training scores.")

st.subheader("Department Performance Summary")
summary = filtered.groupby("Department", as_index=False).agg(
    Employees=("Employee_ID","count"),
    Average_Improvement=("Score_Improvement","mean"),
    Average_Feedback=("Feedback_Score","mean"),
    Training_Investment=("Training_Cost","sum")
)
st.dataframe(summary.round(2), use_container_width=True)

st.download_button(
    "Download filtered employee data",
    filtered.to_csv(index=False).encode("utf-8"),
    "dabur_employee_analysis.csv",
    "text/csv"
)
st.download_button(
    "Download department summary",
    summary.to_csv(index=False).encode("utf-8"),
    "dabur_department_summary.csv",
    "text/csv"
)

st.caption("Note: This prototype uses automated analytical rules and simulated data. It is not connected to Dabur's internal HR systems.")
