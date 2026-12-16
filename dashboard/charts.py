"""
charts.py - all Plotly figures used by the dashboard.
Every function receives pandas data and returns a plotly Figure (no Streamlit code here).
"""
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from utils import (RAIN, DISTRICTS, MONTH_NAMES, CATEGORY_ORDER, STATUS_COLORS,
                   STATUS_ORDER, RISK_COLORS)

DISTRICT_COLORS = {"Pune": "#1b5e20", "Nashik": "#8d6e63", "Solapur": "#f9a825",
                   "Nagpur": "#ef6c00", "Satara": "#0277bd"}
GREENS = ["#e8f5e9", "#a5d6a7", "#66bb6a", "#2e7d32", "#1b5e20"]


def _style(fig, height=420, title=None):
    fig.update_layout(template="plotly_white", height=height, title=title,
                      margin=dict(l=10, r=10, t=55 if title else 20, b=10),
                      font=dict(family="Segoe UI, Arial, sans-serif", size=13),
                      legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0))
    return fig


# ------------------------------------------------------------------ rainfall monitoring
def daily_rainfall(df, window=1):
    """Daily rainfall lines; window > 1 shows rolling window totals instead."""
    wide = df.pivot(index="Date", columns="District", values=RAIN).sort_index()
    if window > 1:
        wide = wide.rolling(window, min_periods=window).sum()
    long = wide.reset_index().melt("Date", var_name="District", value_name="mm").dropna()
    label = "Rainfall (mm/day)" if window == 1 else f"{window}-day rainfall total (mm)"
    fig = px.line(long, x="Date", y="mm", color="District", color_discrete_map=DISTRICT_COLORS,
                  labels={"mm": label})
    return _style(fig, 430, label + " by date")


def annual_bar(ann, note_incomplete=True):
    fig = px.bar(ann, x="Year", y="Total_mm", color="District", barmode="group",
                 color_discrete_map=DISTRICT_COLORS, labels={"Total_mm": "Annual rainfall (mm)"})
    fig.update_xaxes(type="category")
    return _style(fig, 420, "Annual rainfall (2006 lacks 1-30 January)" if note_incomplete else "Annual rainfall")


def monthly_series(mt, value="Rain_mm"):
    fig = px.line(mt.sort_values("Period"), x="Period", y=value, color="District",
                  color_discrete_map=DISTRICT_COLORS, labels={"Rain_mm": "Monthly rainfall (mm)", "Period": "Month"})
    return _style(fig, 400, "Monthly rainfall totals")


def seasonal_pattern(clim):
    """clim: DataFrame indexed by district, columns = Jan..Dec (mean monthly mm)."""
    long = clim.reset_index().melt("District", var_name="Month", value_name="mm")
    fig = px.line(long, x="Month", y="mm", color="District", markers=True,
                  color_discrete_map=DISTRICT_COLORS, labels={"mm": "Mean monthly rainfall (mm)"})
    fig.update_xaxes(categoryorder="array", categoryarray=MONTH_NAMES)
    return _style(fig, 400, "Average seasonal pattern")


def climatology_heatmap(clim):
    fig = px.imshow(clim, text_auto=".0f", aspect="auto", color_continuous_scale="YlGn",
                    labels=dict(color="mm / month", x="", y=""))
    return _style(fig, 330, "Average monthly rainfall (mm)")


def comparison_bar(profile, column, label):
    p = profile.sort_values(column, ascending=False)
    fig = px.bar(p, x="District", y=column, color="District", text_auto=".0f",
                 color_discrete_map=DISTRICT_COLORS, labels={column: label})
    fig.update_layout(showlegend=False)
    return _style(fig, 380, label)


def monsoon_actual_vs_normal(mon_d):
    """Actual monsoon rainfall (bars) against the dataset-derived normal (line) for ONE district."""
    fig = go.Figure()
    fig.add_bar(x=mon_d["Year"], y=mon_d["Monsoon_mm"], name="Actual",
                marker_color=[STATUS_COLORS[s] for s in mon_d["Status"]],
                hovertemplate="%{x}: %{y:.0f} mm<extra>Actual</extra>")
    fig.add_scatter(x=mon_d["Year"], y=mon_d["Normal_mm"], mode="lines", name="Normal (2006-2016 mean)",
                    line=dict(color="black", dash="dash"))
    fig.update_xaxes(type="category")
    fig.update_yaxes(title="Monsoon rainfall, Jun-Sep (mm)")
    return _style(fig, 400, "Actual vs normal monsoon rainfall (bar colour = status)")


def monthly_actual_vs_normal(md, year):
    """Actual vs normal monthly rainfall for ONE district and ONE year."""
    d = md[md["Year"] == year].sort_values("Month")
    fig = go.Figure()
    fig.add_bar(x=d["Month_Name"], y=d["Rain_mm"], name=f"Actual {year}", marker_color="#2e7d32")
    fig.add_scatter(x=d["Month_Name"], y=d["Normal_mm"], mode="lines+markers", name="Normal",
                    line=dict(color="black", dash="dash"))
    fig.update_yaxes(title="mm")
    return _style(fig, 380, f"Monthly rainfall {year} vs normal")


# ------------------------------------------------------------------ drought monitoring
def departure_bars(mon_d):
    fig = px.bar(mon_d, x="Year", y="Departure_pct", color="Status", color_discrete_map=STATUS_COLORS,
                 category_orders={"Status": STATUS_ORDER}, labels={"Departure_pct": "Departure from normal (%)"})
    fig.add_hline(y=-20, line_dash="dot", line_color="#f9a825", annotation_text="-20 %")
    fig.add_hline(y=-60, line_dash="dot", line_color="#c62828", annotation_text="-60 %")
    fig.update_xaxes(type="category")
    return _style(fig, 400, "Monsoon rainfall departure (%)")


def departure_heatmap(mon):
    pv = mon.pivot(index="District", columns="Year", values="Departure_pct").reindex(DISTRICTS)
    fig = px.imshow(pv, text_auto=".0f", aspect="auto", color_continuous_scale="RdYlGn",
                    color_continuous_midpoint=0, zmin=-70, zmax=70, labels=dict(color="Departure %", x="", y=""))
    fig.update_xaxes(type="category")
    return _style(fig, 340, "Monsoon departure (%) - all districts")


def status_donut(counts):
    """counts: Series indexed by status label."""
    c = counts.reindex(STATUS_ORDER).fillna(0).reset_index()
    c.columns = ["Status", "Count"]
    fig = px.pie(c, names="Status", values="Count", hole=0.55, color="Status", color_discrete_map=STATUS_COLORS)
    return _style(fig, 340, "Status of monsoon seasons")


def dry_spell_bars(mon, watch, severe):
    fig = px.bar(mon, x="Year", y="Longest_Dry_Spell_days", color="District", barmode="group",
                 color_discrete_map=DISTRICT_COLORS, labels={"Longest_Dry_Spell_days": "Longest dry spell (days)"})
    fig.add_hline(y=watch, line_dash="dot", line_color="#f9a825", annotation_text=f"watch {watch} d")
    fig.add_hline(y=severe, line_dash="dot", line_color="#c62828", annotation_text=f"severe {severe} d")
    fig.update_xaxes(type="category")
    return _style(fig, 400, "Longest dry spell inside the monsoon (days with < 2.5 mm)")


def risk_heatmap(mon):
    pv = mon.pivot(index="District", columns="Year", values="Risk_Points").reindex(DISTRICTS)
    fig = px.imshow(pv, text_auto=".0f", aspect="auto", color_continuous_scale="YlOrRd", zmin=0, zmax=4,
                    labels=dict(color="Risk points", x="", y=""))
    fig.update_xaxes(type="category")
    return _style(fig, 340, "Rule-based risk points (0 low ... 4 high)")


def risk_gauge(points):
    level = "High" if points >= 3 else ("Moderate" if points >= 1 else "Low")
    fig = go.Figure(go.Indicator(mode="gauge+number", value=points,
                                 number={"suffix": f"  ({level})"},
                                 gauge={"axis": {"range": [0, 4]}, "bar": {"color": RISK_COLORS[level]},
                                        "steps": [{"range": [0, 1], "color": "#c8e6c9"},
                                                  {"range": [1, 3], "color": "#fff9c4"},
                                                  {"range": [3, 4], "color": "#ffcdd2"}]}))
    return _style(fig, 260)


# ------------------------------------------------------------------ data visualisation
def category_distribution(df, percent=True):
    ct = pd.crosstab(df["District"], df["Rain_Category"]).reindex(columns=CATEGORY_ORDER, fill_value=0)
    ct = ct.drop(columns=CATEGORY_ORDER[0])                       # wet days only (no-rain days dominate)
    if percent:
        ct = ct.div(pd.crosstab(df["District"], df["Rain_Category"]).sum(axis=1), axis=0) * 100
    long = ct.reset_index().melt("District", var_name="Category", value_name="Value")
    fig = px.bar(long, x="District", y="Value", color="Category", category_orders={"Category": CATEGORY_ORDER[1:]},
                 color_discrete_sequence=px.colors.sequential.YlGn[2:], 
                 labels={"Value": "% of all days" if percent else "Number of days"})
    return _style(fig, 420, "Rainfall-intensity categories (IMD daily classes; no-rain days omitted)")


def rainy_day_box(df):
    d = df[df["Rainy_Day"]]
    fig = px.box(d, x="District", y=RAIN, color="District", log_y=True, color_discrete_map=DISTRICT_COLORS,
                 labels={RAIN: "mm on rainy days (log scale)"})
    fig.update_layout(showlegend=False)
    return _style(fig, 400, "Distribution of rainy-day rainfall (>= 2.5 mm)")


def monthly_box(df):
    mt = df.groupby(["District", "Year", "Month"])[RAIN].sum().reset_index()
    mt["Month"] = mt["Month"].map(lambda m: MONTH_NAMES[m - 1])
    fig = px.box(mt, x="Month", y=RAIN, color="District", color_discrete_map=DISTRICT_COLORS,
                 category_orders={"Month": MONTH_NAMES}, labels={RAIN: "Monthly rainfall (mm)"})
    return _style(fig, 420, "Year-to-year spread of monthly rainfall")
