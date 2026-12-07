"""
Plotly chart builders.

Color choices here follow a deliberate system rather than picking whatever
looks nice:

- Status BREAKDOWN is a mix of ordinal progress (Applied -> Screening ->
  Interview, one hue getting darker as you move forward — validated with
  the dataviz skill's ordinal-ramp checker) and fixed status meaning for
  the three terminal outcomes (Offer = good/green, Rejected = critical/red,
  Withdrawn/Ghosted = muted gray — status colors are reserved and never
  reused for anything else).
- The TIMELINE is a single measure (count), so it uses one hue. The TREEMAP
  keeps the established status colors as users drill into work form and source.
- Every bar gets a direct value label rather than relying on hover alone,
  since a couple of the status colors don't clear 3:1 contrast on their own
  and need that as a "relief channel."
"""

import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

# Ordinal ramp (validated: light->dark blue, monotone lightness, single hue)
ORDINAL_BLUE = {
    "Applied": "#86b6ef",
    "Screening": "#5598e7",
    "Interview": "#2a78d6",
}

# Fixed status meaning — reserved, never reused as "series N"
STATUS_COLORS = {
    **ORDINAL_BLUE,
    "Offer": "#0ca30c",       # good
    "Rejected": "#d03b3b",    # critical
    "Withdrawn": "#898781",   # muted / neutral drop-off
    "Ghosted": "#ec835a",     # serious / ambiguous outcome
}

SEQUENTIAL_BLUE = "#2a78d6"

CHART_LAYOUT_DEFAULTS = dict(
    plot_bgcolor="#fcfcfb",
    paper_bgcolor="#fcfcfb",
    font_color="#0b0b0b",
    margin=dict(l=10, r=10, t=40, b=10),
)


def status_breakdown_chart(counts_df: pd.DataFrame) -> go.Figure:
    """Horizontal bar of applications per status, in funnel order (not alphabetical)."""
    colors = [STATUS_COLORS.get(s, "#898781") for s in counts_df["status"]]

    fig = go.Figure(
        go.Bar(
            x=counts_df["count"],
            y=counts_df["status"],
            orientation="h",
            marker_color=colors,
            text=counts_df["count"],
            textposition="outside",
        )
    )
    # Keep funnel order top-to-bottom (Applied first) rather than Plotly's
    # default of sorting bars by value.
    fig.update_yaxes(categoryorder="array", categoryarray=counts_df["status"][::-1])
    fig.update_layout(
        title="Applications by status",
        xaxis_title="Applications",
        yaxis_title=None,
        showlegend=False,
        **CHART_LAYOUT_DEFAULTS,
    )
    return fig


def timeline_chart(df: pd.DataFrame, freq: str = "W") -> go.Figure:
    """Applications submitted per week (or 'M' for month), a single time series."""
    counts = (
        df.set_index("date_applied")
        .resample(freq)
        .size()
        .reset_index(name="count")
    )
    fig = px.area(
        counts,
        x="date_applied",
        y="count",
        color_discrete_sequence=[SEQUENTIAL_BLUE],
    )
    fig.update_traces(line=dict(width=2), fillcolor="rgba(42,120,214,0.15)")
    fig.update_layout(
        title="Applications over time",
        xaxis_title=None,
        yaxis_title="Applications",
        **CHART_LAYOUT_DEFAULTS,
    )
    return fig


def application_treemap_chart(df: pd.DataFrame) -> go.Figure:
    """Hierarchical view of applications by status, work form, and source."""
    tree_data = df[["status", "work_form", "source"]].copy()
    tree_data["work_form"] = tree_data["work_form"].fillna("Not specified")
    tree_data["source"] = tree_data["source"].fillna("Not specified")
    counts = (
        tree_data.groupby(["status", "work_form", "source"], dropna=False)
        .size()
        .reset_index(name="applications")
    )

    fig = px.treemap(
        counts,
        path=[px.Constant("All applications"), "status", "work_form", "source"],
        values="applications",
        color="status",
        color_discrete_map=STATUS_COLORS,
    )
    fig.update_traces(
        textinfo="label+value+percent root",
        hovertemplate="<b>%{label}</b><br>Applications: %{value}<br>%{percentRoot:.1%} of total<extra></extra>",
        marker=dict(line=dict(color="#fcfcfb", width=2)),
        root_color="#e8edf3",
    )
    fig.update_layout(
        title="Applications by status, work form, and source",
        **CHART_LAYOUT_DEFAULTS,
    )
    return fig
