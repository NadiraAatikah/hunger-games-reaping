\# Hunger Games Reaping Simulator



A Python \& Streamlit project that models cumulative reaping slips (age + tesserae), runs a Monte Carlo simulation, and provides an interactive web calculator for estimating reaping odds.



\## Files

\- `simulate\_reaping.py` — Synthetic district generator and cumulative slip calculator.

\- `monte\_carlo.py` — Weighted Monte Carlo simulation comparing theoretical vs. simulated picks.

\- `app.py` — Interactive Streamlit form and odds visualization.



\## Run Locally

```bash

pip install numpy pandas streamlit

python simulate\_reaping.py

python monte\_carlo.py

streamlit run app.py



