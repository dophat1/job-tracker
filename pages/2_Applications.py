import streamlit as st
from db.queries import get_all_applications, update_application, delete_application
from db.database import STATUS_ORDER

st.title("Applications")


@st.cache_data
def load_data():
    return get_all_applications()


df = load_data()

# --- sidebar filters ---
st.sidebar.header("Filters")
status_filter = st.sidebar.multiselect("Status", options=STATUS_ORDER, default=[])
company_search = st.sidebar.text_input("Search company")

filtered = df.copy()
if status_filter:
    filtered = filtered[filtered["status"].isin(status_filter)]
if company_search:
    filtered = filtered[filtered["company"].str.contains(company_search, case=False, na=False)]

st.caption(f"Showing {len(filtered)} of {len(df)} applications")

# --- editable table ---
# num_rows="fixed": adding new applications is handled on the dedicated
# Add/Update page (next lesson) with proper required-field validation,
# rather than here where a half-filled new row could violate the
# database's NOT NULL constraints on company/role/date_applied.
edited = st.data_editor(
    filtered,
    num_rows="fixed",
    key="editor",
    disabled=["id"],
    width="stretch",
    hide_index=True,
)

# --- sync edited data to database ---
changes = st.session_state["editor"]

for row_pos, changed_fields in changes["edited_rows"].items():
    app_id = int(filtered.iloc[row_pos]["id"])
    update_application(app_id, **changed_fields)

for row_pos in changes["deleted_rows"]:
    app_id = int(filtered.iloc[row_pos]["id"])
    delete_application(app_id)

if changes["edited_rows"] or changes["deleted_rows"]:
    st.cache_data.clear()
    st.rerun()
