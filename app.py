from datetime import date, timedelta

import streamlit as st
import streamlit.components.v1 as components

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

# Keep the chosen deadline in the URL so it survives refreshes and can be bookmarked.
deadline_param = st.query_params.get("deadline")
try:
    default_deadline = date.fromisoformat(deadline_param) if deadline_param else date.today() + timedelta(days=30)
except ValueError:
    default_deadline = date.today() + timedelta(days=30)

deadline = st.date_input("Job-search deadline", value=default_deadline)
st.query_params["deadline"] = deadline.isoformat()

components.html(
    f"""
    <div class="countdown" role="timer" aria-live="off" aria-label="Time remaining until the job-search deadline">
      <div class="label">TIME REMAINING</div>
      <div id="clock">Loading countdown…</div>
      <div class="deadline">Deadline: {deadline.strftime('%d %B %Y')}</div>
    </div>
    <style>
      :root {{ color-scheme: light dark; }}
      body {{ margin: 0; font-family: system-ui, sans-serif; }}
      .countdown {{ padding: 18px 22px; border-radius: 12px; background: rgba(42,120,214,.10); text-align: center; }}
      .label {{ font-size: 12px; letter-spacing: .14em; opacity: .7; }}
      #clock {{ margin: 5px 0; font-size: clamp(24px, 5vw, 42px); font-weight: 600; font-variant-numeric: tabular-nums; }}
      .deadline {{ font-size: 13px; opacity: .7; }}
    </style>
    <script>
      const target = new Date("{deadline.isoformat()}T23:59:59").getTime();
      const clock = document.getElementById("clock");
      function updateCountdown() {{
        const remaining = Math.max(0, target - Date.now());
        const days = Math.floor(remaining / 86400000);
        const hours = Math.floor((remaining % 86400000) / 3600000);
        const minutes = Math.floor((remaining % 3600000) / 60000);
        const seconds = Math.floor((remaining % 60000) / 1000);
        clock.textContent = `${{days}}d ${{String(hours).padStart(2, "0")}}h ${{String(minutes).padStart(2, "0")}}m ${{String(seconds).padStart(2, "0")}}s`;
        if (remaining === 0) clock.textContent = "Deadline reached";
      }}
      updateCountdown();
      setInterval(updateCountdown, 1000);
    </script>
    """,
    height=150,
)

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
