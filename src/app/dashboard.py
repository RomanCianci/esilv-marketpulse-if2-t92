import pandas as pd
import plotly.express as px
from dash import Dash, Input, Output, dcc, html

from src.analytics.metrics import (
    base_100,
    cumulative_performance,
    daily_returns,
    relative_performance,
)
from src.data.provider import get_prices

BENCHMARK = "^NDX"
COLORS = {"PLTR": "#2a78d6", "DDOG": "#eb6834", "^NDX": "#4a3aa7"}
PERIODS = [
    {"label": "1 month", "value": 1},
    {"label": "3 months", "value": 3},
    {"label": "6 months", "value": 6},
    {"label": "12 months", "value": 12},
]


def select_period(prices, months):
    # go back from the last available date, not from today
    start = prices.index[-1] - pd.DateOffset(months=months)
    return prices.loc[prices.index >= start]


def line_chart(data, title, unit):
    fig = px.line(data, title=title, color_discrete_map=COLORS)
    fig.update_layout(
        template="plotly_white",
        hovermode="x unified",
        xaxis_title=None,
        yaxis_title=unit,
        legend_title=None,
    )
    fig.update_traces(hovertemplate="%{y:.2f}")
    return fig


def returns_chart(returns):
    # one row per instrument, because three overlaid series are unreadable
    fig = px.bar(
        returns,
        title="Daily returns (%)",
        facet_row="variable",
        color_discrete_map=COLORS,
        height=550,
    )
    fig.update_layout(template="plotly_white", showlegend=False)
    fig.update_xaxes(title=None)
    fig.update_yaxes(title=None)
    fig.update_traces(hovertemplate="%{x|%Y-%m-%d}: %{y:.2f}%")
    # keep only the ticker in the row labels ("variable=PLTR" -> "PLTR")
    fig.for_each_annotation(lambda a: a.update(text=a.text.split("=")[-1]))
    return fig


def summary_table(performance, gaps):
    header = ["Instrument", "Cumulative performance", f"Gap vs {BENCHMARK}"]
    rows = []
    for ticker in performance.columns:
        gap = "benchmark"
        if ticker != BENCHMARK:
            gap = f"{gaps[ticker].iloc[-1]:+.2f} pp"
        rows.append([ticker, f"{performance[ticker].iloc[-1]:+.2f}%", gap])

    return html.Table(
        [
            html.Thead(html.Tr([html.Th(text) for text in header])),
            html.Tbody([html.Tr([html.Td(text) for text in row]) for row in rows]),
        ]
    )


def build_content(prices, months):
    if prices.empty:
        return html.P("Data error: no common observations.")
    selected = select_period(prices, months)
    if len(selected) < 2:
        return html.P("Data error: not enough observations for this period.")

    # the metrics are decimals: x100 gives % (or percentage points for the gaps)
    returns = daily_returns(selected) * 100
    performance = cumulative_performance(selected) * 100
    gaps = relative_performance(selected, BENCHMARK) * 100

    first, last = selected.index[0], selected.index[-1]
    dropped = prices.attrs.get("dropped_dates", 0)
    note = ""
    if dropped:
        note = f" | Incomplete dates removed from full download: {dropped}"
    if first > last - pd.DateOffset(months=months) + pd.Timedelta(days=7):
        note += " | Shorter history available. Results use the dates shown."
    return [
        html.P(
            f"Source: Yahoo Finance | Frequency: daily close | "
            f"Period: {first:%Y-%m-%d} to {last:%Y-%m-%d} | "
            f"{len(selected)} common observations{note}"
        ),
        summary_table(performance, gaps),
        dcc.Graph(figure=line_chart(base_100(selected), "Base 100", "Base 100")),
        dcc.Graph(
            figure=line_chart(
                gaps, f"Performance gap vs {BENCHMARK}", "Percentage points"
            )
        ),
        dcc.Graph(figure=returns_chart(returns)),
    ]


def create_app():
    app = Dash(__name__, title="MarketPulse")
    page_style = {
        "fontFamily": "Arial, sans-serif",
        "maxWidth": "1000px",
        "margin": "auto",
        "padding": "24px",
    }
    title = html.H1("MarketPulse · Palantir and Datadog vs NASDAQ-100")

    # any failure (network, Yahoo, invalid data) must be shown, not hidden
    try:
        prices = get_prices()
    except Exception as error:
        app.logger.exception("Could not load prices")
        message = f"Data error: {error} (check the connection and restart the app)"
        app.layout = html.Div(
            [title, html.P(message, style={"color": "#b00020"})], style=page_style
        )
        return app

    app.layout = html.Div(
        [
            title,
            dcc.RadioItems(id="period", options=PERIODS, value=12, inline=True),
            html.Div(id="content"),
        ],
        style=page_style,
    )

    @app.callback(Output("content", "children"), Input("period", "value"))
    def update_content(months):
        return build_content(prices, months)

    return app


if __name__ == "__main__":
    create_app().run()
