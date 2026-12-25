import numpy as np
import pandas as pd
from simulate_reaping import generate_district


def run_monte_carlo(
    district: pd.DataFrame, n_simulations: int = 10_000, seed: int = 42
) -> pd.DataFrame:
  rng = np.random.default_rng(seed)
  weights = district["slips"].to_numpy(dtype=float)
  probs = weights / weights.sum()

  # Draw 1 reaped kid per simulation
  picked_indices = rng.choice(len(district), size=n_simulations, p=probs)
  counts = np.bincount(picked_indices, minlength=len(district))

  results = district.copy()
  results["sim_picks"] = counts
  results["sim_prob_pct"] = (counts / n_simulations) * 100
  results["theory_prob_pct"] = probs * 100
  return results


if __name__ == "__main__":
  district = generate_district(450)
  sim = run_monte_carlo(district, n_simulations=10_000)

  summary = (
      sim.groupby("social_class")[
          ["slips", "theory_prob_pct", "sim_prob_pct", "sim_picks"]
      ]
      .agg({
          "slips": "mean",
          "theory_prob_pct": "sum",
          "sim_prob_pct": "sum",
          "sim_picks": "sum",
      })
      .rename(
          columns={
              "slips": "avg_slips",
              "theory_prob_pct": "class_theory_share_pct",
              "sim_prob_pct": "class_sim_share_pct",
              "sim_picks": "total_picks_10k",
          }
      )
  )
  print(summary.round(3))
