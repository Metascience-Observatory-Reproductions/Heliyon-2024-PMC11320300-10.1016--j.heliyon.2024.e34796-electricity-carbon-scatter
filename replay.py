"""Regenerate the x coordinates (electricity consumption) of the markers in Fig. 3 of Zhou et al.,
"Optimal operation of energy-intensive load considering electricity carbon market", Heliyon 2024
(DOI 10.1016/j.heliyon.2024.e34796, Europe PMC PMC11320300) from MATLAB's default random stream.

What is compared. Fig. 3 (page 10) is a scatter plot of "Total carbon emissions/tCO2" against
"Electricity consumption/MWh". The paper prints no numbers for it, only the plot, which is vector
graphics. fig3_markers.csv holds the position of each data marker read from the PDF
(extract_markers.py) and converted to data units with the plot's own tick marks. PDF coordinates
carry about 0.003 pt of scatter, i.e. about +-1.5 MWh on this axis, so "reproduced" here means
"within 2.0 MWh of the generator's value", not "equal at a printed precision".

MATLAB's `rand` at startup (equivalently `rng('default')`) is the Mersenne Twister seeded with 5489;
np.random.RandomState(5489).random_sample() gives the same doubles. `replay.m` is the MATLAB/Octave
version.

Run:  python replay.py      (needs only numpy; exits non-zero if any claimed marker fails)
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
TOL = 2.0                     # MWh, about 0.0044 pt on the page: the scatter of PDF coordinates

# --- the generating recipe ---------------------------------------------------------------
u = np.random.RandomState(5489).random_sample(2215)      # MATLAB: rng('default'); u = rand(2215, 1)
x = 500 + 87000 * u[2115:2215]                           # 100 draws: 500 + 87000*rand(100, 1)
SKIPPED = [2116, 2119, 2126, 2135, 2136, 2143, 2148, 2152, 2154, 2157, 2159, 2168, 2175, 2183,
           2191, 2192, 2195, 2198, 2202, 2204, 2213]     # the 21 draws that no marker shows
KEPT = [p for p in range(2115, 2215) if p not in SKIPPED]  # 79 draws, one per marker 1-79, in order
assert len(KEPT) == 79
generated = 500 + 87000 * u[KEPT]

# --- compare with the markers read from the figure ----------------------------------------
XCOL = "Electricity consumption/MWh"
rows = list(csv.DictReader(open(HERE / "fig3_markers.csv")))
published = np.array([float(r[XCOL]) for r in rows])
assert len(published) == 80, len(published)

out, n_ok = [], 0
for i, r in enumerate(rows):
    if i < len(KEPT):
        g, d = float(generated[i]), published[i] - generated[i]
        ok = abs(d) <= TOL
        n_ok += ok
        out.append({"marker": r["marker"], "stream_position": KEPT[i], "published": repr(float(published[i])),
                    "generated": repr(g), "diff": f"{d:.2e}"})
    else:
        out.append({"marker": r["marker"], "stream_position": "", "published": repr(float(published[i])),
                    "generated": "", "diff": ""})
with open(HERE / "compare.csv", "w", newline="") as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

d = np.abs(published[:79] - generated)
print("Fig. 3 markers 1-79: x = 500 + 87000*rand, draws 2115-2214 of the default stream (21 draws skipped)")
print(f"first draws: {u[0]:.4f} {u[1]:.4f}   (MATLAB's well-known first values 0.8147 0.9058)")
print(f"max |published - generated| = {d.max():.2f} MWh (tolerance {TOL} MWh), mean {d.mean():.2f} MWh")
print("first markers, published vs generated (MWh):")
for r in out[:5]:
    print(f"  marker {r['marker']:>2} (draw {r['stream_position']}): {float(r['published']):9.1f}  {float(r['generated']):12.4f}")
print(f"\n{n_ok} of 79 claimed markers reproduced within {TOL} MWh (80 data markers in the figure; "
      f"marker 80 not identified).")
sys.exit(0 if n_ok == 79 else 1)
