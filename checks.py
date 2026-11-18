"""Checks on Fig. 3 of PMC11320300 (Heliyon 2024) that need no generator beyond NumPy's stream.

1. What the figure holds: 80 data markers per series, x range, same x for both series.
2. The null: how many markers match *some* draw in an arbitrary window of 100 stream draws.
3. The 21 draws that no marker shows.
4. The paper's R^2 (0.9622) against the plotted points.
5. The y values against the same stream (no relation found).
6. Marker 80, the one x value not identified.

Run:  python checks.py      (numpy only)
"""

import csv
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / "fig3_markers.csv")))
col = lambda k: np.array([float(r[k]) for r in rows])
x = col("Electricity consumption/MWh")
yt = col("Total carbon emissions/tCO2 (true value)")
ys = col("Total carbon emissions/tCO2 (simulated value)")
u = np.random.RandomState(5489).random_sample(30000)
g = 500 + 87000 * u
SKIPPED = [2116, 2119, 2126, 2135, 2136, 2143, 2148, 2152, 2154, 2157, 2159, 2168, 2175, 2183,
           2191, 2192, 2195, 2198, 2202, 2204, 2213]
KEPT = [p for p in range(2115, 2215) if p not in SKIPPED]
TOL = 2.0

print("1. The figure (page 10): 80 data markers in each of the two series")
print(f"   electricity consumption: min {x.min():.0f}, max {x.max():.0f} MWh; "
      f"all inside [500, 87500]: {bool(((x >= 500) & (x <= 87500)).all())}")
print(f"   the paper's text: 'the electricity consumption, production output, and carbon emissions of the "
      f"company for the previous 12 months'; points plotted per series: {len(x)}")
b79, a79 = np.polyfit(u[KEPT], x[:79], 1)
print(f"   free fit of the 79 identified markers on their draws: x = {a79:.1f} + {b79:.1f}*u "
      f"(the constants used are 500 and 87000); largest difference with the round constants "
      f"{np.abs(x[:79] - (500 + 87000 * u[KEPT])).max():.2f} MWh")
print(f"   x range of the 79 identified markers in units of the draw: "
      f"{((x[:79] - 500) / 87000).min():.4f} to {((x[:79] - 500) / 87000).max():.4f}")

print("\n2. Chance level: markers matching any draw within a 100-draw window")
hits = []
for s in range(0, 29900, 100):
    w = g[s:s + 100]
    hits.append(int(sum(np.any(np.abs(w - v) <= TOL) for v in x)))
w0 = g[2115:2215]
n_true = int(sum(np.any(np.abs(w0 - v) <= TOL) for v in x))
others = [h for i, h in enumerate(hits) if i not in (21, 22)]   # windows starting at 2100 and 2200 overlap draws 2115-2214
print(f"   window of draws 2115-2214: {n_true} of 80 markers have a draw within {TOL} MWh")
print(f"   {len(others)} other windows of 100 draws (stream positions 0-29,999): "
      f"mean {np.mean(others):.2f}, max {max(others)} of 80")
print(f"   expected by chance: about {80 * 100 * 2 * TOL / 87000:.2f}")

print("\n3. The 100 draws 2115-2214 and the 21 that no marker shows")
print(f"   draws 2115-2214 give x from {g[2115:2215].min():.0f} to {g[2115:2215].max():.0f} MWh")
sk = g[SKIPPED]
print(f"   the 21 skipped draws would give x = {np.sort(sk).round(0).astype(int).tolist()}")
print(f"   of these, {int((sk < x.min()).sum())} would have fallen below the plotted minimum ({x.min():.0f} MWh)")
print(f"   skipped draws by position (offset from 2115): {[p - 2115 for p in SKIPPED]}")
print(f"   the 79 kept draws are in increasing order, in the order of markers 1-79: "
      f"{bool(all(np.abs(g[KEPT] - x[:79]) <= TOL))}")

print("\n4. The paper's coefficient of determination, R^2 = 0.9622 (Example analysis, 4.1)")
for name, y in (("true value", yt), ("simulated value", ys)):
    r2 = np.corrcoef(x, y)[0, 1] ** 2
    b, a = np.polyfit(x, y, 1)
    print(f"   {name:16s} linear fit of emissions on consumption: R^2 = {r2:.4f}, "
          f"slope {b:.2f} tCO2/MWh (n = 80)")
print("   neither plotted series gives 0.9622 by a linear fit; the paper does not say which fit it reports")

print("\n5. The y values against the same stream (any offset -2000 to +2000 draws from the x draws)")
pos = np.array(KEPT)
for name, y in (("true value", yt[:79]), ("simulated value", ys[:79])):
    res = y - np.polyval(np.polyfit(x[:79], y, 1), x[:79])
    best = max((abs(np.corrcoef(res, u[pos + k])[0, 1]), k) for k in range(-2000, 2001) if k != 0)
    ratio = max((abs(np.corrcoef(y / x[:79], u[pos + k])[0, 1]), k) for k in range(-2000, 2001) if k != 0)
    print(f"   {name:16s} residual vs draws: max |r| {best[0]:.2f} (offset {best[1]}); "
          f"emissions/consumption vs draws: max |r| {ratio[0]:.2f} (offset {ratio[1]})")
print("   no offset gives a correlation near 1: the y values are not an affine or noise-scaled image of these draws")

print("\n6. Marker 80 (x = %.1f MWh), the one x value no draw explains" % x[79])
cand = np.where(np.abs(g[:2215] - x[79]) <= TOL)[0]
print(f"   draws 0-2214 within {TOL} MWh of it: {cand.tolist()}")
cand = np.where(np.abs(g - x[79]) <= TOL)[0]
print(f"   draws 0-29,999 within {TOL} MWh of it: {cand.tolist()}")
