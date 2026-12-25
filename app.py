import numpy as np
import pandas as pd
from simulate_reaping import calculate_cumulative_slips, generate_district
import streamlit as st

st.set_page_config(page_title="Reaping Odds Calculator", layout="centered")
st.title("Hunger Games Reaping Odds Calculator")
st.write("Enter your details below to see your chances of being reaped.")

# Interactive form in the main page
with st.form("reaping_form"):
  col1, col2 = st.columns(2)
  with col1:
    name = st.text_input("Your Name", value="Katniss")
    age = st.number_input("Age (12–18)", min_value=12, max_value=18, value=16)
    district_num = st.selectbox("District (1–12)", list(range(1, 13)), index=11)
  with col2:
    social_class = st.selectbox(
        "Social Class", ["Merchant", "Working", "Seam"], index=2
    )
    family_size = st.number_input(
        "Family Size (people you feed)", min_value=1, max_value=10, value=3
    )
    n_kids = st.number_input(
        "Eligible Kids in Your Pool", min_value=50, max_value=5000, value=450
    )

  tesserae = st.number_input(
      "Tesserae Taken Per Year (0 up to family size)",
      min_value=0,
      max_value=int(family_size),
      value=min(3, int(family_size)),
  )

  submitted = st.form_submit_button("Calculate My Odds")

if submitted:
  district = generate_district(int(n_kids))
  user_slips = calculate_cumulative_slips(int(age), int(tesserae))
  other_slips = district["slips"].sum()
  total_slips = other_slips + user_slips
  single_year_pct = (user_slips / total_slips) * 100

  # Calculate cumulative lifetime odds from age 12 up to current age
  survival_prob = 1.0
  rows = []
  for a in range(12, 19):
    s = calculate_cumulative_slips(a, int(tesserae))
    p = s / (other_slips + s)
    survival_prob *= 1 - p
    rows.append({
        "Age": a,
        "Slips in Bowl": s,
        "Single-Year Odds (%)": round(p * 100, 3),
    })
  lifetime_pct = (1 - survival_prob) * 100

  st.success(f"Results for **{name}** — District {district_num}")

  m1, m2, m3 = st.columns(3)
  m1.metric("Your Slips in Bowl", f"{user_slips}")
  m2.metric("This Year's Odds", f"{single_year_pct:.3f}%")
  m3.metric("Cumulative 7-Year Odds (12–18)", f"{lifetime_pct:.2f}%")

  st.write(
      f"Out of **{total_slips:,} total slips** in the bowl, your name appears"
      f" **{user_slips} times** (~1 in {int(round(total_slips / user_slips))})."
  )

  df_curve = pd.DataFrame(rows)
  st.subheader("Your Odds Year by Year")
  st.line_chart(df_curve.set_index("Age")[["Single-Year Odds (%)"]])
  st.dataframe(df_curve, use_container_width=True, hide_index=True)
