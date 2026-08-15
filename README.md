# 🌍 World Happiness Intelligence Dashboard

A multi-page Streamlit dashboard analyzing the World Happiness dataset (122 countries, 9 regions),
built as a UN-style leadership briefing. Answers all four assignment questions and packages the
findings into an interactive, presentation-ready tool.

## Pages

| Page | What it covers |
|---|---|
| **Home** (Executive Overview) | Top-level KPIs, top/bottom 10 countries, regional snapshot, headline insights |
| **🌍 Geographic Analysis** | World choropleth map, regional comparison (box plots, bubble chart), country explorer table |
| **🔬 Deep Drill-Down** | Correlation heatmap, GDP↔Happiness and Alcohol↔Happiness by region (Q3.1–3.3), beer/spirit/wine breakdown, HDI drill-down |
| **📖 The UN Story** | Question 4 — the narrative briefing, synthesizing every finding above into recommendations |
| **🧪 Data Quality** | A genuine data-integrity finding: 17 countries had GDP values on the wrong numeric scale, which silently flipped the headline GDP↔Happiness correlation. Shows before/after and methodology. |

## Run locally

```bash
pip install -r requirements.txt
streamlit run Home.py
```

## Deploy for free on Streamlit Community Cloud

1. Push this folder to a **public GitHub repository**.
2. Go to [share.streamlit.io](https://share.streamlit.io) and sign in with GitHub.
3. Click **New app**, pick your repo/branch, and set the main file path to `Home.py`.
4. Click **Deploy** — Streamlit Cloud will install `requirements.txt` automatically.

That's it — no server or config changes needed; `data/happiness_data.csv` ships inside the repo so
there's nothing external to connect.

## Project structure

```
happiness-dashboard/
├── Home.py                          # Executive Overview (entry point)
├── utils.py                         # Shared data loading + Plotly theming
├── requirements.txt
├── data/
│   └── happiness_data.csv           # Source dataset (exported from the provided Excel file)
├── .streamlit/
│   └── config.toml                  # Light, colorful theme
└── pages/
    ├── 1_🌍_Geographic_Analysis.py
    ├── 2_🔬_Deep_Drill_Down.py
    ├── 3_📖_The_UN_Story.py
    └── 4_🧪_Data_Quality.py
```

## Data note

`GDP_PerCapita` in the source file is kept exactly as provided. A second field,
`GDP_PerCapita_Adj`, is derived in `utils.py` to correct a scale inconsistency found in 17
countries (mostly Sub-Saharan Africa) during analysis — see the **Data Quality** page for the
full explanation and before/after comparison.
