import numpy as np
import pandas as pd

# Set a random seed so your results are reproducible
rng = np.random.default_rng(42)


def calculate_cumulative_slips(age: int, tesserae_per_year: int) -> int:
  """
    Cumulative slips in the bowl from age 12 up to `age`.
    Uses the simplified constant-tesserae formula: (age - 11) * (1 + t)
    Plus the age-incrementing base slips if you want exact book rules.
    Let's use the exact book stacking rule:
      - Base age slips: 1 at 12, +2 at 13, ..., +(age-11) at `age`
      - Tesserae slips: `tesserae_per_year` added every year from 12 to `age`
    """
  years_in_bowl = age - 11
  base_age_slips = sum(range(1, years_in_bowl + 1))
  tesserae_slips = years_in_bowl * tesserae_per_year
  return base_age_slips + tesserae_slips


def generate_district(n_kids: int = 450) -> pd.DataFrame:
  ages = rng.integers(12, 19, size=n_kids)  # 12 to 18 inclusive
  classes = rng.choice(
      ["Merchant", "Working", "Seam"], size=n_kids, p=[0.20, 0.30, 0.50]
  )

  tesserae = []
  for c in classes:
    if c == "Merchant":
      tesserae.append(0)
    elif c == "Working":
      tesserae.append(int(rng.integers(1, 3)))  # 1 or 2
    else:
      tesserae.append(int(rng.integers(3, 6)))  # 3, 4, or 5

  slips = [calculate_cumulative_slips(a, t) for a, t in zip(ages, tesserae)]

  df = pd.DataFrame({
      "kid_id": range(1, n_kids + 1),
      "age": ages,
      "social_class": classes,
      "tesserae_per_year": tesserae,
      "slips": slips,
  })
  return df


if __name__ == "__main__":
  district = generate_district(450)
  total_slips = district["slips"].sum()
  district["reaping_prob_pct"] = (district["slips"] / total_slips) * 100

  print(f"Total kids: {len(district)}")
  print(f"Total slips in bowl: {total_slips}\n")
  print(district.head(10).to_string(index=False))
  print("\nAverage single-year odds by class:")
  print(
      district.groupby("social_class")[["slips", "reaping_prob_pct"]]
      .mean()
      .round(3)
  )
