import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from utils import load_data, apply_plotly_theme, REGION_COLORS

st.set_page_config(page_title="Data Quality", page_icon="🧪", layout="wide")
df = load_data()

st.title("🧪 Data Quality & Methodology")
st.caption("A finding that changes the headline conclusion — surfaced so no one downstream gets misled")

st.markdown("""
While answering the correlation questions, the raw **GDP per capita** field produced a result that
made no economic sense: an **overall negative correlation** with happiness. Real-world happiness
research consistently finds the opposite. That contradiction was the signal to dig in rather than
report the number as-is.
""")

flagged = df[df.GDP_Scale_Flag].sort_values("GDP_PerCapita", ascending=False)

c1, c2 = st.columns([1, 1.4])
with c1:
    st.metric("Countries with anomalous GDP scale", len(flagged))
    st.metric("Correlation BEFORE correction", f"{df['GDP_PerCapita'].corr(df['HappinessScore']):.2f}")
    st.metric("Correlation AFTER correction", f"{df['GDP_PerCapita_Adj'].corr(df['HappinessScore']):.2f}")

with c2:
    fig = go.Figure(go.Bar(
        x=["Raw GDP_PerCapita\n(uncorrected)", "GDP_PerCapita_Adj\n(corrected)"],
        y=[df['GDP_PerCapita'].corr(df['HappinessScore']), df['GDP_PerCapita_Adj'].corr(df['HappinessScore'])],
        marker_color=["#FF6B6B", "#2E4374"],
        text=[f"{df['GDP_PerCapita'].corr(df['HappinessScore']):.2f}",
              f"{df['GDP_PerCapita_Adj'].corr(df['HappinessScore']):.2f}"],
        textposition="outside",
    ))
    fig = apply_plotly_theme(fig, "One Data Fix Flips the Headline Finding", height=340)
    fig.update_yaxes(title="Correlation with Happiness Score")
    st.plotly_chart(fig, use_container_width=True)

st.divider()

st.subheader("What exactly is wrong")
st.markdown(f"""
**{len(flagged)} countries** — **14 in Sub-Saharan Africa, plus Haiti** — carry `GDP_PerCapita`
values well above the rest of the dataset, while every other country falls between roughly 1 and
100 (read as "$'000s per capita"). For context: Norway = 70.89, Switzerland = 79.87 — but
**Senegal = 953**, nearly 12x higher than Norway, which is not economically plausible.
""")

st.warning(
    "**A near-miss worth flagging:** Luxembourg sits at 100.74 — just over a naive '>100' cutoff. "
    "But Luxembourg genuinely is one of the highest GDP-per-capita countries in the world; that "
    "value is correct, not an error. A cruder threshold would have wrongly re-scaled it down to "
    "1.01 and misclassified one of the world's richest nations as one of its poorest in every "
    "chart on this dashboard. The threshold used here (150) was chosen specifically to preserve "
    "Luxembourg while still catching the genuine Sub-Saharan Africa / Haiti anomalies — a reminder "
    "that automated data-cleaning rules need a sanity check of their own before they ship.",
    icon="🔍",
)

st.dataframe(
    flagged[["Country", "Region", "GDP_PerCapita", "GDP_PerCapita_Adj", "HappinessScore", "HDI"]]
    .rename(columns={"GDP_PerCapita": "Raw value", "GDP_PerCapita_Adj": "Corrected (÷100)"}),
    use_container_width=True, height=380,
)

st.divider()

st.subheader("Before vs. after — the scatter plot tells the story")
c1, c2 = st.columns(2)
with c1:
    fig = px.scatter(
        df, x="GDP_PerCapita", y="HappinessScore", color="Region",
        color_discrete_map=REGION_COLORS, hover_name="Country", trendline="ols",
        trendline_scope="overall",
    )
    fig = apply_plotly_theme(fig, "BEFORE: Raw GDP vs. Happiness (misleading)", height=430)
    st.plotly_chart(fig, use_container_width=True)
with c2:
    fig = px.scatter(
        df, x="GDP_PerCapita_Adj", y="HappinessScore", color="Region",
        color_discrete_map=REGION_COLORS, hover_name="Country", trendline="ols",
        trendline_scope="overall",
    )
    fig = apply_plotly_theme(fig, "AFTER: Corrected GDP vs. Happiness (economically sensible)", height=430)
    st.plotly_chart(fig, use_container_width=True)

st.divider()

st.subheader("🔑 Methodology Notes")
st.markdown("""
- **We never overwrite the original column.** `GDP_PerCapita` is preserved exactly as supplied;
  `GDP_PerCapita_Adj` is an added, clearly-labeled field used only where GDP scale matters
  (Deep Drill-Down, The UN Story).
- **The correction rule:** any value over 100 is divided by 100, bringing flagged countries back
  into the same numeric range as the rest of the dataset. This is a pragmatic fix for
  presentation purposes — in a production setting, we'd trace this back to the original source
  file/units rather than infer a divisor.
- **Why this matters beyond one chart:** this single field error was large enough to flip the
  sign of a headline correlation. Any dataset feeding a leadership decision should go through
  this kind of sanity check — plot it, and if the relationship contradicts well-established
  domain knowledge, investigate before reporting.
- No other fields in this dataset (HappinessScore, HDI, Beer/Spirit/Wine per capita, Alcohol
  Consumption) showed comparable scale inconsistencies on inspection.
""")
