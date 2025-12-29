"""
HDB Resale Price Explorer Dashboard
An interactive data exploration tool for Singapore HDB resale transactions (1990-2025)
"""

import dash
from dash import dcc, html, Input, Output, State, callback
import dash_bootstrap_components as dbc
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
from pathlib import Path

# Load data from CSV (exported from DuckDB)
DATA_PATH = Path(__file__).parent / "hdb_resale_combined.csv"
df = pd.read_csv(DATA_PATH, parse_dates=["month"])
df["year"] = df["month"].dt.year
df["remaining_lease_years"] = df["remaining_lease_months"] / 12

# Get unique values for filters
towns = sorted(df["town"].unique())
flat_types = sorted(df["flat_type"].unique())
years = sorted(df["year"].unique())

# Initialize Dash app with Bootstrap theme
app = dash.Dash(
    __name__,
    external_stylesheets=[dbc.themes.CYBORG, dbc.icons.FONT_AWESOME],
    meta_tags=[{"name": "viewport", "content": "width=device-width, initial-scale=1"}],
)
app.title = "🏠 HDB Resale Explorer"

# Expose server for Gunicorn (production)
server = app.server

# Custom CSS
app.index_string = """
<!DOCTYPE html>
<html>
    <head>
        {%metas%}
        <title>{%title%}</title>
        {%favicon%}
        {%css%}
        <style>
            body {
                background-color: #0a0a0a !important;
            }
            .card-kpi {
                background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
                border: 1px solid #0f3460;
                border-radius: 15px;
                padding: 20px;
                text-align: center;
                transition: transform 0.3s ease;
            }
            .card-kpi:hover {
                transform: translateY(-5px);
                box-shadow: 0 10px 30px rgba(0,0,0,0.3);
            }
            .kpi-value {
                font-size: 2.5rem;
                font-weight: bold;
                background: linear-gradient(90deg, #00d2ff, #3a7bd5);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
            }
            .kpi-label {
                color: #ccd6f6;
                font-size: 0.9rem;
                text-transform: uppercase;
                letter-spacing: 1px;
            }
            .filter-card {
                background: rgba(26, 26, 46, 0.8);
                border-radius: 15px;
                padding: 20px;
                margin-bottom: 20px;
            }
            .chart-card {
                background: rgba(26, 26, 46, 0.6);
                border-radius: 15px;
                padding: 15px;
                margin-bottom: 20px;
            }
            .nav-tabs .nav-link {
                color: #ccd6f6;
            }
            .nav-tabs .nav-link.active {
                background: linear-gradient(90deg, #00d2ff, #3a7bd5);
                color: white;
                border: none;
            }
            
            /* ===== SLIDER FIXES ===== */
            .rc-slider-mark-text {
                color: #ffffff !important;
                font-size: 12px !important;
                font-weight: 500 !important;
            }
            .rc-slider-mark-text-active {
                color: #00d2ff !important;
            }
            .rc-slider-tooltip-inner {
                background-color: #3a7bd5 !important;
                color: #ffffff !important;
                font-weight: bold !important;
            }
            .rc-slider-track {
                background-color: #3a7bd5 !important;
                height: 6px !important;
            }
            .rc-slider-handle {
                border-color: #00d2ff !important;
                background-color: #00d2ff !important;
                width: 16px !important;
                height: 16px !important;
                margin-top: -5px !important;
            }
            .rc-slider-rail {
                background-color: #2a2a4a !important;
                height: 6px !important;
            }
            .rc-slider-dot {
                background-color: #2a2a4a !important;
                border-color: #3a7bd5 !important;
            }
            
            /* ===== DROPDOWN FIXES ===== */
            .Select-control {
                background-color: #16213e !important;
                border-color: #3a7bd5 !important;
                color: #ffffff !important;
            }
            .Select-value-label {
                color: #ffffff !important;
            }
            .Select-input input {
                color: #ffffff !important;
            }
            .Select-placeholder {
                color: #ccd6f6 !important;
            }
            .Select-menu-outer {
                background-color: #16213e !important;
                border-color: #3a7bd5 !important;
            }
            .Select-option {
                background-color: #16213e !important;
                color: #ffffff !important;
            }
            .Select-option:hover,
            .Select-option.is-focused {
                background-color: #3a7bd5 !important;
                color: #ffffff !important;
            }
            .Select-arrow {
                border-color: #ffffff transparent transparent !important;
            }
            .Select-clear {
                color: #ffffff !important;
            }
            .has-value.Select--single > .Select-control .Select-value .Select-value-label,
            .has-value.is-pseudo-focused.Select--single > .Select-control .Select-value .Select-value-label {
                color: #ffffff !important;
            }
            
            /* ===== LABEL FIXES ===== */
            .text-light {
                color: #ffffff !important;
            }
            label {
                color: #ffffff !important;
                font-weight: 500 !important;
            }
        </style>
    </head>
    <body>
        {%app_entry%}
        <footer>
            {%config%}
            {%scripts%}
            {%renderer%}
        </footer>
    </body>
</html>
"""

# Header
header = dbc.Container(
    [
        dbc.Row(
            [
                dbc.Col(
                    [
                        html.H1(
                            [
                                html.I(className="fas fa-home me-3"),
                                "Singapore HDB Resale Explorer",
                            ],
                            className="text-center my-4",
                            style={"color": "#00d2ff"},
                        ),
                        html.P(
                            "Explore 35 years of HDB resale transactions (1990-2025) • 967,969 records",
                            className="text-center text-muted mb-4",
                        ),
                    ]
                )
            ]
        )
    ],
    fluid=True,
)


# KPI Cards
def create_kpi_card(value, label, icon, color="#00d2ff"):
    return dbc.Col(
        [
            html.Div(
                [
                    html.I(className=f"fas {icon} fa-2x mb-2", style={"color": color}),
                    html.Div(value, className="kpi-value"),
                    html.Div(label, className="kpi-label"),
                ],
                className="card-kpi",
            )
        ],
        md=3,
        sm=6,
        className="mb-3",
    )


# Filters
filters = dbc.Container(
    [
        html.Div(
            [
                dbc.Row(
                    [
                        dbc.Col(
                            [
                                html.Label("🏘️ Town", className="text-light mb-2"),
                                dcc.Dropdown(
                                    id="town-filter",
                                    options=[{"label": "All Towns", "value": "ALL"}]
                                    + [{"label": t, "value": t} for t in towns],
                                    value="ALL",
                                    className="mb-3 dash-dropdown",
                                ),
                            ],
                            md=3,
                        ),
                        dbc.Col(
                            [
                                html.Label("🏢 Flat Type", className="text-light mb-2"),
                                dcc.Dropdown(
                                    id="flat-type-filter",
                                    options=[{"label": "All Types", "value": "ALL"}]
                                    + [{"label": t, "value": t} for t in flat_types],
                                    value="ALL",
                                    className="mb-3 dash-dropdown",
                                ),
                            ],
                            md=3,
                        ),
                        dbc.Col(
                            [
                                html.Label(
                                    "📅 Year Range", className="text-light mb-2"
                                ),
                                dcc.RangeSlider(
                                    id="year-slider",
                                    min=min(years),
                                    max=max(years),
                                    value=[2015, max(years)],
                                    marks={
                                        y: str(y)
                                        for y in range(min(years), max(years) + 1, 5)
                                    },
                                    tooltip={
                                        "placement": "bottom",
                                        "always_visible": True,
                                    },
                                ),
                            ],
                            md=6,
                        ),
                    ]
                ),
                dbc.Row(
                    [
                        dbc.Col(
                            [
                                html.Label(
                                    "💰 Price Range ($)", className="text-light mb-2"
                                ),
                                dcc.RangeSlider(
                                    id="price-slider",
                                    min=0,
                                    max=1800000,
                                    value=[0, 1800000],
                                    marks={
                                        i: f"${i//1000}K"
                                        for i in range(0, 1800001, 300000)
                                    },
                                    tooltip={
                                        "placement": "bottom",
                                        "always_visible": True,
                                    },
                                ),
                            ],
                            md=6,
                        ),
                        dbc.Col(
                            [
                                html.Label(
                                    "⏳ Remaining Lease (Years)",
                                    className="text-light mb-2",
                                ),
                                dcc.RangeSlider(
                                    id="lease-slider",
                                    min=30,
                                    max=99,
                                    value=[30, 99],
                                    marks={i: str(i) for i in range(30, 100, 10)},
                                    tooltip={
                                        "placement": "bottom",
                                        "always_visible": True,
                                    },
                                ),
                            ],
                            md=6,
                        ),
                    ]
                ),
            ],
            className="filter-card",
        )
    ],
    fluid=True,
)

# Tabs for different views
tabs = dbc.Tabs(
    [
        dbc.Tab(
            label="📊 Overview", tab_id="overview", label_style={"font-weight": "bold"}
        ),
        dbc.Tab(
            label="🗺️ Town Analysis", tab_id="towns", label_style={"font-weight": "bold"}
        ),
        dbc.Tab(
            label="📈 Price Trends",
            tab_id="trends",
            label_style={"font-weight": "bold"},
        ),
        dbc.Tab(
            label="⏳ Lease Analysis",
            tab_id="lease",
            label_style={"font-weight": "bold"},
        ),
        dbc.Tab(
            label="🔍 Deep Dive", tab_id="deep", label_style={"font-weight": "bold"}
        ),
    ],
    id="tabs",
    active_tab="overview",
    className="mb-4",
)

# Main layout
app.layout = dbc.Container(
    [
        header,
        # KPI Row
        dbc.Row(id="kpi-row", className="mb-4"),
        filters,
        tabs,
        # Content area
        html.Div(id="tab-content"),
        # Footer
        html.Footer(
            [
                html.Hr(style={"border-color": "#0f3460"}),
                html.P(
                    [
                        "Built with ❤️ using Plotly Dash • Data: HDB Resale Transactions 1990-2025 • ",
                        html.A(
                            "Source: data.gov.sg",
                            href="https://data.gov.sg",
                            target="_blank",
                            style={"color": "#00d2ff"},
                        ),
                    ],
                    className="text-center text-muted",
                ),
            ],
            className="mt-5",
        ),
    ],
    fluid=True,
    style={"backgroundColor": "#0a0a0a", "minHeight": "100vh", "padding": "20px"},
)


# Callbacks
@callback(
    [Output("kpi-row", "children"), Output("tab-content", "children")],
    [
        Input("town-filter", "value"),
        Input("flat-type-filter", "value"),
        Input("year-slider", "value"),
        Input("price-slider", "value"),
        Input("lease-slider", "value"),
        Input("tabs", "active_tab"),
    ],
)
def update_dashboard(town, flat_type, year_range, price_range, lease_range, active_tab):
    # Filter data
    filtered = df.copy()

    if town != "ALL":
        filtered = filtered[filtered["town"] == town]
    if flat_type != "ALL":
        filtered = filtered[filtered["flat_type"] == flat_type]

    filtered = filtered[
        (filtered["year"] >= year_range[0])
        & (filtered["year"] <= year_range[1])
        & (filtered["resale_price"] >= price_range[0])
        & (filtered["resale_price"] <= price_range[1])
        & (filtered["remaining_lease_years"] >= lease_range[0])
        & (filtered["remaining_lease_years"] <= lease_range[1])
    ]

    # Calculate KPIs
    total_transactions = len(filtered)
    avg_price = filtered["resale_price"].mean() if len(filtered) > 0 else 0
    avg_psm = filtered["price_per_sqm"].mean() if len(filtered) > 0 else 0
    million_count = len(filtered[filtered["resale_price"] >= 1000000])

    kpis = [
        create_kpi_card(
            f"{total_transactions:,}", "Transactions", "fa-chart-bar", "#00d2ff"
        ),
        create_kpi_card(f"${avg_price:,.0f}", "Avg Price", "fa-dollar-sign", "#00ff87"),
        create_kpi_card(
            f"${avg_psm:,.0f}", "Avg $/sqm", "fa-ruler-combined", "#ff6b6b"
        ),
        create_kpi_card(f"{million_count:,}", "Million $ Flats", "fa-gem", "#ffd93d"),
    ]

    # Generate content based on active tab
    if active_tab == "overview":
        content = create_overview_tab(filtered)
    elif active_tab == "towns":
        content = create_towns_tab(filtered)
    elif active_tab == "trends":
        content = create_trends_tab(filtered)
    elif active_tab == "lease":
        content = create_lease_tab(filtered)
    elif active_tab == "deep":
        content = create_deep_tab(filtered)
    else:
        content = html.Div("Select a tab")

    return kpis, content


def create_overview_tab(filtered):
    """Overview dashboard with key charts"""

    # Price distribution
    fig_dist = px.histogram(
        filtered,
        x="resale_price",
        nbins=50,
        title="💰 Price Distribution",
        labels={"resale_price": "Resale Price ($)", "count": "Transactions"},
        color_discrete_sequence=["#00d2ff"],
    )
    fig_dist.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#8892b0",
    )

    # Top towns by volume
    town_volume = filtered.groupby("town").size().reset_index(name="count")
    town_volume = town_volume.nlargest(10, "count")

    fig_towns = px.bar(
        town_volume,
        x="count",
        y="town",
        orientation="h",
        title="🏘️ Top 10 Towns by Volume",
        labels={"count": "Transactions", "town": "Town"},
        color="count",
        color_continuous_scale="Viridis",
    )
    fig_towns.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#8892b0",
        yaxis={"categoryorder": "total ascending"},
        showlegend=False,
    )

    # Flat type breakdown
    flat_breakdown = filtered.groupby("flat_type").size().reset_index(name="count")

    fig_flat = px.pie(
        flat_breakdown,
        values="count",
        names="flat_type",
        title="🏢 Flat Type Distribution",
        hole=0.4,
        color_discrete_sequence=px.colors.sequential.Plasma,
    )
    fig_flat.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#8892b0",
    )

    # Monthly trend
    monthly = (
        filtered.groupby(filtered["month"].dt.to_period("M"))
        .agg({"resale_price": "mean", "price_per_sqm": "mean"})
        .reset_index()
    )
    monthly["month"] = monthly["month"].astype(str)

    fig_trend = px.line(
        monthly,
        x="month",
        y="resale_price",
        title="📈 Average Price Over Time",
        labels={"month": "Month", "resale_price": "Avg Price ($)"},
    )
    fig_trend.update_traces(line_color="#00d2ff", line_width=2)
    fig_trend.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#8892b0",
        xaxis={"tickangle": 45, "nticks": 20},
    )

    return dbc.Row(
        [
            dbc.Col(
                [html.Div([dcc.Graph(figure=fig_dist)], className="chart-card")], md=6
            ),
            dbc.Col(
                [html.Div([dcc.Graph(figure=fig_towns)], className="chart-card")], md=6
            ),
            dbc.Col(
                [html.Div([dcc.Graph(figure=fig_flat)], className="chart-card")], md=6
            ),
            dbc.Col(
                [html.Div([dcc.Graph(figure=fig_trend)], className="chart-card")], md=6
            ),
        ]
    )


def create_towns_tab(filtered):
    """Town comparison analysis"""

    # Town statistics
    town_stats = (
        filtered.groupby("town")
        .agg(
            {
                "resale_price": ["mean", "median", "min", "max", "count"],
                "price_per_sqm": "mean",
                "remaining_lease_years": "mean",
            }
        )
        .reset_index()
    )
    town_stats.columns = [
        "town",
        "avg_price",
        "median_price",
        "min_price",
        "max_price",
        "transactions",
        "avg_psm",
        "avg_lease",
    ]

    # Bar chart - avg price by town
    fig_price = px.bar(
        town_stats.nlargest(15, "avg_psm"),
        x="town",
        y="avg_psm",
        title="💎 Average Price per SQM by Town",
        labels={"avg_psm": "Avg $/sqm", "town": "Town"},
        color="avg_psm",
        color_continuous_scale="RdYlGn",
    )
    fig_price.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#8892b0",
        xaxis_tickangle=45,
    )

    # Scatter: transactions vs price
    fig_scatter = px.scatter(
        town_stats,
        x="transactions",
        y="avg_price",
        size="avg_psm",
        color="avg_lease",
        hover_name="town",
        title="🎯 Town Comparison: Volume vs Price",
        labels={
            "transactions": "Total Transactions",
            "avg_price": "Avg Price ($)",
            "avg_psm": "Avg $/sqm",
            "avg_lease": "Avg Lease (years)",
        },
        color_continuous_scale="Viridis",
    )
    fig_scatter.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#8892b0",
    )

    # Box plot by town
    top_towns = town_stats.nlargest(10, "transactions")["town"].tolist()
    filtered_top = filtered[filtered["town"].isin(top_towns)]

    fig_box = px.box(
        filtered_top,
        x="town",
        y="resale_price",
        title="📊 Price Distribution by Top Towns",
        labels={"resale_price": "Resale Price ($)", "town": "Town"},
        color="town",
    )
    fig_box.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#8892b0",
        showlegend=False,
        xaxis_tickangle=45,
    )

    # Heatmap: town vs flat type
    heatmap_data = (
        filtered.groupby(["town", "flat_type"])["price_per_sqm"].mean().reset_index()
    )
    heatmap_pivot = heatmap_data.pivot(
        index="town", columns="flat_type", values="price_per_sqm"
    )

    fig_heat = px.imshow(
        heatmap_pivot,
        title="🔥 Price per SQM: Town vs Flat Type",
        labels={"x": "Flat Type", "y": "Town", "color": "$/sqm"},
        color_continuous_scale="YlOrRd",
        aspect="auto",
    )
    fig_heat.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#8892b0",
        height=600,
    )

    return dbc.Row(
        [
            dbc.Col(
                [html.Div([dcc.Graph(figure=fig_price)], className="chart-card")], md=6
            ),
            dbc.Col(
                [html.Div([dcc.Graph(figure=fig_scatter)], className="chart-card")],
                md=6,
            ),
            dbc.Col(
                [html.Div([dcc.Graph(figure=fig_box)], className="chart-card")], md=6
            ),
            dbc.Col(
                [html.Div([dcc.Graph(figure=fig_heat)], className="chart-card")], md=6
            ),
        ]
    )


def create_trends_tab(filtered):
    """Price trends analysis"""

    # Yearly trend
    yearly = (
        filtered.groupby("year")
        .agg({"resale_price": "mean", "price_per_sqm": "mean", "month": "count"})
        .reset_index()
    )
    yearly.columns = ["year", "avg_price", "avg_psm", "transactions"]

    fig_yearly = make_subplots(specs=[[{"secondary_y": True}]])

    fig_yearly.add_trace(
        go.Scatter(
            x=yearly["year"],
            y=yearly["avg_price"],
            mode="lines+markers",
            name="Avg Price",
            line=dict(color="#00d2ff", width=3),
        ),
        secondary_y=False,
    )
    fig_yearly.add_trace(
        go.Bar(
            x=yearly["year"],
            y=yearly["transactions"],
            name="Transactions",
            opacity=0.3,
            marker_color="#ff6b6b",
        ),
        secondary_y=True,
    )

    fig_yearly.update_layout(
        title="📈 Yearly Price Trend with Volume",
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#8892b0",
        legend=dict(orientation="h", yanchor="bottom", y=1.02),
    )
    fig_yearly.update_yaxes(title_text="Avg Price ($)", secondary_y=False)
    fig_yearly.update_yaxes(title_text="Transactions", secondary_y=True)

    # Flat type trends
    flat_yearly = (
        filtered.groupby(["year", "flat_type"])["price_per_sqm"].mean().reset_index()
    )

    fig_flat_trend = px.line(
        flat_yearly,
        x="year",
        y="price_per_sqm",
        color="flat_type",
        title="🏢 Price per SQM Trend by Flat Type",
        labels={"year": "Year", "price_per_sqm": "Avg $/sqm", "flat_type": "Flat Type"},
    )
    fig_flat_trend.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#8892b0",
    )

    # Million dollar trend
    million = filtered[filtered["resale_price"] >= 1000000]
    million_yearly = million.groupby("year").size().reset_index(name="count")

    fig_million = px.bar(
        million_yearly,
        x="year",
        y="count",
        title="💰 Million Dollar HDB Sales by Year",
        labels={"year": "Year", "count": "Number of Sales"},
        color="count",
        color_continuous_scale="YlOrRd",
    )
    fig_million.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#8892b0",
    )

    # Quarterly seasonality
    filtered_q = filtered.copy()
    filtered_q["quarter"] = filtered_q["month"].dt.quarter
    quarterly = (
        filtered_q.groupby("quarter")
        .agg({"resale_price": "mean", "month": "count"})
        .reset_index()
    )
    quarterly.columns = ["quarter", "avg_price", "transactions"]
    quarterly["quarter"] = ["Q1", "Q2", "Q3", "Q4"]

    fig_quarter = px.bar(
        quarterly,
        x="quarter",
        y="transactions",
        title="📅 Quarterly Seasonality",
        labels={"quarter": "Quarter", "transactions": "Transactions"},
        color="avg_price",
        color_continuous_scale="Blues",
    )
    fig_quarter.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#8892b0",
    )

    return dbc.Row(
        [
            dbc.Col(
                [html.Div([dcc.Graph(figure=fig_yearly)], className="chart-card")],
                md=12,
            ),
            dbc.Col(
                [html.Div([dcc.Graph(figure=fig_flat_trend)], className="chart-card")],
                md=6,
            ),
            dbc.Col(
                [html.Div([dcc.Graph(figure=fig_million)], className="chart-card")],
                md=6,
            ),
            dbc.Col(
                [html.Div([dcc.Graph(figure=fig_quarter)], className="chart-card")],
                md=12,
            ),
        ]
    )


def create_lease_tab(filtered):
    """Lease decay analysis"""

    # Lease vs Price scatter
    sample = (
        filtered.sample(min(5000, len(filtered))) if len(filtered) > 5000 else filtered
    )

    fig_scatter = px.scatter(
        sample,
        x="remaining_lease_years",
        y="price_per_sqm",
        color="year",
        hover_data=["town", "flat_type", "resale_price"],
        title="⏳ Remaining Lease vs Price per SQM",
        labels={
            "remaining_lease_years": "Remaining Lease (Years)",
            "price_per_sqm": "Price per SQM ($)",
            "year": "Year",
        },
        color_continuous_scale="Viridis",
        opacity=0.6,
    )
    fig_scatter.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#8892b0",
    )

    # Lease bucket analysis
    filtered_lease = filtered.copy()
    filtered_lease["lease_bucket"] = pd.cut(
        filtered_lease["remaining_lease_years"],
        bins=[0, 40, 50, 60, 70, 80, 99],
        labels=["<40", "40-50", "50-60", "60-70", "70-80", "80+"],
    )

    lease_stats = (
        filtered_lease.groupby("lease_bucket")
        .agg({"price_per_sqm": "mean", "resale_price": "mean", "month": "count"})
        .reset_index()
    )
    lease_stats.columns = ["lease_bucket", "avg_psm", "avg_price", "count"]

    fig_bucket = px.bar(
        lease_stats,
        x="lease_bucket",
        y="avg_psm",
        title="📊 Average $/sqm by Lease Remaining",
        labels={"lease_bucket": "Remaining Lease (Years)", "avg_psm": "Avg $/sqm"},
        color="avg_psm",
        color_continuous_scale="RdYlGn",
        text="count",
    )
    fig_bucket.update_traces(texttemplate="%{text:,}", textposition="outside")
    fig_bucket.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#8892b0",
    )

    # Lease distribution
    fig_dist = px.histogram(
        filtered,
        x="remaining_lease_years",
        nbins=40,
        title="📈 Lease Distribution in Market",
        labels={
            "remaining_lease_years": "Remaining Lease (Years)",
            "count": "Transactions",
        },
        color_discrete_sequence=["#00d2ff"],
    )
    fig_dist.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#8892b0",
    )

    # Town lease comparison
    town_lease = (
        filtered.groupby("town")
        .agg({"remaining_lease_years": "mean", "price_per_sqm": "mean"})
        .reset_index()
    )

    fig_town_lease = px.scatter(
        town_lease,
        x="remaining_lease_years",
        y="price_per_sqm",
        text="town",
        title="🏘️ Towns: Average Lease vs Price",
        labels={
            "remaining_lease_years": "Avg Remaining Lease (Years)",
            "price_per_sqm": "Avg $/sqm",
        },
    )
    fig_town_lease.update_traces(
        textposition="top center", marker=dict(size=12, color="#ff6b6b")
    )
    fig_town_lease.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#8892b0",
    )

    return dbc.Row(
        [
            dbc.Col(
                [html.Div([dcc.Graph(figure=fig_scatter)], className="chart-card")],
                md=6,
            ),
            dbc.Col(
                [html.Div([dcc.Graph(figure=fig_bucket)], className="chart-card")], md=6
            ),
            dbc.Col(
                [html.Div([dcc.Graph(figure=fig_dist)], className="chart-card")], md=6
            ),
            dbc.Col(
                [html.Div([dcc.Graph(figure=fig_town_lease)], className="chart-card")],
                md=6,
            ),
        ]
    )


def create_deep_tab(filtered):
    """Deep dive analysis - for data nerds!"""

    # 3D scatter
    sample = (
        filtered.sample(min(3000, len(filtered))) if len(filtered) > 3000 else filtered
    )

    fig_3d = px.scatter_3d(
        sample,
        x="floor_area_sqm",
        y="remaining_lease_years",
        z="resale_price",
        color="price_per_sqm",
        hover_data=["town", "flat_type"],
        title="🎮 3D View: Floor Area × Lease × Price",
        labels={
            "floor_area_sqm": "Floor Area (sqm)",
            "remaining_lease_years": "Lease (Years)",
            "resale_price": "Price ($)",
            "price_per_sqm": "$/sqm",
        },
        color_continuous_scale="Plasma",
    )
    fig_3d.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        font_color="#8892b0",
        height=600,
    )

    # Correlation heatmap
    numeric_cols = [
        "floor_area_sqm",
        "remaining_lease_years",
        "resale_price",
        "price_per_sqm",
        "lease_commence_date",
    ]
    corr = filtered[numeric_cols].corr()

    fig_corr = px.imshow(
        corr,
        text_auto=".2f",
        title="🔗 Feature Correlations",
        color_continuous_scale="RdBu",
        aspect="auto",
    )
    fig_corr.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#8892b0",
    )

    # Storey range analysis
    storey_stats = (
        filtered.groupby("storey_range")
        .agg({"price_per_sqm": "mean", "month": "count"})
        .reset_index()
    )
    storey_stats.columns = ["storey_range", "avg_psm", "count"]
    storey_stats = storey_stats.sort_values("avg_psm")

    fig_storey = px.bar(
        storey_stats.tail(15),
        x="storey_range",
        y="avg_psm",
        title="🏗️ Price by Storey Range",
        labels={"storey_range": "Storey Range", "avg_psm": "Avg $/sqm"},
        color="avg_psm",
        color_continuous_scale="Blues",
    )
    fig_storey.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#8892b0",
        xaxis_tickangle=45,
    )

    # Flat model analysis
    model_stats = (
        filtered.groupby("flat_model")
        .agg({"price_per_sqm": "mean", "month": "count"})
        .reset_index()
    )
    model_stats.columns = ["flat_model", "avg_psm", "count"]
    model_stats = model_stats[model_stats["count"] >= 100].sort_values(
        "avg_psm", ascending=False
    )

    fig_model = px.bar(
        model_stats.head(15),
        x="flat_model",
        y="avg_psm",
        title="🏠 Price by Flat Model",
        labels={"flat_model": "Flat Model", "avg_psm": "Avg $/sqm"},
        color="count",
        color_continuous_scale="Viridis",
    )
    fig_model.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#8892b0",
        xaxis_tickangle=45,
    )

    # Summary stats table
    summary = html.Div(
        [
            html.H5("📋 Summary Statistics", className="text-light mb-3"),
            dbc.Table(
                [
                    html.Thead(html.Tr([html.Th("Metric"), html.Th("Value")])),
                    html.Tbody(
                        [
                            html.Tr(
                                [
                                    html.Td("Total Transactions"),
                                    html.Td(f"{len(filtered):,}"),
                                ]
                            ),
                            html.Tr(
                                [
                                    html.Td("Average Price"),
                                    html.Td(f"${filtered['resale_price'].mean():,.0f}"),
                                ]
                            ),
                            html.Tr(
                                [
                                    html.Td("Median Price"),
                                    html.Td(
                                        f"${filtered['resale_price'].median():,.0f}"
                                    ),
                                ]
                            ),
                            html.Tr(
                                [
                                    html.Td("Min Price"),
                                    html.Td(f"${filtered['resale_price'].min():,.0f}"),
                                ]
                            ),
                            html.Tr(
                                [
                                    html.Td("Max Price"),
                                    html.Td(f"${filtered['resale_price'].max():,.0f}"),
                                ]
                            ),
                            html.Tr(
                                [
                                    html.Td("Avg Floor Area"),
                                    html.Td(
                                        f"{filtered['floor_area_sqm'].mean():.1f} sqm"
                                    ),
                                ]
                            ),
                            html.Tr(
                                [
                                    html.Td("Avg Lease Remaining"),
                                    html.Td(
                                        f"{filtered['remaining_lease_years'].mean():.1f} years"
                                    ),
                                ]
                            ),
                            html.Tr(
                                [
                                    html.Td("Unique Towns"),
                                    html.Td(f"{filtered['town'].nunique()}"),
                                ]
                            ),
                            html.Tr(
                                [
                                    html.Td("Unique Blocks"),
                                    html.Td(f"{filtered['block'].nunique():,}"),
                                ]
                            ),
                        ]
                    ),
                ],
                bordered=True,
                dark=True,
                hover=True,
                responsive=True,
                striped=True,
            ),
        ],
        className="chart-card",
    )

    return dbc.Row(
        [
            dbc.Col(
                [html.Div([dcc.Graph(figure=fig_3d)], className="chart-card")], md=8
            ),
            dbc.Col([summary], md=4),
            dbc.Col(
                [html.Div([dcc.Graph(figure=fig_corr)], className="chart-card")], md=6
            ),
            dbc.Col(
                [html.Div([dcc.Graph(figure=fig_storey)], className="chart-card")], md=6
            ),
            dbc.Col(
                [html.Div([dcc.Graph(figure=fig_model)], className="chart-card")], md=12
            ),
        ]
    )


if __name__ == "__main__":
    print("🏠 Starting HDB Resale Explorer Dashboard...")
    print("📊 Open http://127.0.0.1:8050 in your browser")
    app.run(debug=True, port=8050)
