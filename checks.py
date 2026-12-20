"""Consistency checks for Supplementary Figure S7 and main-text Figure 15.

Reads figure_S7_points.csv, figure_S7_axes.csv and figure_S7_boxes.csv (from
extract_figure_points.py) and the generating constants in replay.py. Observations 1-3 use the
published dots only; 4-6 use the NumPy stream as well.
"""
import csv

import numpy as np

from replay import ROWS, N

TOL_PT = 0.002


def load():
    axes = {r["panel"]: r for r in csv.DictReader(open("figure_S7_axes.csv"))}
    pts = {}
    for r in csv.DictReader(open("figure_S7_points.csv")):
        pts.setdefault((r["panel"], r["box"]), []).append(float(r["value"]))
    boxes = list(csv.DictReader(open("figure_S7_boxes.csv")))
    return axes, {k: np.array(v) for k, v in pts.items()}, boxes


def obs1_boxes(axes, pts, boxes):
    """Box-plot elements against statistics of the box's own 500 dots."""
    print("1. Box-plot elements of Figure S7 recomputed from the plotted dots "
          f"(agreement within {TOL_PT} pt on the page):")
    names = ["Q1 (box bottom)", "Q3 (box top)", "median (solid black line)", "mean (dashed red line)",
             "lower whisker end", "upper whisker end", "outlier circles (count and heights)"]
    agree = [0] * len(names)
    for b in boxes:
        v = pts[(b["panel"], b["box"])]
        tol = TOL_PT * abs(float(axes[b["panel"]]["c1"]))
        q1, med, q3 = np.percentile(v, [25, 50, 75])
        iqr = q3 - q1
        lo = v[v >= q1 - 1.5 * iqr].min()
        hi = v[v <= q3 + 1.5 * iqr].max()
        out = np.sort(v[(v < lo) | (v > hi)])
        drawn = np.sort([float(x) for x in b["outlier_circles"].split()]) if b["outlier_circles"] else np.array([])
        checks = [abs(q1 - float(b["q1"])) <= tol, abs(q3 - float(b["q3"])) <= tol,
                  abs(med - float(b["solid_line"])) <= tol, abs(v.mean() - float(b["dashed_line"])) <= tol,
                  abs(lo - float(b["whisker_low"])) <= tol, abs(hi - float(b["whisker_high"])) <= tol,
                  len(out) == len(drawn) and bool(np.all(np.abs(out - drawn) <= tol))]
        for i, c in enumerate(checks):
            agree[i] += c
    for n, a in zip(names, agree):
        print(f"   {n}: {a} of {len(boxes)} boxes")
    print(f"   outlier circles drawn in all: {sum(int(b['n_outlier_circles']) for b in boxes)}")


def obs2_annotations(axes, pts):
    """The annotated mu and sigma against the mean and SD of each box's dots."""
    print("2. Annotated mu / sigma of each Figure S7 panel against the mean and SD (ddof=0) of its dots:")
    hits = {"Cadence MC": 0, "Python": 0}
    for panel, ax in axes.items():
        mu, sd = ax["mu_annotated"], ax["sigma_annotated"]
        dm = len(mu.split(".")[1]) if "." in mu else 0
        ds = len(sd.split(".")[1]) if "." in sd else 0
        row = []
        for box in ("Cadence MC", "Python"):
            v = pts[(panel, box)]
            m, s = round(v.mean(), dm), round(v.std(), ds)
            ok = abs(m - float(mu)) < 1e-9 and abs(s - float(sd)) < 1e-9
            hits[box] += ok
            row.append(f"{box} {m:.{dm}f} / {s:.{ds}f}{' =' if ok else ''}")
        print(f"   {panel} {ax['title']}: annotated {mu} / {sd}; " + "; ".join(row))
    print(f"   annotation equals the Cadence MC dots' mean and SD in {hits['Cadence MC']} of {len(axes)} panels, "
          f"the Python dots' in {hits['Python']} of {len(axes)}")


def obs3_shared_constants():
    """Panels where both boxes were drawn with the same mean and SD."""
    same, diff = [], []
    for row, params in ROWS:
        for title, cad, py in params:
            (same if cad == py else diff).append(f"{row} {title}")
    print(f"3. Both boxes drawn with the same mean and SD (replay.py constants): {len(same)} of {len(same) + len(diff)} panels.")
    print("   Different constants: " + ", ".join(diff))


# Constants in the authors' code repository linked from the supplement (code.umd.edu,
# sshah389/mixed-signal-snns, main branch, commit 0bbf0e9), converted to the figure's units.
# Each entry: (row, panel title, file, quoted line, mean, sd)
AUTHOR_CODE = [
    ("a", "Cmem Mismatch", "standardLIF.py", "mu_Cmem,  sigma_Cmem  = 505.5e-15, 245.5e-18", 505.5, 0.2455),
    ("a", "Vth Mismatch", "standardLIF.py", "mu_Vthr,  sigma_Vthr  = 0.5335,     5.398e-3", 533.5, 5.398),
    ("a", "gleak Mismatch", "standardLIF.py", "mu_Gleak, sigma_Gleak = 12.38e-9,   1.600e-9", 12.38, 1.6),
    ("b", "gleak Mismatch", "SchmittLIF.py", "mu_Gleak, sigma_Gleak = 76.54e-9,  20.01e-9 (sampled with std=sigma_Gleak * 0.48)", 76.54, 20.01 * 0.48),
    ("d", "Cmem Mismatch", "ah_neuron.py", "Cmem=440.59e-15 ... std=22.50e-15", 440.59, 22.5),
    ("d", "Cfb Mismatch", "ah_neuron.py", "Cfb=22.64e-15 ... std=1.150e-15", 22.64, 1.15),
    ("d", "Vth Mismatch", "ah_neuron.py", "comment: # V_th: mean=0.6V (or V_th_nominal), std=0.3686mV = 0.3686e-3V (the sampling line below it uses std=0.48110e-3)", None, 0.3686),
    ("e", "Vth Mismatch", "lif_neuron.py", "std=6.43e-3", None, 6.43),
    ("e", "Cmem Mismatch", "lif_neuron.py", "std=20.68e-15", None, 20.68),
    ("e", "Ileak,eff Mismatch", "lif_neuron.py", "std=2.272e-9", None, 2.272),
    ("e", "Iadap,eff Mismatch", "lif_neuron.py", "std=7.916e-9", None, 7.916),
]


def obs4_author_code():
    print("4. Generating constants against the authors' linked code (mean, sd in figure units):")
    const = {(row, t): (c, p) for row, params in ROWS for t, c, p in params}
    for row, title, f, line, m, s in AUTHOR_CODE:
        cad, py = const[(row, title)]
        def eq(spec):
            mean = "mean not in file" if m is None else ("mean equal" if abs(spec[0] - m) < 1e-9 else "mean differs")
            return mean + (", sd equal" if abs(spec[1] - s) < 1e-9 else ", sd differs")
        print(f"   ({row}) {title}: {f} `{line}` -> code {m}, {s:g}; Python box {py[0]}, {py[1]} ({eq(py)}); "
              f"Cadence MC box {cad[0]}, {cad[1]} ({eq(cad)})")


def obs5_figure15():
    """Main-text Figure 15 annotations (Axon-Hillock, Cadence MC box)."""
    print("5. Main-text Figure 15 (Axon-Hillock): annotated mu / sigma against a fresh np.random.seed(42) run of the")
    print("   row (d) Cadence MC recipe (Vth, Cmem, Cfb, ISI drawn in that order, 500 each, draws 0-1999):")
    d = dict((t, c) for t, c, p in ROWS[3][1])
    published = {"Vth Mismatch": ("481.10", "0.361"), "Cmem Mismatch": ("441.42", "22.042"),
                 "Cfb Mismatch": ("22.77", "1.170"), "ISI Changes": ("14.46", "0.545")}
    rs = np.random.RandomState(42)
    n_ok = 0
    for title, _, _ in ROWS[3][1]:
        a, b = d[title]
        v = a + b * rs.normal(size=N)
        mu, sd = published[title]
        m = f"{v.mean():.{len(mu.split('.')[1])}f}"
        s = f"{v.std():.{len(sd.split('.')[1])}f}"
        ok = (m, s) == (mu, sd)
        n_ok += ok
        print(f"   {title}: Figure 15 {mu} / {sd}; generated {m} / {s}{'  equal' if ok else ''}")
    z = np.random.RandomState(42).normal(size=200000)
    win = np.lib.stride_tricks.sliding_window_view(z, N)
    a, b = d["Cmem Mismatch"]
    hits = np.sum((np.round(a + b * win.mean(1), 2) == 441.42) & (np.round(b * win.std(1), 3) == 22.042))
    print(f"   {n_ok} of 4 annotation pairs equal. Cmem pair: {hits} of {len(win):,} start positions in the first "
          "200,000 draws give 441.42 / 22.042")


def obs6_control(axes):
    """Negative control: the same recipe from other seeds."""
    pts = {}
    for r in csv.DictReader(open("figure_S7_points.csv")):
        pts.setdefault((r["row"], r["title"], r["box"]), []).append(float(r["y_pt"]))
    panel_of = {}
    for r in csv.DictReader(open("figure_S7_points.csv")):
        panel_of[(r["row"], r["title"])] = r["panel"]
    res = []
    for seed in (0, 1, 41, 43, 123):
        rs = np.random.RandomState(seed)
        n = 0
        for row, params in ROWS:
            for bi in (0, 1):
                for title, cad, py in params:
                    spec = (cad, py)[bi]
                    v = rs.lognormal(spec[1], spec[2], N) if spec[0] == "lognormal" else rs.normal(spec[0], spec[1], N)
                    ax = axes[panel_of[(row, title)]]
                    y = (v - float(ax["c0"])) / float(ax["c1"])
                    n += int(np.sum(np.abs(y - np.array(pts[(row, title, ("Cadence MC", "Python")[bi])])) <= TOL_PT))
        res.append(f"seed {seed}: {n}")
    print("6. Control: the same program with other seeds reproduces this many of the 24,000 dot heights: " + "; ".join(res))


def main():
    axes, pts, boxes = load()
    obs1_boxes(axes, pts, boxes)
    obs2_annotations(axes, pts)
    obs3_shared_constants()
    obs4_author_code()
    obs5_figure15()
    obs6_control(axes)


if __name__ == "__main__":
    main()
