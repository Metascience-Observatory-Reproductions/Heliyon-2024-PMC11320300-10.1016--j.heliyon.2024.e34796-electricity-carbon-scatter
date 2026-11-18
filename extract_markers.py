"""Read the marker positions of Fig. 3 (page 10) from the article PDF and write the transcription CSV.

Needs PyMuPDF (`pip install pymupdf`) and the article PDF at sources/10.1016--j.heliyon.2024.e34796.pdf.
The figure is vector graphics: 81 red '*' markers ("true value") and 81 blue 'o' markers
("simulated value"); in each series one marker is the legend's sample, the other 80 are data.
Positions are in PDF page points. Axes are calibrated from the plot's own tick marks:
x: 0 to 9e4 MWh between the tick centres 179.899 and 379.998 pt (ticks every 1e4);
y: 0 to 12e5 tCO2 between 652.1115 and 494.182 pt (ticks every 2e5).

Run:  python extract_markers.py   (not needed for replay.py or checks.py: the CSV is committed)
"""
import csv
from pathlib import Path

import fitz

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "10.1016--j.heliyon.2024.e34796.pdf"
OUT = HERE / "fig3_markers.csv"
X0, X1 = 179.899, 379.998          # page x of 0 and 9e4 MWh
Y0, Y1 = 652.1115, 494.182         # page y of 0 and 12e5 tCO2

page = fitz.open(PDF)[9]           # page 10
draws = page.get_drawings()
stars = [d for d in draws if d["type"] == "s" and d["color"][0] > 0.5]       # red '*', four line segments
circles = [d for d in draws if d["type"] == "s" and d["color"][0] < 0.1]     # blue 'o', four curves
assert len(stars) == len(circles) == 81
sx = [d["items"][0][1].x for d in stars]                      # centre x of the star
sy = [d["items"][1][1].y for d in stars]                      # centre y (the horizontal bar)
cx = [(d["rect"].x0 + d["rect"].x1) / 2 for d in circles]     # centre x of the circle
cy = [(d["rect"].y0 + d["rect"].y1) / 2 for d in circles]     # centre y of the circle
print(f"largest difference between a star's and its circle's x: {max(abs(a - b) for a, b in zip(sx, cx)):.4f} pt")
# the last marker of each series is the legend's sample (top right, inside the legend box)
rows = []
for i in range(80):
    rows.append({
        "marker": i + 1,
        "Electricity consumption/MWh": f"{(sx[i] - X0) / (X1 - X0) * 9e4:.1f}",
        "Total carbon emissions/tCO2 (true value)": f"{(Y0 - sy[i]) / (Y0 - Y1) * 12e5:.0f}",
        "Total carbon emissions/tCO2 (simulated value)": f"{(Y0 - cy[i]) / (Y0 - Y1) * 12e5:.0f}",
        "x_pt": f"{sx[i]:.4f}", "y_true_pt": f"{sy[i]:.4f}", "y_sim_pt": f"{cy[i]:.4f}",
    })
with open(OUT, "w", newline="") as f:
    w = csv.DictWriter(f, list(rows[0]))
    w.writeheader()
    w.writerows(rows)
print(f"wrote {OUT.name}: {len(rows)} data markers (legend sample excluded: x = {sx[80]:.1f} pt)")
