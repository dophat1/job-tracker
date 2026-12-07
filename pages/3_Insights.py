import streamlit as st

from db.queries import get_all_applications
from utils import metrics
from utils.charts import application_treemap_chart, timeline_chart

st.title("Insights")


@st.cache_data
def load_data():
    return get_all_applications()


df = load_data()

if len(df) == 0:
    st.info("No data yet — add some applications first.")
    st.stop()

# --- Conversion / response rates as stat tiles, not a chart ---
# (a handful of percentages is a "hero number" job, not a plot — see the
# dataviz skill's form guidance)
st.subheader("Conversion & response")
c1, c2, c3, c4 = st.columns(4)
c1.metric("Response rate", f"{metrics.response_rate(df)}%")
c2.metric("Interview rate", f"{metrics.interview_rate(df)}%")
c3.metric("Offer rate", f"{metrics.offer_rate(df)}%")
avg_response = metrics.avg_response_time_days(df)
c4.metric("Avg. response time", f"{avg_response} days" if avg_response is not None else "—")

st.divider()

# --- Timeline ---
st.subheader("Timeline")
freq_label = st.radio("Group by", options=["Week", "Month"], horizontal=True)
freq = "W" if freq_label == "Week" else "ME"
st.plotly_chart(timeline_chart(df, freq=freq), width="stretch")

st.divider()

# --- Application tree ---
st.subheader("Application tree analysis")
st.caption("Explore how applications split by status, work form, and source.")
st.plotly_chart(application_treemap_chart(df), width="stretch")
