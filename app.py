import numpy as np
import pandas as pd
import plotly.graph_objects as go
from simulate_reaping import calculate_cumulative_slips, generate_district
import streamlit as st

st.set_page_config(
    page_title="The Reaping — Odds & Simulation",
    page_icon="🏹",
    layout="wide",
)

st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,600&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@500&display=swap');

.block-container { max-width: 980px; padding-top: 2.5rem; padding-bottom: 4rem; }
html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
h1, .editorial-title {
    font-family: 'Fraunces', serif !important;
    letter-spacing: -0.02em;
    line-height: 1.08;
}

.hero-card {
    background: rgba(19, 23, 34, 0.78);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 14px;
    padding: 18px 20px;
}
.hero-label {
    font-size: 0.72rem;
    text-transform: uppercase;
    letter-spacing: 0.12em;
    color: #9CA3AF;
    margin-bottom: 6px;
}
.hero-value {
    font-family: 'JetBrains Mono', monospace;
    font-variant-numeric: tabular-nums;
    font-size: 1.85rem;
    font-weight: 500;
    color: #F9FAFB;
}
.hero-sub { font-size: 0.82rem; color: #9CA3AF; margin-top: 4px; }
.accent-dot { color: #E11D48; }
</style>
""",
    unsafe_allow_html=True,
)

st.markdown(
    "<div class='editorial-title' style='font-size:2.6rem;'>The Reaping"
    " Ledger<span class='accent-dot'>.</span></div>",
    unsafe_allow_html=True,
)
st.caption(
    "Weighted lottery & Monte Carlo model for cumulative age and tesserae"
    " entries."
)


@st.cache_data
def cached_district(n_kids: int) -> pd.DataFrame:
  return generate_district(int(n_kids))


with st.expander("Tribute & District Parameters", expanded=True):
  with st.form("reaping_form"):
    c1, c2, c3 = st.columns(3)
    name = c1.text_input("Name", value="Katniss")
    age = c2.number_input("Age", min_value=12, max_value=18, value=16)
    district_num = c3.selectbox("District", list(range(1, 13)), index=11)

    c4, c5, c6 = st.columns(3)
    social_class = c4.selectbox("Class", ["Merchant", "Working", "Seam"], index=2)
    family_size = c5.number_input("Household Size", 1, 10, 3)
    n_kids = c6.number_input("Pool Size (12–18)", 50, 5000, 450, step=50)

    tesserae = st.slider(
        "Tesserae / Year", 0, int(family_size), min(3, int(family_size))
    )
    st.form_submit_button("Compute Odds", type="primary")

district = cached_district(n_kids)
other_slips = int(district["slips"].sum())
user_slips = calculate_cumulative_slips(int(age), int(tesserae))
total_slips = other_slips + user_slips
single_pct = (user_slips / total_slips) * 100

survival = 1.0
curve_rows = []
for a in range(12, 19):
  s = calculate_cumulative_slips(a, int(tesserae))
  p = s / (other_slips + s)
  survival *= 1 - p
  curve_rows.append({"Age": a, "Slips": s, "OddsPct": p * 100})
lifetime_pct = (1 - survival) * 100

k1, k2, k3 = st.columns(3)
k1.markdown(
    f"<div class='hero-card'><div class='hero-label'>Cumulative"
    f" Slips</div><div class='hero-value'>{user_slips}</div><div"
    f" class='hero-sub'>{name} · District {district_num}</div></div>",
    unsafe_allow_html=True,
)
k2.markdown(
    f"<div class='hero-card'><div class='hero-label'>Single-Year"
    f" Odds</div><div class='hero-value'>{single_pct:.3f}%</div><div"
    f" class='hero-sub'>1 in {max(1, round(total_slips / user_slips)):,} of"
    f" {total_slips:,}</div></div>",
    unsafe_allow_html=True,
)
k3.markdown(
    f"<div class='hero-card'><div class='hero-label'>7-Year Exposure"
    f" (12–18)</div><div"
    f" class='hero-value'>{lifetime_pct:.2f}%</div><div class='hero-sub'>Assumes"
    f" {tesserae} tesserae/yr</div></div>",
    unsafe_allow_html=True,
)

st.write("")
tab_curve, tab_mc, tab_table = st.tabs(
    ["Compounding Risk", "Monte Carlo (10k)", "Ledger"]
)

curve_df = pd.DataFrame(curve_rows)
with tab_curve:
  fig = go.Figure()
  fig.add_trace(
      go.Scatter(
          x=curve_df["Age"],
          y=curve_df["OddsPct"],
          mode="lines+markers",
          line=dict(color="#E11D48", width=2.5),
          fill="tozeroy",
          fillcolor="rgba(225, 29, 72, 0.14)",
      )
  )
  fig.update_layout(
      paper_bgcolor="rgba(0,0,0,0)",
      plot_bgcolor="rgba(0,0,0,0)",
      margin=dict(l=10, r=10, t=20, b=10),
      xaxis=dict(title="Age", dtick=1, gridcolor="rgba(255,255,255,0.06)"),
      yaxis=dict(
          title="Single-Year Odds (%)", gridcolor="rgba(255,255,255,0.06)"
      ),
      height=340,
  )
  st.plotly_chart(fig, width="stretch")

with tab_mc:
  rng = np.random.default_rng(42)
  probs = district["slips"].to_numpy(dtype=float) / other_slips
  picks = rng.choice(len(district), size=10_000, p=probs)
  district_mc = district.assign(
      picks=np.bincount(picks, minlength=len(district))
  )
  by_class = (
      district_mc.groupby("social_class")["picks"]
      .sum()
      .reindex(["Merchant", "Working", "Seam"])
  )

  bar = go.Figure(
      go.Bar(
          x=by_class.index,
          y=by_class.values,
          marker_color=["#4B5563", "#9CA3AF", "#E11D48"],
      )
  )
  bar.update_layout(
      paper_bgcolor="rgba(0,0,0,0)",
      plot_bgcolor="rgba(0,0,0,0)",
      margin=dict(l=10, r=10, t=20, b=10),
      xaxis=dict(gridcolor="rgba(255,255,255,0.06)"),
      yaxis=dict(
          title="Picks in 10,000 Trials", gridcolor="rgba(255,255,255,0.06)"
      ),
      height=340,
  )
  st.plotly_chart(bar, width="stretch")

with tab_table:
  st.dataframe(
      curve_df.round({"OddsPct": 3}), width="stretch", hide_index=True
  )
