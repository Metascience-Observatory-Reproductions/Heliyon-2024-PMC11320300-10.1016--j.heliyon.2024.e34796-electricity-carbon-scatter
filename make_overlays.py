"""Overlay the generated x values on Figure 3 (page 10) of the article PDF.

Left: the figure as published. Right: the same figure with
  - a red ring around every marker whose x position replay.py reproduces (the red star and the blue
    circle of a marker share one x, so both get a ring),
  - a black + at the generated value (500 + 87000 * rand, draws 2115-2214 of MATLAB's default stream,
    21 draws not shown) at the marker's own y position and the generated value's x position,
  - a grey ring around every marker that is not reproduced (marker 80),
  - a label with the stream positions and constants.

Note: the true-value star of marker 26 (x = 85,634 MWh) lies under the legend box and is not visible in the
published figure; it is still a vector marker of the PDF and is marked here.

Writes overlays/figure_3_overlay.png and overlays/figure_3_zoom_low_x.png. Needs PyMuPDF, NumPy and
matplotlib. Run replay.py first: it writes compare.csv. Marker positions come from fig3_markers.csv.
"""
import csv
from pathlib import Path

import fitz
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "10.1016--j.heliyon.2024.e34796.pdf"
OUT = HERE / "overlays"
ZOOM = 6          # render scale (pixels per pt)
PAGE = 9          # page 10, 0-based
TOL = 2.0         # MWh, the tolerance replay.py uses
XCOL = "Electricity consumption/MWh"
LABEL = "draws 2115-2214 (21 not shown)\n500 + 87000 u"
TITLE = "Figure 3: {n} of {m} markers reproduced by MATLAB rng('default'); rand()"


def render(page, clip):
    pix = page.get_pixmap(matrix=fitz.Matrix(ZOOM, ZOOM), clip=clip)
    return np.frombuffer(pix.samples, np.uint8).reshape(pix.h, pix.w, pix.n)[..., :3]


def main():
    OUT.mkdir(exist_ok=True)
    pts = list(csv.DictReader(open(HERE / "fig3_markers.csv")))
    cmp_ = {r["marker"]: r for r in csv.DictReader(open(HERE / "compare.csv"))}
    x_pt = np.array([float(r["x_pt"]) for r in pts])
    pub = np.array([float(r[XCOL]) for r in pts])
    a, b = np.polyfit(pub, x_pt, 1)                       # page x (pt) = a * value + b
    rows = []
    for r in pts:
        c = cmp_[r["marker"]]
        ok = c["generated"] != "" and abs(float(c["diff"])) <= TOL
        rows.append({"x": float(r["x_pt"]), "ys": [float(r["y_true_pt"]), float(r["y_sim_pt"])], "ok": ok,
                     "gen": float(c["generated"]) if ok else None, "diff": float(c["diff"]) if ok else None})
    rep = [r for r in rows if r["ok"]]
    other = [r for r in rows if not r["ok"]]
    for r in rep:
        r["x_gen"] = a * r["gen"] + b

    page = fitz.open(PDF)[PAGE]
    # crop: the whole figure (axes, tick labels, legend, axis titles), without the caption
    clip = fitz.Rect(150, 479, 405, 678)
    img = render(page, clip)
    ext = [clip.x0, clip.x1, clip.y1, clip.y0]

    def pair(rs, key="x"):
        return [r[key] for r in rs for _ in (0, 1)], [y for r in rs for y in r["ys"]]

    def draw(ax, rs, oth, disp_pt_per_pt, ring_pt=9.5, plus_pt=5):
        # marker sizes are given in page points and converted to matplotlib's points^2
        s_ring, s_plus = (ring_pt * disp_pt_per_pt) ** 2, (plus_pt * disp_pt_per_pt) ** 2
        ax.scatter(*pair(oth), s=s_ring, facecolors="none", edgecolors="0.45", linewidths=0.8)
        ax.scatter(*pair(rs), s=s_ring, facecolors="none", edgecolors="#d62728", linewidths=0.8)
        gx, gy = pair(rs, "x_gen")
        ax.scatter(gx, gy, s=s_plus, marker="+", color="black", linewidths=0.8)

    w_in = 7.0 * clip.width / clip.height + 0.4
    fig, axes = plt.subplots(1, 2, figsize=(2 * w_in, 7.4), dpi=170)
    for ax in axes:
        ax.imshow(img, extent=ext, interpolation="lanczos")
        ax.set_xlim(clip.x0, clip.x1)
        ax.set_ylim(clip.y1, clip.y0)
        ax.axis("off")
    axes[0].set_title("Figure 3 as published", fontsize=11)
    axes[1].set_title(TITLE.format(n=len(rep), m=len(rows)), fontsize=10)
    draw(axes[1], rep, other, 0.84 * 7.4 * 72 / clip.height, ring_pt=6.5, plus_pt=3.5)
    # label in the empty top-left corner of the plot area
    axes[1].annotate(LABEL, (clip.x0 + 62, 505), ha="left", va="center", fontsize=6.5, color="#d62728",
                     bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="#d62728", lw=0.5, alpha=0.95))
    handles = [
        Line2D([], [], ls="", marker="o", mfc="none", mec="#d62728", label="published marker (star and circle), reproduced"),
        Line2D([], [], ls="", marker="+", color="black", label="generated value (x position)"),
        Line2D([], [], ls="", marker="o", mfc="none", mec="0.55", label="published marker, not reproduced"),
    ]
    fig.legend(handles=handles, loc="lower center", ncol=3, fontsize=8, frameon=False)
    mx = max(abs(r["diff"]) for r in rep)
    fig.text(0.5, 0.045, f"max |published - generated| in this figure: {mx:.2f} MWh (axis 0-90,000 MWh)",
             ha="center", fontsize=8, color="0.3")
    fig.subplots_adjust(left=0.01, right=0.99, top=0.94, bottom=0.1, wspace=0.03)
    fig.savefig(OUT / "figure_3_overlay.png")
    plt.close(fig)

    # close-up of the dense lower-left part (markers 1-20 by x), to show the crosses sit on the markers
    low = sorted(rep, key=lambda r: r["x"])[:22]
    zx = [r["x"] for r in low]
    zy = [y for r in low for y in r["ys"]]
    zw = max(zx) + 8 - (min(zx) - 8)
    zc = fitz.Rect(min(zx) - 8, min(zy) - 8, max(zx) + 8, max(zy) + 8)
    zimg = render(page, zc)
    fz, axz = plt.subplots(figsize=(6, 6 * zc.height / zc.width + 0.6), dpi=200)
    axz.imshow(zimg, extent=[zc.x0, zc.x1, zc.y1, zc.y0], interpolation="lanczos")
    inside = lambda rs: [r for r in rs if zc.x0 <= r["x"] <= zc.x1]
    draw(axz, inside(rep), inside(other), 6 * 72 * 0.9 / zw, ring_pt=5.2, plus_pt=3)
    axz.set_xlim(zc.x0, zc.x1)
    axz.set_ylim(zc.y1, zc.y0)
    axz.axis("off")
    axz.set_title("Figure 3, close-up of the 22 markers with the smallest x\n"
                  "red ring = published marker, black + = generated value (500 + 87000 u)", fontsize=8)
    fz.tight_layout()
    fz.savefig(OUT / "figure_3_zoom_low_x.png")
    plt.close(fz)
    print("wrote", sorted(p.name for p in OUT.glob("*.png")), f"{len(rep)} of {len(rows)} markers")


if __name__ == "__main__":
    main()
