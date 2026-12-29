"""Overlay the generated values on Supplementary Figure S7 (Data_Sheet_1.pdf, page 7).

Left: the figure as published. Right: the same figure with
  - every dot that replay.py reproduces circled in red,
  - the generated value drawn as a black + at the dot's own x position and the y position
    of the generated value (same tick calibration as extract_figure_points.py),
  - dots that are not reproduced circled in grey (there are none),
  - each box labelled below the panel with its stream positions and mean + sd z.

Writes overlays/figure_S7_overlay.png. Needs PyMuPDF, NumPy and matplotlib.
Run extract_figure_points.py and replay.py first (replay.py writes compare.csv).
"""
import csv
from pathlib import Path

import fitz
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

from replay import ROWS, TOL_PT  # noqa: E402  (the generating constants, for the labels)

import fetch_sources

fetch_sources.fetch()   # downloads what this script reads into sources/, if it is not there

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "Data_Sheet_1.pdf"
OUT = HERE / "overlays"
ZOOM = 6  # render scale (pixels per pt)


def render(page, clip):
    pix = page.get_pixmap(matrix=fitz.Matrix(ZOOM, ZOOM), clip=clip)
    return np.frombuffer(pix.samples, np.uint8).reshape(pix.h, pix.w, pix.n)[..., :3]


def fmt(spec):
    if spec[0] == "lognormal":
        return f"lognormal(ln {np.exp(spec[1]):.3g}, {spec[2]:g})"
    return f"{spec[0]:g} + {spec[1]:g} z"


def main():
    OUT.mkdir(exist_ok=True)
    axes_csv = {r["panel"]: r for r in csv.DictReader(open(HERE / "figure_S7_axes.csv"))}
    pts = list(csv.DictReader(open(HERE / "figure_S7_points.csv")))
    cmp_ = {(r["panel"], r["box"], r["dot"]): r for r in csv.DictReader(open(HERE / "compare.csv"))}

    rep, other = [], []
    worst = 0.0
    for p in pts:
        c = cmp_.get((p["panel"], p["box"], p["dot"]))
        x, y = float(p["x_pt"]), float(p["y_pt"])
        if c is not None and abs(float(c["y_pt_generated"]) - y) <= TOL_PT:
            rep.append((x, y, float(c["y_pt_generated"])))
            worst = max(worst, abs(float(c["published"]) - float(c["generated"])))
        else:
            other.append((x, y))

    # label per box: stream positions and recipe
    spec = {(row, t): (c, py) for row, params in ROWS for t, c, py in params}
    labels = []
    for (panel, box), grp in _groups(cmp_.values()).items():
        ax = axes_csv[panel]
        positions = [int(r["stream_position"]) for r in grp]
        s = spec[(ax["row"], ax["title"])][0 if box == "Cadence MC" else 1]
        x = float(ax["xtick_cadence"] if box == "Cadence MC" else ax["xtick_python"])
        labels.append((x, float(ax["y1"]) + 7.6, f"draws {min(positions)}-{max(positions)}\n{fmt(s)}"))

    doc = fitz.open(PDF)
    page = doc[6]
    x0 = min(float(a["x0"]) for a in axes_csv.values()) - 22
    x1 = max(float(a["x1"]) for a in axes_csv.values()) + 4
    y0 = min(float(a["y0"]) for a in axes_csv.values()) - 32
    y1 = max(float(a["y1"]) for a in axes_csv.values()) + 14
    clip = fitz.Rect(x0, y0, x1, y1)
    img = render(page, clip)
    ext = [clip.x0, clip.x1, clip.y1, clip.y0]

    w_in = 9.0
    h_in = w_in * clip.height / clip.width
    fig, axs = plt.subplots(1, 2, figsize=(2 * w_in, h_in + 0.8), dpi=210)
    for ax in axs:
        ax.imshow(img, extent=ext, interpolation="lanczos")
        ax.set_xlim(clip.x0, clip.x1)
        ax.set_ylim(clip.y1, clip.y0)
        ax.axis("off")
    axs[0].set_title("Supplementary Figure S7 as published", fontsize=11)
    axs[1].set_title(f"Figure S7: {len(rep):,} of {len(pts):,} dots reproduced by NumPy "
                     "np.random.seed(42); np.random.normal()", fontsize=11)
    ax = axs[1]
    if other:
        ax.scatter([o[0] for o in other], [o[1] for o in other], s=5, facecolors="none",
                   edgecolors="0.55", linewidths=0.3)
    ax.scatter([r[0] for r in rep], [r[1] for r in rep], s=4.5, facecolors="none",
               edgecolors="#d62728", linewidths=0.25)
    ax.scatter([r[0] for r in rep], [r[2] for r in rep], s=1.6, marker="+", color="black", linewidths=0.2)
    for x, y, text in labels:
        ax.text(x, y, text, ha="center", va="top", fontsize=2.6, color="#b01c1c", linespacing=1.1)
    handles = [
        Line2D([], [], ls="", marker="o", mfc="none", mec="#d62728", label="published dot, reproduced"),
        Line2D([], [], ls="", marker="+", color="black", label="generated value (mean + sd z)"),
        Line2D([], [], ls="", marker="o", mfc="none", mec="0.55", label="published dot, not reproduced (none)"),
    ]
    fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 0.022), ncol=3, fontsize=8, frameon=False)
    fig.text(0.5, 0.008, f"max |published - generated| in this figure: {worst:.1e} axis units "
             f"(at most {TOL_PT} pt on the page)", ha="center", fontsize=7.5, color="0.3")
    fig.subplots_adjust(left=0.005, right=0.995, top=0.95, bottom=0.05, wspace=0.02)
    out = OUT / "figure_S7_overlay.png"
    fig.savefig(out)
    # store with a 256-colour palette to keep the file under 1 MB
    from PIL import Image
    Image.open(out).convert("RGB").quantize(colors=256, method=Image.Quantize.MEDIANCUT).save(out, optimize=True)
    plt.close(fig)
    print("wrote", sorted(p.name for p in OUT.glob("*.png")))


def _groups(rows):
    g = {}
    for r in rows:
        g.setdefault((r["panel"], r["box"]), []).append(r)
    return g


if __name__ == "__main__":
    main()
