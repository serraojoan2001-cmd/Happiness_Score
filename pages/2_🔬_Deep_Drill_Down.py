import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

from utils import load_data, apply_plotly_theme, REGION_COLORS, PALETTE

st.set_page_config(page_title="Deep Drill-Down", page_icon="🔬", layout="wide")
df = load_data()

st.title("🔬 Deep Drill-Down Analysis")
st.caption("Answering: what actually correlates with happiness — GDP, alcohol, or something else?")

use_adj = st.toggle(
    "Use scale-corrected GDP (recommended — see Data Quality page)", value=True
)
gdp_col = "GDP_PerCapita_Adj" if use_adj else "GDP_PerCapita"

# ----------------------------------------------------------------------
# CORRELATION HEATMAP
# ----------------------------------------------------------------------
st.subheader("Correlation Heatmap — All Numeric Factors")
num_cols = ["HappinessScore", gdp_col, "HDI", "Beer_PerCapita", "Spirit_PerCapita",
            "Wine_PerCapita", "Alcohol Consumption"]
corr = df[num_cols].corr().round(2)
fig = px.imshow(
    corr, text_auto=True, color_continuous_scale=["#FF6B6B", "#FFFFFF", "#2E4374"],
    zmin=-1, zmax=1, aspect="auto",
)
fig = apply_plotly_theme(fig, "Correlation Matrix", height=480)
st.plotly_chart(fig, use_container_width=True)

st.divider()

# ----------------------------------------------------------------------
# Q3.1 GDP vs Happiness BY REGION
# ----------------------------------------------------------------------
st.subheader("Q3.1 — GDP per Capita vs. Happiness Score, by Region")

fig = px.scatter(
    df, x=gdp_col, y="HappinessScore", color="Region", color_discrete_map=REGION_COLORS,
    hover_name="Country", trendline="ols", trendline_scope="trace",
)
fig = apply_plotly_theme(fig, "GDP per Capita vs. Happiness (trend line per region)", height=520)
fig.update_xaxes(title="GDP per Capita ($'000s)")
st.plotly_chart(fig, use_container_width=True)

region_corr = (
    df.groupby("Region")
    .apply(lambda g: pd.Series({
        "GDP↔Happiness": g[gdp_col].corr(g["HappinessScore"]),
        "Happiness↔Alcohol": g["HappinessScore"].corr(g["Alcohol Consumption"]),
        "n": len(g),
    }))
    .round(2)
    .sort_values("GDP↔Happiness", ascending=False)
)
st.markdown("**Correlation coefficients by region** (Q3.1 & Q3.2):")
st.dataframe(region_corr, use_container_width=True)

st.divider()

# ----------------------------------------------------------------------
# Q3.2 Happiness vs Alcohol Consumption
# ----------------------------------------------------------------------
st.subheader("Q3.2 — Happiness Score vs. Alcohol Consumption")
c1, c2 = st.columns(2)
with c1:
    fig = px.scatter(
        df, x="Alcohol Consumption", y="HappinessScore", color="Region",
        color_discrete_map=REGION_COLORS, hover_name="Country", trendline="ols",
        trendline_scope="overall",
    )
    fig = apply_plotly_theme(fig, "Happiness vs. Total Alcohol Consumption (overall trend)", height=460)
    st.plotly_chart(fig, use_container_width=True)

with c2:
    bins = pd.qcut(df["Alcohol Consumption"], 4,
                    labels=["Lowest 25%", "Lower-mid 25%", "Upper-mid 25%", "Highest 25%"])
    tmp = df.assign(AlcoholQuartile=bins)
    fig = px.box(
        tmp, x="AlcoholQuartile", y="HappinessScore", color="AlcoholQuartile",
        color_discrete_sequence=["#2EC4B6", "#00A6A6", "#FFB000", "#FF6B6B"],
    )
    fig.update_layout(showlegend=False)
    fig = apply_plotly_theme(fig, "Happiness Score by Alcohol Consumption Quartile", height=460)
    st.plotly_chart(fig, use_container_width=True)

st.divider()

# ----------------------------------------------------------------------
# Q3.3 Beer / Spirit / Wine breakdown
# ----------------------------------------------------------------------
st.subheader("Q3.3 — Beer vs. Spirit vs. Wine per Capita")

melted = df.melt(
    id_vars=["Country", "Region", "HappinessScore"],
    value_vars=["Beer_PerCapita", "Spirit_PerCapita", "Wine_PerCapita"],
    var_name="DrinkType", value_name="PerCapita",
)
melted["DrinkType"] = melted["DrinkType"].str.replace("_PerCapita", "", regex=False)

c1, c2 = st.columns(2)
with c1:
    fig = px.scatter(
        melted, x="PerCapita", y="HappinessScore", color="DrinkType",
        color_discrete_map={"Beer": "#FFB000", "Spirit": "#7C5CFF", "Wine": "#C44536"},
        trendline="ols", trendline_scope="trace", opacity=0.6,
    )
    fig = apply_plotly_theme(fig, "Happiness vs. Beer / Spirit / Wine per Capita", height=460)
    st.plotly_chart(fig, use_container_width=True)

with c2:
    drink_corr = melted.groupby("DrinkType").apply(
        lambda g: g["PerCapita"].corr(g["HappinessScore"])
    ).round(2).sort_values(ascending=False)
    fig = go.Figure(go.Bar(
        x=drink_corr.index, y=drink_corr.values,
        marker_color=["#FFB000", "#7C5CFF", "#C44536"],
        text=drink_corr.values, textposition="outside",
    ))
    fig = apply_plotly_theme(fig, "Correlation with Happiness Score, by Drink Type", height=460)
    fig.update_yaxes(title="Correlation coefficient", range=[-0.2, 0.8])
    st.plotly_chart(fig, use_container_width=True)

st.divider()

# ----------------------------------------------------------------------
# HDI drill-down (bonus factor)
# ----------------------------------------------------------------------
st.subheader("Bonus Drill-Down — Human Development Index (HDI)")
fig = px.scatter(
    df, x="HDI", y="HappinessScore", color="Region", color_discrete_map=REGION_COLORS,
    hover_name="Country", trendline="ols", trendline_scope="overall", size=gdp_col,
)
fig = apply_plotly_theme(fig, "HDI vs. Happiness Score (bubble size = GDP per capita)", height=500)
st.plotly_chart(fig, use_container_width=True)

st.divider()

# ----------------------------------------------------------------------
# KEY INSIGHTS
# ----------------------------------------------------------------------
overall_gdp_corr = df[gdp_col].corr(df["HappinessScore"])
overall_alc_corr = df["Alcohol Consumption"].corr(df["HappinessScore"])
overall_hdi_corr = df["HDI"].corr(df["HappinessScore"])
best_drink = drink_corr.index[0]
strongest_region = region_corr["GDP↔Happiness"].idxmax()
weakest_region = region_corr["GDP↔Happiness"].idxmin()

st.subheader("🔑 Key Insights — Deep Drill-Down")
st.markdown(f"""
- **HDI is the single strongest predictor of happiness in this dataset** (r ≈ **{overall_hdi_corr:.2f}**),
  outperforming raw GDP (r ≈ **{overall_gdp_corr:.2f}**). This is a critical nuance for policymakers:
  **how** wealth translates into health, education, and living standards matters more than the
  wealth figure itself.
- GDP's relationship with happiness is **not universal** — it's strongly positive in
  **{strongest_region}** but actually *negative* in **{weakest_region}**, meaning identical economic
  growth policies will not have identical wellbeing payoffs across regions. One-size-fits-all
  economic prescriptions are not supported by this data.
- Alcohol consumption is **positively correlated with happiness** overall (r ≈ **{overall_alc_corr:.2f}**),
  and **{best_drink.lower()}** consumption specifically shows the strongest link of the three drink
  types. This is almost certainly a **proxy effect, not a causal one** — the same wealthy, socially
  open countries (Western Europe) that top the happiness table also have high, culturally-normalized
  {best_drink.lower()} consumption. This dataset alone **cannot** and should not be used to justify
  alcohol-based wellbeing policy.
- The correlation heatmap shows GDP, HDI, and alcohol consumption move together as a *cluster* —
  they're all markers of the same underlying "developed economy" profile, reinforcing that
  happiness here tracks **overall development level**, not any single lever in isolation.
""")

st.warning(
    "Correlation is not causation. These relationships describe association across 122 countries "
    "in a single snapshot — they should inform hypotheses for further study, not stand alone as "
    "policy justification.",
    icon="⚠️",
)
