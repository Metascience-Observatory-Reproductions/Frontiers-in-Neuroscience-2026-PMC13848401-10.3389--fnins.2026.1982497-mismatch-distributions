"""Regenerate the 24,000 dots of Supplementary Figure S7 with NumPy and compare them with the PDF.

Reads figure_S7_points.csv and figure_S7_axes.csv (written by extract_figure_points.py from
the supplementary PDF) and writes compare.csv. NumPy only; the legacy RandomState stream used
by np.random.seed / np.random.normal has not changed between NumPy versions.

A dot counts as reproduced when the generated value, placed on the page with the panel's own
tick calibration, lies within TOL_PT = 0.002 pt of the dot's centre (1/500 of a point; the
dots are 1.08 pt wide). Exit status 1 if any dot is not reproduced.
"""
import csv
import sys

import numpy as np

TOL_PT = 0.002
N = 500

# Draw order of the program, one list per figure row. For each parameter:
# (panel title as printed, Cadence MC (mean, sd), Python (mean, sd)).
# "lognormal" marks the one box drawn with np.random.lognormal(mean, sigma).
ROWS = [
    ("a", [("Cmem Mismatch", (505.5, 0.2455), (505.5, 0.2455)),
           ("Vth Mismatch", (533.5, 5.398), (533.5, 5.398)),
           ("gleak Mismatch", (12.38, 1.6), (12.38, 1.6)),
           ("ISI Changes", (5.516, 0.792), (5.96, 1.723))]),
    ("b", [("Vth Mismatch", (568.53, 4.223), (568.53, 4.223)),
           ("Cmem Mismatch", (505.51, 0.24), (505.51, 0.24)),
           ("gleak Mismatch", (78.71, 20.195), (76.54, 9.6)),
           ("ISI Changes", (2.06, 0.034), (2.17, 0.045))]),
    ("c", [("Cmem Mismatch", (210, 8), (210, 8)),
           ("Gating Caps Mismatch (Cn,Ck)", (107, 5), (106, 5)),
           ("INa Mismatch", (153.1, 0.3), (153.1, 0.3)),
           ("IK Mismatch", (163.7, 0.3), (163.7, 0.3)),
           ("gleak Mismatch", (42.34, 0.08), (42.34, 0.08)),
           ("ISI Changes", (8.8, 0.5), (8.8, 0.45))]),
    ("d", [("Vth Mismatch", (481.1, 0.3686), (481.1, 0.3686)),
           ("Cmem Mismatch", (440.7, 22.56), (440.59, 22.5)),
           ("Cfb Mismatch", (22.64, 1.159), (22.64, 1.15)),
           ("ISI Changes", (14.44, 0.5543), (14.42, 0.548))]),
    ("e", [("Vth Mismatch", (428, 6.43), (428, 6.43)),
           ("Cmem Mismatch", (413.5, 20.68), (413.5, 20.68)),
           ("Ileak,eff Mismatch", (21.14, 2.272), (21.14, 2.272)),
           ("Irfr,eff Mismatch", (5.635, 0.086), (5.635, 0.086)),
           ("Iadap,eff Mismatch", (20.64, 7.916), (20.64, 7.916)),
           ("ISI Changes", ("lognormal", np.log(1.9), 0.4), (2.6, 0.18))]),
]
JITTER_SD = 0.04  # horizontal spread of the dots around box positions 1 and 2


def draw(spec):
    if spec[0] == "lognormal":
        return np.random.lognormal(spec[1], spec[2], N)
    return np.random.normal(spec[0], spec[1], N)


def main():
    axes = {r["panel"]: r for r in csv.DictReader(open("figure_S7_axes.csv"))}
    points = {}
    for r in csv.DictReader(open("figure_S7_points.csv")):
        points.setdefault((r["row"], r["title"], r["box"]), []).append(r)

    # ---- the program: seed once, draw every box in order, then the jitter ----
    np.random.seed(42)
    generated = []  # (row, title, box, stream position of first draw, values, spec)
    pos = 0
    for row, params in ROWS:
        for box_index, box in ((1, "Cadence MC"), (2, "Python")):
            for title, cad, py in params:
                spec = cad if box_index == 1 else py
                generated.append((row, title, box, pos, draw(spec), spec))
                pos += N
    jitter = {}
    for row, params in ROWS:
        for title, cad, py in params:
            for box_index, box in ((1, "Cadence MC"), (2, "Python")):
                jitter[(row, title, box)] = (pos, np.random.normal(box_index, JITTER_SD, N))
                pos += N

    # ---- compare ----
    out = []
    n_y = n_x = n_total = 0
    worst_pt = 0.0
    per_row = {}
    for row, title, box, start, values, spec in generated:
        pts = points[(row, title, box)]
        assert len(pts) == N, (row, title, box, len(pts))
        panel = pts[0]["panel"]
        ax = axes[panel]
        c0, c1 = float(ax["c0"]), float(ax["c1"])
        xt1, xt2 = float(ax["xtick_cadence"]), float(ax["xtick_python"])
        jstart, jvals = jitter[(row, title, box)]
        for i, (p, v, xv) in enumerate(zip(pts, values, jvals)):
            y_pt = float(p["y_pt"])
            pub = float(p["value"])
            gen_y_pt = (v - c0) / c1
            ok_y = abs(gen_y_pt - y_pt) <= TOL_PT
            x_pt = float(p["x_pt"])
            pub_x = 1 + (x_pt - xt1) / (xt2 - xt1)
            gen_x_pt = xt1 + (xv - 1) * (xt2 - xt1)
            ok_x = abs(gen_x_pt - x_pt) <= TOL_PT
            n_y += ok_y
            n_x += ok_x
            n_total += 1
            worst_pt = max(worst_pt, abs(gen_y_pt - y_pt))
            per_row.setdefault(row, [0, 0])
            per_row[row][0] += ok_y
            per_row[row][1] += 1
            d = pub - v
            dx = pub_x - xv
            out.append({
                "panel": panel, "parameter": title, "box": box, "dot": p["dot"],
                "stream_position": start + i, "jitter_stream_position": jstart + i,
                "published": repr(pub), "generated": repr(float(v)),
                "diff": "0" if d == 0 else f"{d:.2e}",
                "y_pt_published": p["y_pt"], "y_pt_generated": repr(float(gen_y_pt)),
                "x_published": repr(pub_x), "x_generated": repr(float(xv)),
                "x_diff": "0" if dx == 0 else f"{dx:.2e}",
            })

    with open("compare.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)

    print("Supplementary Figure S7 (Data_Sheet_1.pdf, page 7): NumPy np.random.seed(42),")
    print(f"500 np.random.normal(mean, sd) draws per box (one box np.random.lognormal), draws 0-{pos // 2 - 1};")
    print(f"horizontal jitter draws {pos // 2}-{pos - 1}")
    for row in per_row:
        print(f"  row ({row}): {per_row[row][0]} of {per_row[row][1]} dot heights reproduced")
    print(f"largest |page y - generated y|: {worst_pt:.1e} pt (tolerance {TOL_PT} pt)")
    print(f"horizontal jitter: {n_x} of {n_total} dot x positions reproduced (box position + normal(0, {JITTER_SD}))")
    print(f"{n_y} of {n_total} plotted dot heights in Figure S7 reproduced")
    sys.exit(0 if n_y == n_total and n_x == n_total else 1)


if __name__ == "__main__":
    main()
