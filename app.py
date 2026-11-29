# Author: Ana Clara Fernandes, Annie Larson
# OPAN 3257 Part 2 - Team 1 - Track H (Inside Airbnb, Washington, D.C.)
# Streamlit dashboard. Reads data/metrics.csv (columns: metric, label, value),
# which is exported by section 5 of the notebook.

from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

st.set_page_config(page_title="D.C. Airbnb Supply & Demand", page_icon="🏠", layout="wide")

DATA_PATH = Path(__file__).parent / "data" / "metrics.csv"


@st.cache_data
def load_metrics(path):
    df = pd.read_csv(path)
    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    return df


# ---------- Header ----------
st.title("Washington, D.C. Airbnb: Where Is Supply Tight?")
st.caption(
    "Team 1 · Ana Clara Fernandes & Annie Larson · OPAN 3257 · "
    "Data: Inside Airbnb (Washington, D.C., scraped 2026-09-19), CC BY 4.0."
)

if not DATA_PATH.exists():
    st.error("data/metrics.csv was not found. Add the file exported from the notebook to the data/ folder.")
    st.stop()

metrics = load_metrics(DATA_PATH)
kpis = metrics[metrics["metric"] == "kpi"]
ranking = metrics[metrics["metric"] == "ranking"][["label", "value"]]
trend = metrics[metrics["metric"] == "trend"][["label", "value"]]

st.info(
    "**How to read this:** a night is counted as *unavailable* when it is not open for booking "
    "(a guest booking or a host block). We use the share of unavailable nights over the next 90 days "
    "as our measure of how tight supply is."
)

# ---------- Metric 1: headline KPIs ----------
st.subheader("Headline numbers")
if len(kpis) > 0:
    cols = st.columns(len(kpis))
    for col, (_, row) in zip(cols, kpis.iterrows()):
        col.metric(row["label"], f"{row['value']:,.1f}")

st.divider()

left, right = st.columns(2)

# ---------- Metric 2: neighborhood ranking (bar chart) ----------
with left:
    st.subheader("Most supply-constrained neighborhoods")
    st.caption("Share of nights unavailable, next 90 days (neighborhoods with 30+ listings).")
    max_n = max(len(ranking), 1)
    top_n = st.slider("Neighborhoods to show", min_value=1, max_value=max_n, value=min(10, max_n))
    shown = ranking.sort_values("value", ascending=False).head(top_n)
    bars = (
        alt.Chart(shown)
        .mark_bar()
        .encode(
            x=alt.X("value:Q", title="% of nights unavailable"),
            y=alt.Y("label:N", sort="-x", title=None),
            tooltip=["label", alt.Tooltip("value:Q", format=".1f")],
        )
    )
    st.altair_chart(bars, use_container_width=True)

# ---------- Metric 3: weekly trend (line chart) ----------
with right:
    st.subheader("Unavailability over the next 90 days")
    st.caption("Share of listing-nights unavailable, by week. The first and last weeks may be partial.")
    t = trend.copy()
    t["label"] = pd.to_datetime(t["label"], errors="coerce")
    t = t.dropna(subset=["label"]).sort_values("label")
    line = (
        alt.Chart(t)
        .mark_line(point=True)
        .encode(
            x=alt.X("label:T", title="Week starting"),
            y=alt.Y("value:Q", title="% of nights unavailable", scale=alt.Scale(zero=False)),
            tooltip=[alt.Tooltip("label:T", title="Week"), alt.Tooltip("value:Q", format=".1f")],
        )
    )
    st.altair_chart(line, use_container_width=True)

st.divider()

# ---------- Recommendations ----------
st.subheader("Recommendations for the COO")
st.markdown(
    """
**1. Prioritize host acquisition in the tightest neighborhoods.**
Capitol Hill (48.8% of nights unavailable), Shaw (43.5%), Union Station (43.1%) and Dupont Circle (42.4%)
all sit above the citywide rate of 39.7%. *Success metric: new active listings in these areas; direction: up.*

**2. Help regular hosts reach Superhost status.**
Superhost entire homes are about 46.2% unavailable versus 38.7% for regular hosts, and Superhosts earn far more
reviews. In 23 of 31 neighborhoods Superhosts fill more of their calendar, so converting regular hosts adds
effective supply without new listings. *Success metric: Superhost share and reviews per listing; direction: up.*

**3. Treat budget listings as the most supply-constrained segment.**
The cheapest quartile of entire homes is 45.0% unavailable, falling to about 33% in the higher quartiles,
so low-priced supply is the scarcest. *Success metric: unavailability in the lowest price quartile; direction: down.*

**Caveats:** an unavailable night can be a booking *or* a host block, so our figures are an upper bound on true
occupancy. The data is a single scrape of future calendars, not a history of confirmed stays.
"""
)
