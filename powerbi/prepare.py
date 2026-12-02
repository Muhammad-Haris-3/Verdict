"""CSVs for the Power BI dashboard. Run from the repo root: python powerbi/prepare.py
Looks/threshold tables are the README figures (browser simulation, seed 42, 4,000 experiments).
The day-by-day curve is a Python re-run of the same A/A design (README defaults: 10% conversion,
400 visitors per day per arm, 28 days, daily looks, p < 0.05), 20,000 experiments.
"""
import csv, os
import numpy as np

OUT = "powerbi/data"
os.makedirs(OUT, exist_ok=True)


def write(name, header, rows):
    with open(f"{OUT}/{name}", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(header)
        w.writerows(rows)


write("looks.csv", ["schedule", "schedule_order", "looks", "false_pct"], [
    ["Once, at the end", 1, 1, 4.9], ["Every 14 days", 2, 2, 8.4], ["Every 7 days", 3, 4, 12.9],
    ["Every 4 days", 4, 7, 17.2], ["Every 2 days", 5, 14, 23.2], ["Every day", 6, 28, 28.6]])

write("thresholds.csv", ["looks", "looks_order", "source", "threshold"], [
    ["4 looks", 1, "Measured here", 0.0183], ["4 looks", 1, "Pocock (published)", 0.0182],
    ["7 looks", 2, "Measured here", 0.0121], ["7 looks", 2, "Pocock (published)", 0.0135],
    ["14 looks", 3, "Measured here", 0.0085], ["14 looks", 3, "Pocock (published)", 0.0090]])

# Re-run: cumulative share of A/A experiments that have shown p < 0.05 by each day.
rng = np.random.default_rng(42)
N, DAYS, N_DAY, P = 20_000, 28, 400, 0.10
a = rng.binomial(N_DAY, P, (N, DAYS)).cumsum(1)
b = rng.binomial(N_DAY, P, (N, DAYS)).cumsum(1)
n = N_DAY * np.arange(1, DAYS + 1)
pool = (a + b) / (2 * n)
z = np.abs(a - b) / n / np.sqrt(pool * (1 - pool) * 2 / n)
sig = z > 1.959964
first = np.where(sig.any(1), sig.argmax(1) + 1, 0)
cum = [(first[(first > 0)] <= d).sum() / N * 100 for d in range(1, DAYS + 1)]
write("daily.csv", ["day", "cum_false_pct", "new_false"],
      [[d, round(c, 2), int((first == d).sum())] for d, c in zip(range(1, DAYS + 1), cum)])
print(f"re-run daily looks: {cum[-1]:.1f}% false wins; end-only: {sig[:, -1].mean()*100:.1f}%")
