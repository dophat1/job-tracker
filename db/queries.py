"""CRUD operations shared by the Streamlit pages."""

from datetime import date, datetime

import pandas as pd
from sqlalchemy import text

from db.database import get_engine


EDITABLE_FIELDS = {
    "company", "role", "date_applied", "status", "work_form", "source",
    "location", "salary_range", "response_date", "notes",
}


def _value(value):
    """Store dates in ISO form, matching the existing SQLite data."""
    if isinstance(value, (date, datetime)):
        return value.isoformat()[:10]
    if pd.isna(value):
        return None
    return value


def get_all_applications() -> pd.DataFrame:
    with get_engine().connect() as conn:
        return pd.read_sql_query(
            text("SELECT * FROM applications ORDER BY date_applied DESC, id DESC"),
            conn,
            parse_dates=["date_applied", "last_update", "response_date"],
        )


def add_application(
    company: str,
    role: str,
    date_applied: date,
    status: str = "Applied",
    work_form: str = "Onsite",
    source: str | None = None,
    location: str | None = None,
    salary_range: str | None = None,
    notes: str | None = None,
) -> int:
    values = dict(
        company=company, role=role, date_applied=_value(date_applied),
        status=status, work_form=work_form, source=source, location=location,
        salary_range=salary_range, last_update=date.today().isoformat(), notes=notes,
    )
    columns = ", ".join(values)
    params = ", ".join(f":{key}" for key in values)
    with get_engine().begin() as conn:
        if conn.dialect.name == "postgresql":
            result = conn.execute(text(
                f"INSERT INTO applications ({columns}) VALUES ({params}) RETURNING id"
            ), values)
            return result.scalar_one()
        result = conn.execute(text(
            f"INSERT INTO applications ({columns}) VALUES ({params})"
        ), values)
        return result.lastrowid


def update_status(app_id: int, new_status: str, response_date: date | None = None) -> None:
    fields = {"status": new_status}
    if response_date is not None:
        fields["response_date"] = response_date
    update_application(app_id, **fields)


def update_application(app_id: int, **fields) -> None:
    if not fields:
        return
    unknown = set(fields) - EDITABLE_FIELDS
    if unknown:
        raise ValueError(f"Unknown application fields: {', '.join(sorted(unknown))}")
    values = {key: _value(value) for key, value in fields.items()}
    values["last_update"] = date.today().isoformat()
    values["id"] = int(app_id)
    set_clause = ", ".join(f"{key} = :{key}" for key in values if key != "id")
    with get_engine().begin() as conn:
        conn.execute(text(f"UPDATE applications SET {set_clause} WHERE id = :id"), values)


def delete_application(app_id: int) -> None:
    with get_engine().begin() as conn:
        conn.execute(text("DELETE FROM applications WHERE id = :id"), {"id": int(app_id)})
