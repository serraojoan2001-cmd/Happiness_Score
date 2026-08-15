import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

from utils import load_data, apply_plotly_theme, PALETTE, REGION_COLORS

st.set_page_config(
    page_title="World Happiness Intelligence | Executive Overview",
    page_icon="🌍",
    layout="wide",
)

df = load_data()

# ----------------------------------------------------------------------
# HEADER
# ----------------------------------------------------------------------
st.markdown(
    """
    <div style="padding:22px 28px;border-radius:16px;
         background:linear-gradient(120deg,#2E4374 0%,#00A6A6 100%);margin-bottom:18px;">
        <h1 style="color:white;margin-bottom:4px;">🌍 World Happiness Intelligence Dashboard</h1>
        <p style="color:#E7EBF1;font-size:16px;margin-top:0;">
        Prepared for the United Nations Leadership Briefing · Executive Overview
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    "This dashboard analyzes **122 countries** across **9 world regions**, linking "
    "happiness scores to economic strength (GDP per capita), human development (HDI), "
    "and alcohol consumption patterns. Use the sidebar to move between modules: "
    "**Geographic Analysis**, **Deep Drill-Down**, **The UN Story**, and **Data Quality**."
)

st.divider()

# ----------------------------------------------------------------------
# KPI ROW
# ----------------------------------------------------------------------
happiest = df.loc[df.HappinessScore.idxmax()]
least_happy = df.loc[df.HappinessScore.idxmin()]
richest = df.loc[df.GDP_PerCapita_Adj.idxmax()]
n_countries = df.Country.nunique()
n_regions = df.Region.nunique()

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("🏆 Happiest Country", happiest.Country, f"{happiest.HappinessScore:.2f} / 10")
c2.metric("💔 Least Happy Country", least_happy.Country, f"{least_happy.HappinessScore:.2f} / 10")
c3.metric("💰 Highest GDP/Capita", richest.Country, f"${richest.GDP_PerCapita_Adj*1000:,.0f}")
c4.metric("🌐 Countries Covered", n_countries)
c5.metric("🗺️ Regions Covered", n_regions)

st.divider()

# ----------------------------------------------------------------------
# TOP / BOTTOM 10 COUNTRIES
# ----------------------------------------------------------------------
left, right = st.columns(2)

with left:
    top10 = df.nlargest(10, "HappinessScore").sort_values("HappinessScore")
    fig = px.bar(
        top10, x="HappinessScore", y="Country", orientation="h",
        color="Region", color_discrete_map=REGION_COLORS,
        text="HappinessScore",
    )
    fig.update_traces(texttemplate="%{text:.2f}", textposition="outside")
    fig = apply_plotly_theme(fig, "🏆 Top 10 Happiest Countries", height=420)
    st.plotly_chart(fig, use_container_width=True)

with right:
    bottom10 = df.nsmallest(10, "HappinessScore").sort_values("HappinessScore", ascending=False)
    fig = px.bar(
        bottom10, x="HappinessScore", y="Country", orientation="h",
        color="Region", color_discrete_map=REGION_COLORS,
        text="HappinessScore",
    )
    fig.update_traces(texttemplate="%{text:.2f}", textposition="outside")
    fig = apply_plotly_theme(fig, "📉 10 Least Happy Countries", height=420)
    st.plotly_chart(fig, use_container_width=True)

st.divider()

# ----------------------------------------------------------------------
# REGIONAL SNAPSHOT
# ----------------------------------------------------------------------
st.subheader("Regional Snapshot")

region_avg = (
    df.groupby("Region", as_index=False)
    .agg(AvgHappiness=("HappinessScore", "mean"),
         AvgGDP=("GDP_PerCapita_Adj", "mean"),
         Countries=("Country", "count"))
    .sort_values("AvgHappiness", ascending=False)
)

col1, col2 = st.columns([1.3, 1])
with col1:
    fig = px.bar(
        region_avg, x="AvgHappiness", y="Region", orientation="h",
        color="Region", color_discrete_map=REGION_COLORS,
        text="AvgHappiness",
    )
    fig.update_traces(texttemplate="%{text:.2f}", textposition="outside")
    fig.update_layout(showlegend=False)
    fig = apply_plotly_theme(fig, "Average Happiness Score by Region", height=430)
    st.plotly_chart(fig, use_container_width=True)

with col2:
    fig = px.pie(
        region_avg, names="Region", values="Countries",
        color="Region", color_discrete_map=REGION_COLORS, hole=0.5,
    )
    fig.update_traces(textinfo="percent", pull=[0.02]*len(region_avg))
    fig = apply_plotly_theme(fig, "Share of Countries Sampled by Region", height=430)
    st.plotly_chart(fig, use_container_width=True)

st.divider()

# ----------------------------------------------------------------------
# KEY INSIGHTS
# ----------------------------------------------------------------------
st.subheader("🔑 Key Insights — Executive Overview")

gap = happiest.HappinessScore - least_happy.HappinessScore
top_region = region_avg.iloc[0]
bottom_region = region_avg.iloc[-1]

st.markdown(f"""
- **{happiest.Country}** ({happiest.Region}) posts the world's highest happiness score at
  **{happiest.HappinessScore:.2f}/10**, while **{least_happy.Country}** ({least_happy.Region}) sits
  at just **{least_happy.HappinessScore:.2f}/10** — a **{gap:.2f}-point gap**, roughly a **{gap/least_happy.HappinessScore*100:.0f}%**
  relative difference in reported wellbeing between the two extremes.
- **{top_region.Region}** is the happiest region on average ({top_region.AvgHappiness:.2f}), while
  **{bottom_region.Region}** trails at **{bottom_region.AvgHappiness:.2f}** — nearly every country in the
  bottom 10 list belongs to **{df.nsmallest(10,'HappinessScore').Region.mode()[0]}**, pointing to a
  *regional*, not just national, wellbeing crisis.
- Wealth alone doesn't buy happiness: the country with the single highest GDP per capita in this
  dataset, **{richest.Country}**, scores only **{richest.HappinessScore:.2f}/10** — well below the
  global top tier — a first hint (explored fully in Deep Drill-Down) that GDP explains only part
  of the happiness story.
- A structural pattern jumps out immediately: **Western Europe, North America, and Australia/NZ**
  dominate the happiness leaderboard, while **Sub-Saharan Africa** and parts of the
  **Middle East** dominate the bottom — suggesting durable, structural (not random) drivers behind
  the happiness gap that leaders should treat as a development priority, not statistical noise.
""")

st.info(
    "➡️ Continue to **Geographic Analysis** to see this pattern mapped across the world, "
    "or jump to **Deep Drill-Down** for the GDP, HDI, and alcohol-consumption correlations "
    "referenced above.",
    icon="🧭",
)
