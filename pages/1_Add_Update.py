import datetime

import pandas as pd
import streamlit as st

from db.database import database_status, init_db, STATUS_ORDER
from db.queries import add_application, get_all_applications, update_application, delete_application

st.title("Add / Update")
init_db()
st.sidebar.success(database_status())

WORK_FORMS = ["Onsite", "Remote", "Hybrid"]
SOURCES = ["LinkedIn", "Referral", "Company site", "Indeed", "Xing", "Stepstone", "Other"]


@st.cache_data
def load_data():
    return get_all_applications()


df = load_data()

tab_add, tab_update = st.tabs(["Add new application", "Update existing"])

# --- Add new application ---
with tab_add:
    with st.form("add_form", clear_on_submit=True):
        company = st.text_input("Company *")
        role = st.text_input("Role *")
        date_applied = st.date_input("Date applied *", value=datetime.date.today())
        status = st.selectbox("Status", options=STATUS_ORDER, index=0)
        work_form = st.selectbox("Work form", options=WORK_FORMS)
        source = st.selectbox("Source", options=SOURCES)
        location = st.text_input("Location")
        salary_range = st.text_input("Salary range")
        notes = st.text_area("Notes")

        submitted = st.form_submit_button("Add application")

        if submitted:
            if not company or not role:
                st.error("Company and role are required.")
            else:
                add_application(
                    company=company,
                    role=role,
                    date_applied=date_applied,
                    status=status,
                    work_form=work_form,
                    source=source,
                    location=location or None,
                    salary_range=salary_range or None,
                    notes=notes or None,
                )
                st.cache_data.clear()
                st.success(f"Added {role} at {company}.")
                st.rerun()

# --- Update existing application ---
with tab_update:
    if len(df) == 0:
        st.info("No applications yet — add one on the other tab.")
    else:
        options = {
            f"{row.company} — {row.role} ({row.status})": row.id
            for row in df.itertuples()
        }
        picked_label = st.selectbox("Select application", options=list(options.keys()))
        app_id = options[picked_label]
        current = df[df["id"] == app_id].iloc[0]

        with st.form("update_form"):
            new_status = st.selectbox(
                "Status",
                options=STATUS_ORDER,
                index=STATUS_ORDER.index(current["status"]),
            )
            response_date = st.date_input(
                "Response date (optional)",
                value=current["response_date"].date() if pd.notna(current["response_date"]) else None,
            )
            new_notes = st.text_area("Notes", value=current["notes"] or "")

            update_submitted = st.form_submit_button("Save changes")

            if update_submitted:
                fields = {"status": new_status, "notes": new_notes or None}
                if response_date is not None:
                    fields["response_date"] = str(response_date)
                update_application(app_id, **fields)
                st.cache_data.clear()
                st.success("Updated.")
                st.rerun()

        st.divider()
        if st.button("Delete this application", type="secondary"):
            delete_application(app_id)
            st.cache_data.clear()
            st.success("Deleted.")
            st.rerun()
