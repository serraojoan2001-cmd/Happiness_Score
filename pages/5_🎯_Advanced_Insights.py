import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

from utils import load_data, apply_plotly_theme, REGION_COLORS

st.set_page_config(page_title="Advanced Insights", page_icon="🎯", layout="wide")
df = load_data()

st.title("🎯 Advanced Insights")
st.caption("Going beyond the assignment questions — patterns the raw correlations alone don't show")

# ----------------------------------------------------------------------
# 1. OVERPERFORMERS / UNDERPERFORMERS (regression residuals)
# ----------------------------------------------------------------------
st.subheader("1️⃣ Who Over-delivers on Happiness — and Who Under-delivers?")
st.markdown("""
Fitting a simple trend line of **Happiness vs. GDP per capita** lets us ask a sharper question
than "are they correlated?": *given a country's wealth, is it happier or sadder than expected?*
The gap from the trend line (the **residual**) surfaces countries worth studying as positive or
cautionary examples — regardless of how rich they are.
""")

x = df["GDP_PerCapita_Adj"].values
y = df["HappinessScore"].values
b, a = np.polyfit(x, y, 1)
df["Predicted_Happiness"] = a + b * df["GDP_PerCapita_Adj"]
df["Residual"] = df["HappinessScore"] - df["Predicted_Happiness"]

c1, c2 = st.columns(2)
with c1:
    over = df.nlargest(8, "Residual").sort_values("Residual")
    fig = px.bar(
        over, x="Residual", y="Country", orientation="h", color="Region",
        color_discrete_map=REGION_COLORS, text="Residual",
    )
    fig.update_traces(texttemplate="+%{text:.2f}", textposition="outside")
    fig = apply_plotly_theme(fig, "🌟 Overperformers — Happier Than Their GDP Predicts", height=400)
    st.plotly_chart(fig, use_container_width=True)

with c2:
    under = df.nsmallest(8, "Residual").sort_values("Residual", ascending=False)
    fig = px.bar(
        under, x="Residual", y="Country", orientation="h", color="Region",
        color_discrete_map=REGION_COLORS, text="Residual",
    )
    fig.update_traces(texttemplate="%{text:.2f}", textposition="outside")
    fig = apply_plotly_theme(fig, "🚩 Underperformers — Sadder Than Their GDP Predicts", height=400)
    st.plotly_chart(fig, use_container_width=True)

st.markdown(f"""
**Insight:** the overperformer list is dominated by **Latin America** (Costa Rica, Brazil, Mexico,
Colombia, Guatemala, Argentina) — a well-documented real-world pattern (sometimes called the
*"Latin American happiness paradox"*): strong social/family cohesion appears to buy wellbeing that
GDP alone can't explain. The underperformer list is dominated by countries in **active conflict or
acute fragility** (Syria, and several Sub-Saharan African states) — suggesting that below a certain
stability threshold, no amount of modeled "expected" happiness from GDP holds up. **For the UN, the
overperformers are worth studying as low-cost, high-return social models — not just aid targets.**
""")

st.divider()

# ----------------------------------------------------------------------
# 2. QUADRANT MAP
# ----------------------------------------------------------------------
st.subheader("2️⃣ The Four Worlds: A Wealth × Happiness Quadrant Map")
st.markdown("""
Splitting countries at the median GDP and median happiness score turns a scatter plot into four
policy-relevant archetypes.
""")

gdp_med = df["GDP_PerCapita_Adj"].median()
hap_med = df["HappinessScore"].median()

def quadrant(row):
    if row.GDP_PerCapita_Adj >= gdp_med and row.HappinessScore >= hap_med:
        return "Thriving (High GDP, High Happiness)"
    if row.GDP_PerCapita_Adj >= gdp_med and row.HappinessScore < hap_med:
        return "Wealth Trap (High GDP, Low Happiness)"
    if row.GDP_PerCapita_Adj < gdp_med and row.HappinessScore >= hap_med:
        return "Resilient (Low GDP, High Happiness)"
    return "Priority Zone (Low GDP, Low Happiness)"

df["Quadrant"] = df.apply(quadrant, axis=1)
quad_colors = {
    "Thriving (High GDP, High Happiness)": "#2E4374",
    "Wealth Trap (High GDP, Low Happiness)": "#FF6B6B",
    "Resilient (Low GDP, High Happiness)": "#2EC4B6",
    "Priority Zone (Low GDP, Low Happiness)": "#C44536",
}

fig = px.scatter(
    df, x="GDP_PerCapita_Adj", y="HappinessScore", color="Quadrant",
    color_discrete_map=quad_colors, hover_name="Country", hover_data={"Region": True},
)
fig.add_vline(x=gdp_med, line_dash="dash", line_color="#8895A7")
fig.add_hline(y=hap_med, line_dash="dash", line_color="#8895A7")
fig = apply_plotly_theme(fig, "Four Worlds of Wealth and Wellbeing", height=540)
fig.update_xaxes(title="GDP per Capita ($'000s, adjusted)")
st.plotly_chart(fig, use_container_width=True)

quad_counts = df["Quadrant"].value_counts()
c1, c2, c3, c4 = st.columns(4)
for col, q in zip([c1, c2, c3, c4], quad_colors.keys()):
    col.metric(q.split(" (")[0], int(quad_counts.get(q, 0)))

wealth_trap = df[df.Quadrant == "Wealth Trap (High GDP, Low Happiness)"].sort_values("HappinessScore")
resilient = df[df.Quadrant == "Resilient (Low GDP, High Happiness)"].sort_values("HappinessScore", ascending=False)

st.markdown(f"""
**Insight:** **{len(wealth_trap)} countries fall in the "Wealth Trap" quadrant** — above-median
GDP but below-median happiness (notably {', '.join(wealth_trap.Country.head(3))}). These are the
countries where economic growth strategy alone has clearly plateaued, and non-economic factors
(governance, inequality, work-life balance) deserve more UN attention than GDP figures alone
would suggest. Conversely, **{len(resilient)} "Resilient" countries** ({', '.join(resilient.Country.head(3))})
achieve above-median happiness on below-median income — exactly the model economies worth a closer
case-study look for lower-income peer nations.
""")

st.divider()

# ----------------------------------------------------------------------
# 3. VARIANCE DECOMPOSITION
# ----------------------------------------------------------------------
st.subheader("3️⃣ How Much of Happiness Is Just \"Which Region You're In\"?")

overall_mean = df["HappinessScore"].mean()
grp = df.groupby("Region")["HappinessScore"]
between_var = sum(len(g) * (g.mean() - overall_mean) ** 2 for _, g in grp)
total_var = ((df["HappinessScore"] - overall_mean) ** 2).sum()
between_share = between_var / total_var

c1, c2 = st.columns([1, 2])
with c1:
    fig = go.Figure(go.Pie(
        labels=["Explained by Region", "Explained by Country-Level Factors"],
        values=[between_share, 1 - between_share],
        marker_colors=["#2E4374", "#E7EBF1"],
        hole=0.55, textinfo="percent",
    ))
    fig = apply_plotly_theme(fig, "Variance in Happiness Score", height=360)
    st.plotly_chart(fig, use_container_width=True)
with c2:
    st.metric("Happiness variance explained by region alone", f"{between_share*100:.1f}%")
    st.markdown(f"""
    **Insight:** roughly **{between_share*100:.0f}% of the total variation** in happiness scores
    across these 122 countries can be explained just by knowing which of the 9 regions a country
    belongs to — before looking at a single GDP, HDI, or alcohol figure. That's a strong statistical
    signal that **geography, shared history, and regional institutions are doing a large share of
    the work** in determining a nation's wellbeing outcome. It reframes the brief: this is not
    122 independent country stories, it's roughly 9 regional stories with country-level variation
    layered on top — which argues for **regional-bloc policy coordination**, not just
    country-by-country aid programs.
    """)

st.divider()

# ----------------------------------------------------------------------
# 4. BEVERAGE CULTURE FINGERPRINT
# ----------------------------------------------------------------------
st.subheader("4️⃣ A Regional \"Drink of Choice\" Fingerprint")
st.markdown("""
Rather than looking at total alcohol consumption, normalizing beer/spirit/wine to a **share of
each region's total** reveals a cultural fingerprint that a single "Alcohol Consumption" number
hides completely.
""")

region_drinks = df.groupby("Region")[["Beer_PerCapita", "Spirit_PerCapita", "Wine_PerCapita"]].mean()
region_share = region_drinks.div(region_drinks.sum(axis=1), axis=0) * 100
region_share = region_share.reset_index().melt(id_vars="Region", var_name="Drink", value_name="Share")
region_share["Drink"] = region_share["Drink"].str.replace("_PerCapita", "", regex=False)

fig = px.bar(
    region_share, x="Region", y="Share", color="Drink", barmode="stack",
    color_discrete_map={"Beer": "#FFB000", "Spirit": "#7C5CFF", "Wine": "#C44536"},
)
fig.update_layout(xaxis_tickangle=-35)
fig = apply_plotly_theme(fig, "Beverage Mix by Region (% share of regional per-capita total)", height=480)
fig.update_yaxes(title="Share of regional drink total (%)")
st.plotly_chart(fig, use_container_width=True)

wine_leader = region_share[region_share.Drink == "Wine"].sort_values("Share", ascending=False).iloc[0]
spirit_leader = region_share[region_share.Drink == "Spirit"].sort_values("Share", ascending=False).iloc[0]

st.markdown(f"""
**Insight:** **{wine_leader.Region}** leans most heavily on wine ({wine_leader.Share:.0f}% of its
regional mix), while **{spirit_leader.Region}** leans most heavily on spirits
({spirit_leader.Share:.0f}%). This is a cultural signature, not a happiness driver on its own —
but it's a useful diagnostic: if a future report finds "alcohol type X correlates with happiness,"
this chart is the first place to check whether that's really a **regional culture effect** wearing
a beverage costume.
""")

st.success(
    "These four insights go beyond what Questions 1–3 asked for, but strengthen the Question 4 "
    "narrative with concrete, defensible statistics a UN audience could act on.",
    icon="✅",
)
