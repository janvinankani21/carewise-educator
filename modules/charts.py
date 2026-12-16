"""Plotly charts for the CAREWISE dashboard (one consistent, colour-blind-checked style)."""
from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go

from modules.schema import ACTIVE_STATUSES, SEVERITIES, STATUSES

INK = "#191919"
INK_2 = "#666666"
GRID = "#e7e7e7"
AXIS = "#c2c2c2"
BLUE = "#257de0"
ORANGE = "#f47230"
SEQ = ["#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]
STATUS_COLORS = {
    "Open": "#f18a59",          # serious
    "In Progress": "#fbb315",   # warning
    "Escalated": "#dc3c3d",     # critical
    "Resolved": "#0aac23",      # good
    "Closed - Unresolved": "#9c9c9c",
}
FONT = 'system-ui, -apple-system, "Segoe UI", Roboto, sans-serif'


def _style(fig: go.Figure, title: str, height: int = 380, legend: bool = False) -> go.Figure:
    fig.update_layout(
        title=dict(text=title, font=dict(size=15, color=INK), x=0, xanchor="left"),
        font=dict(family=FONT, size=12, color=INK_2),
        paper_bgcolor="#ffffff", plot_bgcolor="#ffffff",
        margin=dict(l=10, r=20, t=50, b=10), height=height,
        showlegend=legend, hoverlabel=dict(bgcolor="#ffffff", font_color=INK, bordercolor=AXIS),
        legend=dict(orientation="h", yanchor="bottom", y=1.0, xanchor="right", x=1, title_text=""),
        bargap=0.3,
    )
    fig.update_xaxes(automargin=True, gridcolor=GRID, linecolor=AXIS, zeroline=False, tickfont=dict(color=INK_2))
    fig.update_yaxes(automargin=True, gridcolor=GRID, linecolor=AXIS, zeroline=False, tickfont=dict(color=INK_2))
    try:  # rounded bar ends (plotly 5.19+)
        fig.update_layout(barcornerradius=4)
    except Exception:  # noqa: BLE001
        pass
    return fig


def empty(title: str) -> go.Figure:
    fig = go.Figure()
    fig.add_annotation(text="No records match the filters", showarrow=False, font=dict(size=14, color=INK_2))
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False)
    return _style(fig, title, height=260)


def by_category(a: pd.DataFrame) -> go.Figure:
    t = "Challenges by type"
    if a.empty:
        return empty(t)
    s = a["category"].value_counts().sort_values()
    fig = go.Figure(go.Bar(
        x=s.values, y=s.index, orientation="h", marker_color=BLUE, text=s.values,
        textposition="outside", textfont=dict(color=INK_2), cliponaxis=False,
        hovertemplate="%{y}<br><b>%{x}</b> challenges<extra></extra>"))
    fig.update_xaxes(showgrid=False, showticklabels=False)
    fig.update_yaxes(showgrid=False)
    return _style(fig, t, height=max(300, 34 * len(s) + 60))


def status_by_category(a: pd.DataFrame) -> go.Figure:
    t = "Status of each challenge type (share of records)"
    if a.empty:
        return empty(t)
    ct = pd.crosstab(a["category"], a["status"])
    ct = ct.reindex(columns=[s for s in STATUSES if s in ct.columns])
    pct = ct.div(ct.sum(axis=1), axis=0) * 100
    order = pct.get("Resolved", pd.Series(0, index=pct.index)).sort_values().index
    fig = go.Figure()
    for st_ in pct.columns:
        fig.add_bar(
            y=order, x=pct.loc[order, st_], name=st_, orientation="h",
            marker=dict(color=STATUS_COLORS[st_], line=dict(color="#ffffff", width=2)),
            customdata=ct.loc[order, st_],
            hovertemplate="%{y}<br>" + st_ + ": <b>%{x:.0f}%</b> (%{customdata})<extra></extra>")
    fig.update_layout(barmode="stack")
    fig.update_xaxes(ticksuffix="%", range=[0, 100])
    fig.update_yaxes(showgrid=False)
    fig = _style(fig, t, height=max(320, 34 * len(order) + 90), legend=True)
    fig.update_layout(barcornerradius=0, legend=dict(orientation="h", traceorder="normal",
                                                    yanchor="top", y=-0.12, xanchor="left", x=0))
    fig.update_layout(margin=dict(b=40), height=fig.layout.height + 30)
    return fig


def monthly_trend(a: pd.DataFrame) -> go.Figure:
    t = "Challenges logged vs resolved each month"
    if a.empty:
        return empty(t)
    logged = a.groupby("month").size()
    res = a[a["status"] == "Resolved"].dropna(subset=["resolution_date"])
    resolved = res.groupby(res["resolution_date"].dt.to_period("M").dt.to_timestamp()).size()
    idx = logged.index.union(resolved.index)
    idx = idx[idx <= a["month"].max()]
    this_month = pd.Timestamp.today().to_period("M").to_timestamp()
    if len(idx[idx < this_month]) >= 2:  # hide the unfinished current month (it always looks like a drop)
        idx = idx[idx < this_month]
    logged, resolved = logged.reindex(idx, fill_value=0), resolved.reindex(idx, fill_value=0)
    fig = go.Figure()
    fig.add_scatter(x=idx, y=logged.values, name="Logged", mode="lines+markers",
                    line=dict(color=BLUE, width=2), marker=dict(size=8, line=dict(color="#fff", width=2)))
    fig.add_scatter(x=idx, y=resolved.values, name="Resolved", mode="lines+markers",
                    line=dict(color=ORANGE, width=2), marker=dict(size=8, line=dict(color="#fff", width=2)))
    fig.update_traces(hovertemplate="%{y}")
    fig.update_layout(hovermode="x unified")
    fig.update_xaxes(showgrid=False, tickformat="%b %Y", hoverformat="%B %Y")
    fig.update_yaxes(rangemode="tozero")
    return _style(fig, t, legend=True)


def severity_heatmap(a: pd.DataFrame) -> go.Figure:
    t = "How serious are they? (number of records)"
    if a.empty:
        return empty(t)
    ct = pd.crosstab(a["category"], a["severity"].astype(str)).reindex(columns=SEVERITIES, fill_value=0)
    ct = ct.loc[ct.sum(axis=1).sort_values().index]
    scale = [[i / (len(SEQ) - 1), c] for i, c in enumerate(SEQ)]
    zmax = max(1, int(ct.values.max()))
    fig = go.Figure(go.Heatmap(
        z=ct.values, x=ct.columns, y=ct.index, colorscale=scale, zmin=0, zmax=zmax,
        xgap=2, ygap=2, showscale=False,
        text=ct.values, texttemplate="%{text}",
        hovertemplate="%{y}<br>%{x}: <b>%{z}</b><extra></extra>"))
    # dark text on light cells, white text on dark cells
    fig.data[0].update(textfont=dict(size=12))
    fig.update_xaxes(side="top", showgrid=False)
    fig.update_yaxes(showgrid=False)
    fig = _style(fig, t, height=max(320, 34 * len(ct) + 90))
    fig.update_layout(margin=dict(t=80))
    return fig


def avg_days_by_category(a: pd.DataFrame) -> go.Figure:
    t = "Median days to resolve (resolved records)"
    r = a[a["status"] == "Resolved"].dropna(subset=["days_to_resolve"])
    if r.empty:
        return empty(t)
    s = r.groupby("category")["days_to_resolve"].median().sort_values()
    n = r.groupby("category").size().reindex(s.index)
    fig = go.Figure(go.Bar(
        x=s.values, y=s.index, orientation="h", marker_color=BLUE, customdata=n.values,
        text=[f"{v:.0f} d" for v in s.values], textposition="outside", textfont=dict(color=INK_2),
        cliponaxis=False,
        hovertemplate="%{y}<br>Median <b>%{x:.0f} days</b> (from %{customdata} records)<extra></extra>"))
    fig.update_xaxes(showgrid=False, showticklabels=False)
    fig.update_yaxes(showgrid=False)
    return _style(fig, t, height=max(300, 34 * len(s) + 60))


def resolution_by_channel(a: pd.DataFrame) -> go.Figure:
    t = "Does reporting help? Resolved rate by where it was reported"
    if a.empty:
        return empty(t)
    g = a.groupby("reported_to")["status"].agg(n="size", resolved=lambda s: (s == "Resolved").mean() * 100)
    g = g[g["n"] >= 5].sort_values("resolved")
    if g.empty:
        return empty(t)
    fig = go.Figure(go.Bar(
        x=g["resolved"], y=g.index, orientation="h", marker_color=BLUE, customdata=g["n"],
        text=[f"{v:.0f}%" for v in g["resolved"]], textposition="outside", textfont=dict(color=INK_2),
        cliponaxis=False,
        hovertemplate="%{y}<br><b>%{x:.0f}%</b> resolved (of %{customdata} records)<extra></extra>"))
    fig.update_xaxes(showgrid=False, showticklabels=False, range=[0, 105])
    fig.update_yaxes(showgrid=False)
    return _style(fig, t, height=max(300, 34 * len(g) + 60))


def group_counts(a: pd.DataFrame, col: str, title: str, min_group: int = 5, top: int = 15) -> go.Figure:
    """Count of records by a group, hiding groups smaller than min_group (privacy)."""
    if a.empty:
        return empty(title)
    s = a[col].replace("", "Not given").value_counts()
    s = s[s >= min_group].head(top).sort_values()
    if s.empty:
        return empty(title)
    active = a[a["status"].isin(ACTIVE_STATUSES)][col].value_counts().reindex(s.index, fill_value=0)
    fig = go.Figure(go.Bar(
        x=s.values, y=s.index, orientation="h", marker_color=BLUE, customdata=active.values,
        text=s.values, textposition="outside", textfont=dict(color=INK_2), cliponaxis=False,
        hovertemplate="%{y}<br><b>%{x}</b> challenges, %{customdata} still open<extra></extra>"))
    fig.update_xaxes(showgrid=False, showticklabels=False)
    fig.update_yaxes(showgrid=False)
    return _style(fig, title, height=max(280, 30 * len(s) + 60))


def stress_by_role(a: pd.DataFrame) -> go.Figure:
    t = "Average stress level by role (1 = calm, 10 = very high)"
    d = a.dropna(subset=["stress_level"])
    if d.empty:
        return empty(t)
    g = d.groupby("role")["stress_level"].agg(["mean", "size"])
    g = g[g["size"] >= 5].sort_values("mean")
    fig = go.Figure(go.Bar(
        x=g["mean"], y=g.index, orientation="h", marker_color=BLUE, customdata=g["size"],
        text=[f"{v:.1f}" for v in g["mean"]], textposition="outside", textfont=dict(color=INK_2),
        cliponaxis=False,
        hovertemplate="%{y}<br>Average stress <b>%{x:.1f}</b> (%{customdata} records)<extra></extra>"))
    fig.update_xaxes(showgrid=False, showticklabels=False, range=[0, 10.5])
    fig.update_yaxes(showgrid=False)
    return _style(fig, t, height=max(300, 32 * len(g) + 60))
