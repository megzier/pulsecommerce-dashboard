from __future__ import annotations

from datetime import date

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st


st.set_page_config(
    page_title="PulseCommerce Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)


PALETTE = [
    "#0F2A43",
    "#1D7A8C",
    "#3AAFA9",
    "#F4A261",
    "#E76F51",
    "#8D99AE",
]

REGION_CONFIG = {
    "North America": {
        "factor": 1.15,
        "cities": ["New York", "Chicago", "Toronto", "Dallas", "Seattle"],
    },
    "Europe": {
        "factor": 1.08,
        "cities": ["London", "Paris", "Berlin", "Madrid", "Amsterdam"],
    },
    "Asia": {
        "factor": 1.0,
        "cities": ["Singapore", "Tokyo", "Seoul", "Bangkok", "Mumbai"],
    },
    "South America": {
        "factor": 0.88,
        "cities": ["Sao Paulo", "Bogota", "Santiago", "Lima", "Buenos Aires"],
    },
    "Africa": {
        "factor": 0.8,
        "cities": ["Cape Town", "Nairobi", "Lagos", "Accra", "Casablanca"],
    },
}

SEGMENT_FACTORS = {
    "Consumer": 1.0,
    "Corporate": 1.12,
    "Home Office": 0.92,
}

CHANNEL_FACTORS = {
    "Online": 1.0,
    "Retail": 1.06,
    "Partner": 1.14,
}

CATEGORY_MAP = {
    "Technology": ["Laptops", "Phones", "Accessories", "Monitors"],
    "Furniture": ["Desks", "Chairs", "Tables", "Storage"],
    "Office Supplies": ["Paper", "Binders", "Pens", "Labels"],
}

BASE_PRICE = {
    "Laptops": 1250,
    "Phones": 850,
    "Accessories": 190,
    "Monitors": 420,
    "Desks": 540,
    "Chairs": 310,
    "Tables": 620,
    "Storage": 360,
    "Paper": 48,
    "Binders": 34,
    "Pens": 18,
    "Labels": 22,
}


def inject_styles() -> None:
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap');

        html, body, [class*="css"]  {
            font-family: 'Manrope', sans-serif;
        }

        .stApp {
            background:
                radial-gradient(circle at top right, rgba(29, 122, 140, 0.14), transparent 28%),
                radial-gradient(circle at bottom left, rgba(244, 162, 97, 0.12), transparent 24%),
                linear-gradient(180deg, #f7fbfd 0%, #eef5f9 100%);
        }

        .hero {
            padding: 1.4rem 1.6rem 1.2rem 1.6rem;
            border-radius: 22px;
            background: linear-gradient(135deg, rgba(15, 42, 67, 0.97), rgba(29, 122, 140, 0.95));
            color: white;
            box-shadow: 0 20px 60px rgba(15, 42, 67, 0.18);
            border: 1px solid rgba(255, 255, 255, 0.08);
            margin-bottom: 1rem;
        }

        .hero .eyebrow {
            display: inline-block;
            text-transform: uppercase;
            letter-spacing: 0.18em;
            font-size: 0.72rem;
            font-weight: 700;
            color: rgba(255, 255, 255, 0.82);
            margin-bottom: 0.55rem;
        }

        .hero h1 {
            margin: 0;
            font-size: 2.45rem;
            line-height: 1.05;
            font-weight: 800;
        }

        .hero p {
            margin: 0.8rem 0 0 0;
            max-width: 70ch;
            font-size: 1.02rem;
            color: rgba(255, 255, 255, 0.88);
        }

        .metric-card {
            background: rgba(255, 255, 255, 0.9);
            border: 1px solid rgba(15, 42, 67, 0.08);
            border-radius: 18px;
            padding: 1rem 1rem 0.9rem 1rem;
            box-shadow: 0 12px 30px rgba(15, 42, 67, 0.06);
            height: 100%;
        }

        .metric-label {
            font-size: 0.76rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.11em;
            color: #5c6b73;
            margin-bottom: 0.45rem;
        }

        .metric-value {
            font-size: 1.85rem;
            font-weight: 800;
            color: #0f2a43;
            line-height: 1.05;
        }

        .metric-delta {
            margin-top: 0.45rem;
            font-size: 0.92rem;
            color: #4e6572;
        }

        .section-title {
            margin: 0.2rem 0 0.25rem 0;
            font-size: 1.1rem;
            font-weight: 800;
            color: #10263a;
        }

        .section-subtitle {
            margin: 0 0 0.75rem 0;
            color: #5c6b73;
            font-size: 0.92rem;
        }

        .chart-shell {
            background: rgba(255, 255, 255, 0.88);
            border: 1px solid rgba(15, 42, 67, 0.07);
            border-radius: 20px;
            padding: 1rem 1rem 0.5rem 1rem;
            box-shadow: 0 12px 30px rgba(15, 42, 67, 0.05);
        }

        .small-note {
            color: #667785;
            font-size: 0.88rem;
        }

        .stDataFrame {
            border-radius: 18px;
            overflow: hidden;
        }

        div[data-testid="stSidebar"] {
            background: linear-gradient(180deg, rgba(255,255,255,0.95), rgba(244, 247, 250, 0.96));
            border-right: 1px solid rgba(15, 42, 67, 0.08);
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


@st.cache_data(show_spinner=False)
def generate_sales_data(n_rows: int = 2400, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    start = pd.Timestamp("2024-01-01")
    end = pd.Timestamp(date.today())
    days = pd.date_range(start, end, freq="D")

    regions = list(REGION_CONFIG.keys())
    segments = list(SEGMENT_FACTORS.keys())
    channels = list(CHANNEL_FACTORS.keys())
    categories = list(CATEGORY_MAP.keys())

    order_dates = pd.to_datetime(rng.choice(days, size=n_rows, replace=True))
    order_dates = pd.Series(order_dates).sort_values(ignore_index=True)

    region = rng.choice(regions, size=n_rows, p=[0.30, 0.22, 0.23, 0.15, 0.10])
    segment = rng.choice(segments, size=n_rows, p=[0.50, 0.33, 0.17])
    channel = rng.choice(channels, size=n_rows, p=[0.56, 0.28, 0.16])
    category = rng.choice(categories, size=n_rows, p=[0.44, 0.31, 0.25])

    subcategory = []
    city = []
    base_price = []
    for idx in range(n_rows):
        cat = category[idx]
        reg = region[idx]
        sub = rng.choice(CATEGORY_MAP[cat])
        subcategory.append(sub)
        city.append(rng.choice(REGION_CONFIG[reg]["cities"]))
        base_price.append(BASE_PRICE[sub])

    quantity = rng.integers(1, 10, size=n_rows)
    discount = np.round(rng.beta(2, 10, size=n_rows) * 0.35, 3)
    noise = rng.normal(1.0, 0.11, size=n_rows).clip(0.72, 1.28)

    day_of_year = order_dates.dt.dayofyear.to_numpy()
    elapsed_days = (order_dates - start).dt.days.to_numpy()
    seasonality = 1 + 0.16 * np.sin((2 * np.pi * day_of_year) / 365.25)
    trend = 1 + 0.10 * (elapsed_days / max((end - start).days, 1))

    region_factor = np.array([REGION_CONFIG[r]["factor"] for r in region])
    segment_factor = np.array([SEGMENT_FACTORS[s] for s in segment])
    channel_factor = np.array([CHANNEL_FACTORS[c] for c in channel])
    base_price = np.array(base_price)

    gross_sales = base_price * quantity * region_factor * segment_factor * channel_factor * seasonality * trend * noise
    sales = gross_sales * (1 - discount)
    cost_ratio = rng.uniform(0.57, 0.81, size=n_rows)
    cost = gross_sales * cost_ratio
    profit = sales - cost

    data = pd.DataFrame(
        {
            "order_id": [f"SO-{i:05d}" for i in range(1, n_rows + 1)],
            "order_date": order_dates,
            "region": region,
            "city": city,
            "segment": segment,
            "channel": channel,
            "category": category,
            "subcategory": subcategory,
            "quantity": quantity,
            "discount": discount,
            "sales": np.round(sales, 2),
            "cost": np.round(cost, 2),
            "profit": np.round(profit, 2),
        }
    )

    customers = [
        "Avery",
        "Jordan",
        "Morgan",
        "Riley",
        "Taylor",
        "Casey",
        "Quinn",
        "Parker",
        "Reese",
        "Skyler",
        "Cameron",
        "Jamie",
    ]
    data["customer"] = rng.choice(customers, size=n_rows, replace=True)
    data["order_month"] = data["order_date"].dt.to_period("M").dt.to_timestamp()
    data["margin"] = np.where(data["sales"] > 0, data["profit"] / data["sales"], 0)
    return data


def money(value: float) -> str:
    return f"${value:,.0f}"


def percent(value: float) -> str:
    return f"{value:.1%}"


def metric_card(title: str, value: str, delta: str | None = None) -> str:
    delta_html = f'<div class="metric-delta">{delta}</div>' if delta else ""
    return f"""
    <div class="metric-card">
        <div class="metric-label">{title}</div>
        <div class="metric-value">{value}</div>
        {delta_html}
    </div>
    """


def polish_figure(fig, height: int = 360):
    fig.update_layout(
        template="plotly_white",
        height=height,
        margin=dict(l=10, r=10, t=48, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Manrope, Arial, sans-serif", color="#10263a"),
        title=dict(x=0.02, xanchor="left"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
    )
    fig.update_xaxes(showgrid=False, zeroline=False)
    fig.update_yaxes(gridcolor="rgba(16, 38, 58, 0.08)")
    return fig


def build_filters(df: pd.DataFrame) -> pd.DataFrame:
    st.sidebar.title("Filters")
    st.sidebar.caption("Explore the demo dataset using the same interaction pattern as the tutorial videos.")

    min_date = df["order_date"].min().date()
    max_date = df["order_date"].max().date()
    selected_range = st.sidebar.slider(
        "Order date",
        min_value=min_date,
        max_value=max_date,
        value=(min_date, max_date),
    )

    regions = st.sidebar.multiselect("Region", options=sorted(df["region"].unique()), default=sorted(df["region"].unique()))
    segments = st.sidebar.multiselect("Customer segment", options=sorted(df["segment"].unique()), default=sorted(df["segment"].unique()))
    channels = st.sidebar.multiselect("Sales channel", options=sorted(df["channel"].unique()), default=sorted(df["channel"].unique()))
    categories = st.sidebar.multiselect("Category", options=sorted(df["category"].unique()), default=sorted(df["category"].unique()))
    profitable_only = st.sidebar.checkbox("Only profitable orders", value=False)

    filtered = df[
        df["order_date"].between(pd.Timestamp(selected_range[0]), pd.Timestamp(selected_range[1]))
        & df["region"].isin(regions)
        & df["segment"].isin(segments)
        & df["channel"].isin(channels)
        & df["category"].isin(categories)
    ].copy()

    if profitable_only:
        filtered = filtered[filtered["profit"] > 0].copy()

    return filtered


def render_hero(filtered: pd.DataFrame) -> None:
    unique_months = filtered["order_month"].nunique()
    unique_cities = filtered["city"].nunique()
    avg_discount = filtered["discount"].mean() if not filtered.empty else 0

    st.markdown(
        """
        <section class="hero">
            <div class="eyebrow">Streamlit + Plotly interactive dashboard</div>
            <h1>PulseCommerce Sales Dashboard</h1>
            <p>
                A polished mini-project template inspired by the reference videos.
                Use the controls to drill into revenue, margin, and product performance across regions, channels, and customer segments.
            </p>
        </section>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        f"<div class='small-note'>Filtered view spans <b>{unique_months}</b> months, <b>{unique_cities}</b> cities, and an average discount of <b>{percent(avg_discount)}</b>.</div>",
        unsafe_allow_html=True,
    )


def render_kpis(filtered: pd.DataFrame) -> None:
    revenue = filtered["sales"].sum()
    profit = filtered["profit"].sum()
    orders = len(filtered)
    margin = profit / revenue if revenue else 0
    avg_order = filtered["sales"].mean() if orders else 0

    cols = st.columns(5)
    cards = [
        ("Revenue", money(revenue), "Total sales in the filtered view"),
        ("Profit", money(profit), "Revenue minus estimated cost"),
        ("Orders", f"{orders:,}", "Number of matched transactions"),
        ("Average order", money(avg_order), "Mean order value"),
        ("Margin", percent(margin), "Profit as a share of revenue"),
    ]

    for col, card in zip(cols, cards):
        with col:
            st.markdown(metric_card(*card), unsafe_allow_html=True)


def render_insight_banner(filtered: pd.DataFrame) -> None:
    if filtered.empty:
        st.warning("No records match the current filter combination. Expand the filters to continue.")
        st.stop()

    region_rank = (
        filtered.groupby("region", as_index=False)["sales"].sum().sort_values("sales", ascending=False)
    )
    category_rank = (
        filtered.groupby("category", as_index=False)["profit"].sum().sort_values("profit", ascending=False)
    )

    top_region = region_rank.iloc[0]["region"]
    top_region_sales = money(region_rank.iloc[0]["sales"])
    top_category = category_rank.iloc[0]["category"]
    top_category_profit = money(category_rank.iloc[0]["profit"])

    st.markdown(
        f"""
        <div class="metric-card" style="margin: 0.25rem 0 0.95rem 0; border-left: 6px solid #1D7A8C;">
            <div class="metric-label">Quick insight</div>
            <div class="small-note" style="font-size: 1rem;">
                Top revenue region: <b>{top_region}</b> ({top_region_sales}). Top profit category: <b>{top_category}</b> ({top_category_profit}).
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_charts(filtered: pd.DataFrame) -> None:
    monthly = (
        filtered.groupby("order_month", as_index=False)[["sales", "profit"]]
        .sum()
        .sort_values("order_month")
    )
    monthly_long = monthly.melt(id_vars="order_month", value_vars=["sales", "profit"], var_name="metric", value_name="value")
    monthly_long["metric"] = monthly_long["metric"].map({"sales": "Revenue", "profit": "Profit"})

    revenue_trend = px.line(
        monthly_long,
        x="order_month",
        y="value",
        color="metric",
        markers=True,
        color_discrete_sequence=[PALETTE[0], PALETTE[4]],
        title="Monthly revenue and profit",
    )
    revenue_trend.update_traces(line=dict(width=3))
    polish_figure(revenue_trend, height=380)

    region_sales = (
        filtered.groupby("region", as_index=False)["sales"]
        .sum()
        .sort_values("sales", ascending=True)
    )
    region_bar = px.bar(
        region_sales,
        x="sales",
        y="region",
        orientation="h",
        color="region",
        color_discrete_sequence=PALETTE,
        title="Sales by region",
        text_auto=".2s",
    )
    region_bar.update_layout(showlegend=False)
    polish_figure(region_bar, height=380)

    category_treemap = px.treemap(
        filtered,
        path=["category", "subcategory"],
        values="sales",
        color="sales",
        color_continuous_scale=["#d7f0ef", "#64b5b0", "#1D7A8C", "#0F2A43"],
        title="Sales mix by category and subcategory",
    )
    polish_figure(category_treemap, height=390)
    category_treemap.update_coloraxes(colorbar=dict(title="Sales"))

    profit_scatter = px.scatter(
        filtered,
        x="sales",
        y="profit",
        color="segment",
        size="quantity",
        hover_data=["region", "category", "channel", "city"],
        color_discrete_sequence=[PALETTE[1], PALETTE[3], PALETTE[5]],
        title="Profit versus revenue by order",
    )
    profit_scatter.add_shape(
        type="line",
        x0=0,
        y0=0,
        x1=float(filtered["sales"].max()),
        y1=float(filtered["sales"].max()),
        line=dict(color="rgba(15,42,67,0.35)", dash="dash"),
    )
    polish_figure(profit_scatter, height=390)

    top_products = (
        filtered.groupby("subcategory", as_index=False)["profit"]
        .sum()
        .sort_values("profit", ascending=True)
        .tail(10)
    )
    products_bar = px.bar(
        top_products,
        x="profit",
        y="subcategory",
        orientation="h",
        color="profit",
        color_continuous_scale=["#FAD7A0", "#F4A261", "#E76F51", "#0F2A43"],
        title="Top subcategories by profit",
        text_auto=".2s",
    )
    products_bar.update_layout(showlegend=False)
    polish_figure(products_bar, height=390)

    left, right = st.columns(2)
    with left:
        st.markdown("<div class='chart-shell'>", unsafe_allow_html=True)
        st.plotly_chart(revenue_trend, width="stretch", config={"displayModeBar": False})
        st.markdown("</div>", unsafe_allow_html=True)

    with right:
        st.markdown("<div class='chart-shell'>", unsafe_allow_html=True)
        st.plotly_chart(region_bar, width="stretch", config={"displayModeBar": False})
        st.markdown("</div>", unsafe_allow_html=True)

    left, right = st.columns(2)
    with left:
        st.markdown("<div class='chart-shell'>", unsafe_allow_html=True)
        st.plotly_chart(category_treemap, width="stretch", config={"displayModeBar": False})
        st.markdown("</div>", unsafe_allow_html=True)

    with right:
        st.markdown("<div class='chart-shell'>", unsafe_allow_html=True)
        st.plotly_chart(profit_scatter, width="stretch", config={"displayModeBar": False})
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<div class='chart-shell'>", unsafe_allow_html=True)
    st.plotly_chart(products_bar, width="stretch", config={"displayModeBar": False})
    st.markdown("</div>", unsafe_allow_html=True)


def render_data_table(filtered: pd.DataFrame) -> None:
    st.markdown("<h3 class='section-title'>Filtered data preview</h3>", unsafe_allow_html=True)
    st.markdown(
        "<p class='section-subtitle'>Sort, inspect, or export the rows that match the current filters.</p>",
        unsafe_allow_html=True,
    )

    preview = filtered.sort_values("order_date", ascending=False).head(20).copy()
    display_cols = [
        "order_id",
        "order_date",
        "region",
        "city",
        "segment",
        "channel",
        "category",
        "subcategory",
        "quantity",
        "discount",
        "sales",
        "profit",
    ]
    preview = preview[display_cols]
    preview["order_date"] = preview["order_date"].dt.strftime("%Y-%m-%d")
    preview["discount"] = (preview["discount"] * 100).map(lambda x: f"{x:.1f}%")
    preview["sales"] = preview["sales"].map(money)
    preview["profit"] = preview["profit"].map(money)

    st.dataframe(preview, width="stretch", hide_index=True)

    csv = filtered.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="Download filtered data as CSV",
        data=csv,
        file_name="pulsecommerce_filtered_data.csv",
        mime="text/csv",
    )


def main() -> None:
    inject_styles()

    df = generate_sales_data()
    filtered = build_filters(df)

    render_hero(filtered)
    render_kpis(filtered)
    render_insight_banner(filtered)
    render_charts(filtered)
    render_data_table(filtered)

    st.markdown(
        "<p class='small-note'>Built as a Streamlit + Plotly mini project. The dataset is generated locally so the dashboard works without external files.</p>",
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()
