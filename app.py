import streamlit as st

from db.database import database_status, init_db, STATUS_ORDER
from db.queries import get_all_applications
from utils import metrics
from utils.charts import status_breakdown_chart

st.set_page_config(page_title="Job Tracker", layout="wide", page_icon="📋")

init_db()
st.sidebar.success(database_status())


@st.cache_data
def load_data():
    return get_all_applications()


df = load_data()

st.title("Job Application Tracker")

if len(df) == 0:
    st.info("No applications yet — add one on the **Add / Update** page.")
    st.stop()

# --- KPI row ---
col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("Total applications", metrics.total_applications(df))
col2.metric("Active", metrics.active_applications(df))
col3.metric("Interview rate", f"{metrics.interview_rate(df)}%")
col4.metric("Offer rate", f"{metrics.offer_rate(df)}%")
avg_response = metrics.avg_response_time_days(df)
col5.metric("Avg. response time", f"{avg_response} days" if avg_response is not None else "—")

st.divider()

# --- Status breakdown ---
left, right = st.columns([2, 1])

with left:
    counts = metrics.status_counts(df, STATUS_ORDER)
    st.plotly_chart(status_breakdown_chart(counts), width="stretch")

with right:
    st.subheader("Recent activity")
    recent = df.sort_values("last_update", ascending=False).head(5)
    for _, row in recent.iterrows():
        st.write(f"**{row['company']}** — {row['role']}")
        st.caption(f"{row['status']} · updated {row['last_update'].date()}")
