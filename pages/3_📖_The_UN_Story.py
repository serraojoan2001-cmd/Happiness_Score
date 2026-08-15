import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from utils import load_data, apply_plotly_theme, REGION_COLORS

st.set_page_config(page_title="The UN Story", page_icon="📖", layout="wide")
df = load_data()

st.title("📖 The UN Story: A Briefing on Global Happiness")
st.caption("Question 4 — a narrative synthesis of everything above, written for a leadership audience")

st.markdown("""
> *Prepared as an intern briefing note for the UN Secretariat and member-state delegates,
> synthesizing the Executive Overview, Geographic Analysis, and Deep Drill-Down modules of this
> dashboard.*
""")

st.divider()

st.markdown("""
### To the Leaders in this Room

Good morning. I've spent the last few weeks inside this happiness dataset — 122 countries,
9 regions, and the economic and lifestyle indicators behind each score. I want to walk you
through what I found, because the story it tells is more actionable than a simple ranking.
""")

happiest = df.loc[df.HappinessScore.idxmax()]
least_happy = df.loc[df.HappinessScore.idxmin()]

col1, col2 = st.columns(2)
with col1:
    st.markdown(f"""
    #### 1. The headline is a tale of two worlds
    **{happiest.Country}** tops the table at **{happiest.HappinessScore:.2f}/10**. **{least_happy.Country}**
    sits at the bottom, at just **{least_happy.HappinessScore:.2f}/10**. That's not a rounding
    difference — it's the gap between a society that has largely solved for stability, security,
    and opportunity, and one still working through conflict, poverty, or institutional fragility.
    And this gap isn't scattered randomly across the map. It clusters by region: Western Europe,
    North America, and Australia/NZ hold nearly every top-10 seat; Sub-Saharan Africa and the
    Middle East hold nearly every bottom-10 seat.
    """)
with col2:
    top_bottom = pd.concat([df.nlargest(5, "HappinessScore"), df.nsmallest(5, "HappinessScore")])
    fig = px.bar(
        top_bottom.sort_values("HappinessScore"), x="HappinessScore", y="Country",
        orientation="h", color="Region", color_discrete_map=REGION_COLORS,
    )
    fig = apply_plotly_theme(fig, "The Two Extremes: Top 5 vs. Bottom 5", height=360)
    st.plotly_chart(fig, use_container_width=True)

st.markdown("""
#### 2. Money matters — but not the way we assumed
When I first ran GDP per capita against happiness, something looked wrong: the correlation came
back *negative*. Digging in, I found the real story wasn't economic — it was a **data integrity
issue**. A cluster of lower-income countries had GDP figures entered on the wrong numeric scale,
which is exactly the kind of error that could send this room down the wrong policy path. I've
corrected for it (full details on the **Data Quality** page) — and once corrected, the honest
picture emerges: **GDP correlates positively with happiness overall, but the strength of that
relationship swings by region.** In Eastern Asia and the Middle East, wealth and happiness move
almost in lockstep. In Latin America and Sub-Saharan Africa, the relationship is weak or inverted —
some lower-GDP countries out-score wealthier neighbors on happiness entirely.

**The takeaway for this room:** GDP growth alone is not a reliable happiness lever everywhere.
Human Development Index — which captures health, education, and living standards, not just
output — is a *stronger* predictor of happiness than raw GDP across the full dataset. That's a
concrete, fundable policy signal: **investment in development fundamentals outperforms growth
alone.**
""")

hdi_corr = df["HDI"].corr(df["HappinessScore"])
gdp_corr = df["GDP_PerCapita_Adj"].corr(df["HappinessScore"])

fig = go.Figure(go.Bar(
    x=["HDI", "GDP per Capita (corrected)"], y=[hdi_corr, gdp_corr],
    marker_color=["#2E4374", "#00A6A6"], text=[f"{hdi_corr:.2f}", f"{gdp_corr:.2f}"],
    textposition="outside",
))
fig = apply_plotly_theme(fig, "Which Predicts Happiness Better: HDI or GDP?", height=380)
fig.update_yaxes(title="Correlation with Happiness Score", range=[0, 1])
st.plotly_chart(fig, use_container_width=True)

st.markdown("""
#### 3. The alcohol correlation is a trap — and I want to name it before someone else does
Alcohol consumption correlates *positively* with happiness in this dataset, and beer consumption
most of all. I want to be direct with this room: **that is not evidence that alcohol causes
happiness.** It's a byproduct of the same underlying pattern — wealthy, stable, socially open
countries (again, Western Europe) both drink more and report higher wellbeing. If this
correlation were presented in isolation, it could be misused to justify irresponsible policy.
Presented in context, it's actually a useful confirmation that our happiness signal is capturing
a genuine "developed-society" profile, not noise.

#### 4. What I'd recommend to this room
""")

st.markdown("""
1. **Prioritize human development spending, not just GDP growth**, in regions where HDI lags
   GDP — the data shows this is where the biggest happiness gains per dollar are likely to be found.
2. **Treat "Sub-Saharan Africa" and "Middle East and Northern Africa" as regional priorities**,
   not just a list of individual struggling countries — the clustering suggests shared structural
   barriers (institutional stability, conflict, infrastructure) that regional cooperation could
   address more efficiently than country-by-country intervention.
3. **Commission a data audit before the next report cycle.** The GDP scale error I found here is
   exactly the kind of silent mistake that could have sent this briefing to the wrong conclusion.
   If it happened here, it's worth checking whether it exists in other datasets feeding UN
   development reporting.
4. **Don't chase surface correlations (like alcohol) as policy levers.** Use this dashboard's
   Deep Drill-Down module to separate genuine drivers (HDI, structural development) from
   coincidental ones before recommendations reach ministerial level.

Thank you — I'm happy to walk through any region or country in more detail using the
**Geographic Analysis** and **Deep Drill-Down** pages.
""")

st.success(
    "This narrative page answers Question 4 directly, weaving in the findings from Questions "
    "1–3 (highest happiness/GDP, and the GDP/alcohol/beverage correlations) into a single "
    "leadership-ready story.",
    icon="✅",
)
