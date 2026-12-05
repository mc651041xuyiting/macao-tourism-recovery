"""Interactive companion to the Macao tourism recovery notebook."""

from calendar import month_abbr
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
from dash import Dash, Input, Output, callback, dcc, html


ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / "tables"
annual = pd.read_csv(TABLES / "14_annual_recovery_both_benchmarks.csv")
endpoint = pd.read_csv(TABLES / "12_endpoint_2025_vs_2019_annual.csv").set_index("metric")
profiles = pd.read_csv(TABLES / "05_equal_year_monthly_share_profiles.csv")
correlations = pd.read_csv(TABLES / "15_arrivals_occupancy_three_periods.csv").set_index("period")
monthly = pd.read_csv(ROOT / "data" / "monthly_panel_independent.csv")

METRICS = {
    "arrivals": ("Total arrivals", "#173b61"),
    "same_day": ("Same-day visits", "#a34c25"),
    "overnight": ("Overnight visits", "#08766e"),
    "guests": ("Hotel guest registrations", "#705097"),
}
BENCHMARKS = {
    "index_2019": "2019",
    "index_2017_2019_mean": "2017–2019 annual average",
}
PERIODS = {
    "baseline": ("2017–2019 · Pre-pandemic", 2017, 2019),
    "disruption": ("2020–2022 · Disruption", 2020, 2022),
    "recovery": ("2023–2025 · Recovery", 2023, 2025),
}
MONTHS = list(month_abbr)[1:]
GRAPH_CONFIG = {"displayModeBar": False, "responsive": True}


def styled(figure, **layout):
    figure.update_layout(
        template="plotly_white",
        font={"family": "Arial, sans-serif", "color": "#233447", "size": 13},
        margin={"l": 62, "r": 24, "t": 25, "b": 53},
        height=390,
        legend={"orientation": "h", "y": 1.04, "yanchor": "bottom"},
        **layout,
    )
    figure.update_yaxes(gridcolor="#e3e9ed", zeroline=False)
    return figure


def recovery_figure(baseline):
    fig = go.Figure()
    for metric, (label, color) in METRICS.items():
        rows = annual[annual.metric.eq(metric)].sort_values("year")
        fig.add_scatter(
            x=rows.year, y=rows[baseline], name=label, mode="lines+markers",
            line={"color": color, "width": 2.5},
            hovertemplate="%{x} · index %{y:.1f}<extra>%{fullData.name}</extra>",
        )
    fig.add_hline(y=100, line_dash="dot", line_color="#657385")
    fig.update_xaxes(tickvals=[2023, 2024, 2025], title="Year")
    fig.update_yaxes(title=f"Recovery index · {BENCHMARKS[baseline]} = 100")
    return styled(fig)


def waterfall_figure():
    keys = ["same_day", "overnight", "arrivals"]
    changes = [float(endpoint.loc[key, "absolute_change"]) / 1_000_000 for key in keys]
    fig = go.Figure(go.Waterfall(
        x=["Same-day visits", "Overnight visits", "Net change"],
        y=[*changes[:2], 0],
        measure=["relative", "relative", "total"],
        text=[f"{change:+.2f}M" for change in changes],
        textposition="outside",
        increasing={"marker": {"color": "#08766e"}},
        decreasing={"marker": {"color": "#a34c25"}},
        totals={"marker": {"color": "#173b61"}},
        connector={"line": {"color": "#657385", "dash": "dot"}},
        hoverinfo="skip",
    ))
    fig.update_yaxes(title="Change in millions of visits", range=[0, 3.35])
    return styled(fig)


def seasonal_figure(metric):
    fig = go.Figure()
    column = f"{metric}_share_pct"
    for period, label, color in [
        ("baseline", "2017–2019", "#173b61"),
        ("recovery", "2023–2025", "#a34c25"),
    ]:
        rows = profiles[profiles.period.eq(period)].sort_values("month")
        fig.add_scatter(
            x=MONTHS, y=rows[column], name=label, mode="lines+markers",
            line={"color": color, "width": 2.5},
            hovertemplate="%{x} · %{y:.2f}% of annual count<extra>%{fullData.name}</extra>",
        )
    fig.add_hline(y=100 / 12, line_dash="dot", line_color="#657385")
    fig.update_xaxes(title="Calendar month", categoryorder="array", categoryarray=MONTHS)
    fig.update_yaxes(title="Share of annual count (%)", range=[0, 12])
    return styled(fig)


def occupancy_figure(period):
    _, first, last = PERIODS[period]
    rows = monthly[monthly.year.between(first, last)].sort_values(["year", "month"])
    dates = [f"{month_abbr[int(m)]} {y}" for y, m in zip(rows.year, rows.month)]
    fig = go.Figure(go.Scatter(
        x=rows.arrivals / 1_000_000, y=rows.occupancy_pct,
        mode="markers", text=dates,
        marker={"color": "#08766e", "size": 9, "opacity": 0.8},
        hovertemplate="%{text}<br>%{x:.2f}M arrivals<br>%{y:.1f}% occupied<extra></extra>",
    ))
    fig.update_xaxes(title="Monthly arrivals (millions)", range=[0, monthly.arrivals.max() / 950_000])
    fig.update_yaxes(title="Room occupancy (%)", range=[0, 100])
    return styled(fig)


def selector(component_id, label, options, initial):
    return html.Div([
        html.Label(label, htmlFor=component_id),
        dcc.Dropdown(
            id=component_id, options=[{"value": key, "label": value} for key, value in options.items()],
            value=initial, clearable=False, searchable=False,
        ),
    ], className="control")


def graph(component_id, figure):
    return dcc.Graph(id=component_id, figure=figure, config=GRAPH_CONFIG)


def stats(period):
    row = correlations.loc[period]
    return [
        html.Div([html.Strong(value), html.Span(label)], className="stat")
        for value, label in [
            (f"{row.pearson:.2f}", "Pearson r"),
            (f"{row.spearman:.2f}", "Spearman ρ"),
            (str(int(row.n)), "Monthly observations"),
        ]
    ]


app = Dash(__name__, title="Macao Tourism Recovery | Team 05")
app.layout = html.Main([
    html.Header([
        html.P("CISC7204 · Class D · Team 05", className="eyebrow"),
        html.H1("Macao tourism recovery"),
        html.P("Explore visitor arrivals and hotel activity from 2017 to 2025."),
    ], className="hero"),
    dcc.Tabs([
        dcc.Tab(label="RQ1 · Recovery", children=[
            html.Section([
                html.H2("How far did tourism and hotels recover?"),
                selector("benchmark", "Recovery benchmark", BENCHMARKS, "index_2019"),
                graph("recovery", recovery_figure("index_2019")),
                html.P("The dotted line marks the selected benchmark. Indices use annual totals.",
                       className="note"),
            ], className="panel"),
            html.Section([
                html.H2("Which visits drove the change in arrivals?"),
                html.P("Fixed comparison of 2025 with 2019."),
                graph("waterfall", waterfall_figure()),
                html.P("Higher same-day arrivals offset the shortfall in overnight arrivals.",
                       className="note"),
            ], className="panel"),
        ]),
        dcc.Tab(label="RQ2 · Seasonality", children=[
            html.Section([
                html.H2("Did the seasonal pattern change?"),
                selector("visitor-type", "Measure", {
                    key: METRICS[key][0] for key in ("arrivals", "same_day", "overnight")
                }, "arrivals"),
                graph("seasonality", seasonal_figure("arrivals")),
                html.P(
                    "Each month is shown as a share of its year’s total, with each year weighted equally. "
                    "The dotted line marks an even monthly share of 8.33%.",
                    className="note",
                ),
            ], className="panel"),
        ]),
        dcc.Tab(label="RQ3 · Co-movement", children=[
            html.Section([
                html.H2("How did arrivals and room occupancy move together?"),
                selector("period", "Study period", {key: item[0] for key, item in PERIODS.items()}, "recovery"),
                html.Div(stats("recovery"), id="correlations", className="stats", role="status"),
                graph("occupancy", occupancy_figure("recovery")),
                html.P(
                    "Each point is one month. Correlations describe association. "
                    "The exclusion of rooms used for medical observation affects comparability "
                    "during the disruption period.",
                    className="note",
                ),
            ], className="panel"),
        ]),
    ], className="tabs"),
    html.Footer("Source · Macao DSEC tourism and hotel statistics, prepared in the Team 05 notebook."),
])


@callback(Output("recovery", "figure"), Input("benchmark", "value"))
def update_recovery(baseline):
    return recovery_figure(baseline)


@callback(Output("seasonality", "figure"), Input("visitor-type", "value"))
def update_seasonality(metric):
    return seasonal_figure(metric)


@callback(Output("occupancy", "figure"), Output("correlations", "children"), Input("period", "value"))
def update_occupancy(period):
    return occupancy_figure(period), stats(period)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8050, debug=False)
