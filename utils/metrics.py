"""
KPI calculations.

Every function takes the full applications DataFrame and returns a plain
number (or None when there's not enough data yet). Keeping these as pure
functions — no Streamlit calls inside — means they're easy to unit test
and reusable across the Overview and Insights pages.
"""

from __future__ import annotations

import pandas as pd

TERMINAL_STATUSES = ["Offer", "Rejected", "Withdrawn", "Ghosted"]
POSITIVE_PROGRESS_STATUSES = ["Screening", "Interview", "Offer"]


def total_applications(df: pd.DataFrame) -> int:
    return len(df)


def active_applications(df: pd.DataFrame) -> int:
    """Applications not yet in a terminal state — still 'in flight'."""
    return int((~df["status"].isin(TERMINAL_STATUSES)).sum())


def interview_rate(df: pd.DataFrame) -> float | None:
    """% of all applications that reached at least the Interview stage."""
    if len(df) == 0:
        return None
    reached_interview = df["status"].isin(["Interview", "Offer"])
    return round(100 * reached_interview.sum() / len(df), 1)


def offer_rate(df: pd.DataFrame) -> float | None:
    """% of all applications that resulted in an offer."""
    if len(df) == 0:
        return None
    return round(100 * (df["status"] == "Offer").sum() / len(df), 1)


def response_rate(df: pd.DataFrame) -> float | None:
    """% of applications that got ANY response (moved past 'Applied')."""
    if len(df) == 0:
        return None
    responded = df["status"] != "Applied"
    return round(100 * responded.sum() / len(df), 1)


def avg_response_time_days(df: pd.DataFrame) -> float | None:
    """Average days between applying and first response, for rows that have one."""
    has_response = df.dropna(subset=["response_date", "date_applied"])
    if len(has_response) == 0:
        return None
    deltas = (has_response["response_date"] - has_response["date_applied"]).dt.days
    return round(deltas.mean(), 1)


def status_counts(df: pd.DataFrame, status_order: list[str]) -> pd.DataFrame:
    """Counts per status, reindexed to the logical funnel order (not alphabetical)."""
    counts = df["status"].value_counts().reindex(status_order, fill_value=0)
    return counts.reset_index().rename(columns={"index": "status", "count": "count"})
