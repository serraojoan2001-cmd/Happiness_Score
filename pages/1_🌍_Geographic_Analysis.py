import streamlit as st
import pandas as pd
import plotly.express as px

from utils import load_data, apply_plotly_theme, REGION_COLORS

st.set_page_config(page_title="Geographic Analysis", page_icon="🌍", layout="wide")
df = load_data()

st.title("🌍 Geographic Analysis")
st.caption("Where in the world is happiness concentrated — and where is it scarce?")

# ----------------------------------------------------------------------
# WORLD CHOROPLETH
# ----------------------------------------------------------------------
metric = st.radio(
    "Map metric", ["HappinessScore", "GDP_PerCapita_Adj", "HDI", "Alcohol Consumption"],
    horizontal=True,
)
label_map = {
    "HappinessScore": "Happiness Score (0-10)",
    "GDP_PerCapita_Adj": "GDP per Capita (adjusted, $'000s)",
    "HDI": "Human Development Index (score)",
    "Alcohol Consumption": "Total Alcohol Consumption (per-capita units)",
}

fig = px.choropleth(
    df, locations="Country", locationmode="country names", color=metric,
    hover_name="Country",
    color_continuous_scale=["#FFE8D6", "#FF6B6B", "#2E4374"],
    hover_data={metric: True, "Region": True},
)
fig = apply_plotly_theme(fig, f"World Map — {label_map[metric]}", height=520)
fig.update_geos(bgcolor="rgba(0,0,0,0)", showframe=False, showcoastlines=True,
                 coastlinecolor="#C7CFDB", landcolor="#F4F6FA")
st.plotly_chart(fig, use_container_width=True)

st.divider()

# ----------------------------------------------------------------------
# REGIONAL COMPARISON
# ----------------------------------------------------------------------
st.subheader("Regional Comparison")

c1, c2 = st.columns(2)

with c1:
    fig = px.box(
        df, x="Region", y="HappinessScore", color="Region",
        color_discrete_map=REGION_COLORS, points="all",
    )
    fig.update_layout(showlegend=False, xaxis_tickangle=-35)
    fig = apply_plotly_theme(fig, "Happiness Score Spread by Region", height=460)
    st.plotly_chart(fig, use_container_width=True)

with c2:
    region_stats = (
        df.groupby("Region", as_index=False)
        .agg(AvgHappiness=("HappinessScore", "mean"),
             AvgGDP=("GDP_PerCapita_Adj", "mean"),
             AvgHDI=("HDI", "mean"),
             Countries=("Country", "count"))
    )
    fig = px.scatter(
        region_stats, x="AvgGDP", y="AvgHappiness", size="Countries", color="Region",
        color_discrete_map=REGION_COLORS, text="Region", size_max=55,
    )
    fig.update_traces(textposition="top center")
    fig.update_layout(showlegend=False)
    fig = apply_plotly_theme(fig, "Regional Wealth vs. Regional Happiness", height=460)
    fig.update_xaxes(title="Average GDP per Capita ($'000s, adjusted)")
    fig.update_yaxes(title="Average Happiness Score")
    st.plotly_chart(fig, use_container_width=True)

st.divider()

# ----------------------------------------------------------------------
# COUNTRY EXPLORER TABLE
# ----------------------------------------------------------------------
st.subheader("Country Explorer")
region_pick = st.multiselect("Filter by region", sorted(df.Region.unique()), default=[])
view = df if not region_pick else df[df.Region.isin(region_pick)]

st.dataframe(
    view[["Country", "Region", "HappinessScore", "GDP_PerCapita_Adj", "HDI", "Alcohol Consumption"]]
    .sort_values("HappinessScore", ascending=False)
    .rename(columns={"GDP_PerCapita_Adj": "GDP per Capita ($'000s, adj.)"})
    .reset_index(drop=True),
    use_container_width=True, height=380,
)

st.divider()

# ----------------------------------------------------------------------
# KEY INSIGHTS
# ----------------------------------------------------------------------
region_stats_sorted = region_stats.sort_values("AvgHappiness", ascending=False)
widest_spread = df.groupby("Region")["HappinessScore"].agg(lambda s: s.max() - s.min()).idxmax()
tightest_region = df.groupby("Region")["HappinessScore"].std().idxmin()

st.subheader("🔑 Key Insights — Geographic Analysis")
st.markdown(f"""
- Happiness is **geographically clustered, not randomly distributed**: the top 3 regions by average
  score — **{', '.join(region_stats_sorted.Region.head(3))}** — are all high-income, politically
  stable blocs, while the bottom of the table is dominated by **Sub-Saharan Africa** and the
  **Middle East and Northern Africa**.
- **{widest_spread}** shows the *widest internal happiness spread*, meaning national policy and
  local conditions matter enormously even within one region — a "regional average" can hide
  dramatic country-level gaps that leaders shouldn't paper over.
- **{tightest_region}** is the most internally *consistent* region (lowest score variance) —
  useful as a benchmark for what regional policy alignment can look like.
- On the wealth-vs-happiness bubble chart, region size (country count) doesn't track with
  happiness — some of the most populous-in-sample regions (Sub-Saharan Africa, Central & Eastern
  Europe) are *not* the happiest, undercutting any simple "more countries sampled = more affluent
  region" assumption.
""")
