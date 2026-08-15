"""
Shared utilities for the World Happiness Intelligence Dashboard.
Handles data loading, cleaning-flag logic, and shared Plotly styling
so every page looks and behaves consistently.
"""

import pandas as pd
import numpy as np
import streamlit as st
import plotly.io as pio
import plotly.graph_objects as go

DATA_PATH = "data/happiness_data.csv"

# ----------------------------------------------------------------------
# Brand palette — colourful but disciplined, sits on a light background
# ----------------------------------------------------------------------
PALETTE = {
    "primary": "#2E4374",     # UN-ish deep blue
    "accent1": "#00A6A6",     # teal
    "accent2": "#FF6B6B",     # coral
    "accent3": "#FFB000",     # amber
    "accent4": "#7C5CFF",     # violet
    "accent5": "#2EC4B6",     # mint
    "muted": "#8895A7",
    "bg": "#FFFFFF",
    "grid": "#E7EBF1",
    "text": "#1F2937",
}

REGION_COLORS = {
    "Western Europe": "#2E4374",
    "North America": "#00A6A6",
    "Australia and New Zealand": "#7C5CFF",
    "Latin America and Caribbean": "#FF6B6B",
    "Central and Eastern Europe": "#FFB000",
    "Middle East and Northern Africa": "#2EC4B6",
    "Southeastern Asia": "#E76F51",
    "Eastern Asia": "#5B8DEF",
    "Sub-Saharan Africa": "#C44536",
}

FONT = "Segoe UI, Helvetica, Arial, sans-serif"


def apply_plotly_theme(fig: go.Figure, title: str = None, height: int = 460) -> go.Figure:
    """Apply a consistent, attractive light theme to any Plotly figure."""
    fig.update_layout(
        template="plotly_white",
        font=dict(family=FONT, size=13, color=PALETTE["text"]),
        title=dict(text=title, font=dict(size=19, family=FONT, color=PALETTE["primary"]),
                    x=0.02, xanchor="left") if title else None,
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        height=height,
        margin=dict(t=70 if title else 30, l=10, r=10, b=10),
        legend=dict(bgcolor="rgba(255,255,255,0.6)", bordercolor=PALETTE["grid"], borderwidth=1),
        hoverlabel=dict(bgcolor="white", font_size=13, font_family=FONT),
    )
    fig.update_xaxes(gridcolor=PALETTE["grid"], zerolinecolor=PALETTE["grid"])
    fig.update_yaxes(gridcolor=PALETTE["grid"], zerolinecolor=PALETTE["grid"])
    return fig


@st.cache_data
def load_data():
    """
    Load the happiness dataset and attach a cleaned GDP field.

    DATA QUALITY FINDING (surfaced to the user on the 'Data Quality' page):
    15 countries — all in Sub-Saharan Africa, plus Haiti — carry GDP_PerCapita
    values on a completely different numeric scale than the rest of the
    dataset (e.g. Senegal = 953 vs. Norway = 70.89). Left untreated, this
    single artifact flips the overall GDP-vs-Happiness correlation negative
    and would mislead a policy audience. We keep the ORIGINAL column
    untouched (GDP_PerCapita) for transparency, and add GDP_PerCapita_Adj, a
    corrected field (values > 150 divided by 100, which brings every affected
    country back into the same 0-100 ("$'000s") range as its regional peers)
    for any analysis that depends on GDP scale.

    NOTE: the threshold is 150, not 100 — Luxembourg sits at 100.74, which is
    a genuinely high (correct) value for one of the world's richest countries
    per capita, not a data error. A naive ">100" rule would misclassify it as
    one of the poorest countries in the dataset, which is exactly the kind of
    second-order mistake this check exists to catch.
    """
    df = pd.read_csv(DATA_PATH)

    # Flag and correct the scale anomaly
    df["GDP_Scale_Flag"] = df["GDP_PerCapita"] > 150
    df["GDP_PerCapita_Adj"] = np.where(
        df["GDP_Scale_Flag"], df["GDP_PerCapita"] / 100, df["GDP_PerCapita"]
    )

    return df


def kpi_card(label, value, delta=None, help_text=None):
    st.metric(label, value, delta=delta, help=help_text)
