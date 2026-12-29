"""Read every plotted dot of Supplementary Figure S7 (page 7 of Data_Sheet_1.pdf).

Writes:
  figure_S7_points.csv  one row per dot, in the order the PDF draws them:
                        panel, box (Cadence MC / Python), dot number within the box,
                        x and y of the dot centre in PDF points (y down the page),
                        and the y value in axis units from the panel's own ticks.
  figure_S7_axes.csv    one row per panel: frame, tick calibration (value = c0 + c1 * y_pt),
                        the x positions of the two category ticks ("Cadence MC" = 1, "Python" = 2),
                        title, axis label and the annotated mu / sigma.
  figure_S7_boxes.csv   one row per box: the drawn box (Q1, Q3), whisker ends, the solid black
                        line, the dashed red line and the open outlier circles, in axis units.

The axis calibration uses only the panel's labelled y ticks (tick mark positions and their
printed labels); nothing is fitted to the dots.
"""
import csv
import re

import fitz  # PyMuPDF
import numpy as np

import fetch_sources

fetch_sources.fetch()   # downloads what this script reads into sources/, if it is not there

PDF = "sources/Data_Sheet_1.pdf"
PAGE = 7  # 1-based

RED = (0.6902, 0.2275, 0.1804)   # "Cadence MC" dots
BLUE = (0.1098, 0.3098, 0.4510)  # "Python" dots (approximate, checked below)


def close(c1, c2, tol=0.01):
    return c1 is not None and len(c1) == 3 and all(abs(a - b) < tol for a, b in zip(c1, c2))


def main():
    doc = fitz.open(PDF)
    page = doc[PAGE - 1]
    drawings = page.get_drawings()
    words = page.get_text("words")

    # Axes frames: the white background rectangle of each panel.
    frames = [g["rect"] for g in drawings
              if g["type"] == "f" and g.get("fill") == (1.0, 1.0, 1.0)
              and len(g["items"]) == 1 and 50 < g["rect"].width < 200]
    frames.sort(key=lambda r: (round(r.y0), r.x0))
    assert len(frames) == 24, len(frames)

    # Row letters (a)-(e), from the row headings.
    row_heads = sorted([w for w in words if re.fullmatch(r"\([a-e]\)", w[4])], key=lambda w: w[1])
    row_heads = [(w[4][1], w[1]) for w in row_heads]

    # Dots: small filled circles (8 path segments, about 1.08 pt wide).
    dots = [g for g in drawings if g["type"] == "f" and len(g["items"]) == 8
            and g["rect"].width < 1.2 and g.get("fill")]
    colours = sorted({tuple(round(c, 4) for c in g["fill"]) for g in dots})
    assert len(colours) == 2, colours

    # Y tick marks: short horizontal strokes just left of each frame.
    tick_marks = []
    for g in drawings:
        if len(g["items"]) == 1 and g["items"][0][0] == "l":
            a, b = g["items"][0][1], g["items"][0][2]
            if abs(a.y - b.y) < 1e-6 and 1.0 < abs(a.x - b.x) < 2.0:
                tick_marks.append((min(a.x, b.x), max(a.x, b.x), a.y))

    num = re.compile(r"^-?\d+(\.\d+)?$")
    axes_rows, point_rows, box_rows = [], [], []
    col_in_row = {}
    for fr in frames:
        row = [r for r, y in row_heads if y < fr.y0][-1]
        col_in_row[row] = col_in_row.get(row, 0) + 1
        panel = f"{row}{col_in_row[row]}"

        # ticks belonging to this frame: right end on the frame's left edge
        tks = [t for t in tick_marks if abs(t[1] - fr.x0) < 0.05 and fr.y0 - 0.5 <= t[2] <= fr.y1 + 0.5]
        # labels: numeric words left of the frame
        labs = [w for w in words if num.match(w[4]) and fr.x0 - 15 < w[2] <= fr.x0 - 0.5
                and fr.y0 - 4 < (w[1] + w[3]) / 2 < fr.y1 + 4]
        pairs = []
        for w in labs:
            yc = (w[1] + w[3]) / 2
            t = min(tks, key=lambda t: abs(t[2] - yc))
            assert abs(t[2] - yc) < 1.0, (panel, w)
            pairs.append((float(w[4]), t[2], w[4]))
        pairs.sort(key=lambda p: p[1])
        vals = np.array([p[0] for p in pairs])
        ys = np.array([p[1] for p in pairs])
        c1, c0 = np.polyfit(ys, vals, 1)
        tick_resid = float(np.max(np.abs(c0 + c1 * ys - vals)))

        # x category ticks: short vertical strokes just below the frame
        xt = sorted(g["rect"].x0 for g in drawings if g["type"] == "fs" and len(g["items"]) == 1
                    and abs(g["rect"].y0 - fr.y1) < 0.05 and g["rect"].width < 1e-6
                    and fr.x0 < g["rect"].x0 < fr.x1)
        assert len(xt) == 2, (panel, xt)

        # title: words just above the frame
        title = " ".join(w[4] for w in sorted(
            [w for w in words if fr.y0 - 12 < w[3] <= fr.y0 and w[0] >= fr.x0 - 20 and w[2] <= fr.x1 + 20],
            key=lambda w: w[0]))
        # annotation box: mu and sigma
        ann = [w[4] for w in words if fr.x0 < w[0] < fr.x1 and fr.y0 < w[1] < fr.y1 and w[4].startswith("=")]
        mu, sigma = (ann + ["", ""])[:2]
        # y-axis label: rotated words left of the tick labels
        ylab = " ".join(w[4] for w in sorted(
            [w for w in words if fr.x0 - 25 < w[0] < min(l[0] for l in labs) - 0.5
             and fr.y0 < w[1] < fr.y1], key=lambda w: -w[1]))

        ylab = ylab.replace("( s)", "(\u00b5s)")  # the text layer drops the micro sign
        axes_rows.append(dict(panel=panel, row=row, title=title, y_label=ylab,
                              mu_annotated=mu.lstrip("="), sigma_annotated=sigma.lstrip("="),
                              x0=round(fr.x0, 4), y0=round(fr.y0, 4), x1=round(fr.x1, 4), y1=round(fr.y1, 4),
                              xtick_cadence=repr(xt[0]), xtick_python=repr(xt[1]),
                              n_ticks=len(pairs), tick_labels=" ".join(p[2] for p in pairs),
                              c0=repr(float(c0)), c1=repr(float(c1)), tick_residual=f"{tick_resid:.2e}"))

        inside = [g for g in dots if fr.contains(fitz.Point((g["rect"].x0 + g["rect"].x1) / 2,
                                                             (g["rect"].y0 + g["rect"].y1) / 2))]
        def to_val(y):
            return float(c0 + c1 * y)

        for pos, box in ((xt[0], "Cadence MC"), (xt[1], "Python")):
            rect = [g["rect"] for g in drawings if g["type"] == "f" and len(g["items"]) == 4
                    and abs((g["rect"].x0 + g["rect"].x1) / 2 - pos) < 0.05 and fr.contains(g["rect"])]
            assert len(rect) == 1, (panel, box, rect)
            rect = rect[0]
            lines = [g for g in drawings if g["type"] == "s" and len(g["items"]) == 1
                     and g["items"][0][0] == "l" and fr.x0 < g["rect"].x0 and g["rect"].x1 < fr.x1
                     and fr.y0 <= g["rect"].y0 and g["rect"].y1 <= fr.y1
                     and abs((g["rect"].x0 + g["rect"].x1) / 2 - pos) < 0.05]
            whisk = [g["rect"] for g in lines if g["rect"].width < 1e-6]
            horiz = [g for g in lines if g["rect"].height < 1e-6]
            solid = [g["rect"].y0 for g in horiz if not g.get("dashes", "").strip("[] 0")
                     and abs(g["rect"].width - rect.width) < 0.05 and g.get("color") == (0.0, 0.0, 0.0)]
            dashed = [g["rect"].y0 for g in horiz if g.get("dashes", "").strip("[] 0")
                      and abs(g["rect"].width - rect.width) < 0.05]
            fliers = [(g["rect"].y0 + g["rect"].y1) / 2 for g in drawings if g["type"] == "s"
                      and len(g["items"]) == 8 and fr.contains(g["rect"])
                      and abs((g["rect"].x0 + g["rect"].x1) / 2 - pos) < 0.05]
            assert len(whisk) == 2 and len(solid) == 1 and len(dashed) == 1, (panel, box)
            box_rows.append(dict(panel=panel, box=box,
                                 q1=repr(to_val(rect.y1)), q3=repr(to_val(rect.y0)),
                                 whisker_low=repr(to_val(max(w.y1 for w in whisk))),
                                 whisker_high=repr(to_val(min(w.y0 for w in whisk))),
                                 solid_line=repr(to_val(solid[0])), dashed_line=repr(to_val(dashed[0])),
                                 n_outlier_circles=len(fliers),
                                 outlier_circles=" ".join(repr(to_val(y)) for y in sorted(fliers, reverse=True))))

        counter = {}
        for g in inside:  # drawing order
            colour = tuple(round(c, 4) for c in g["fill"])
            box = "Cadence MC" if close(colour, RED) else "Python"
            counter[box] = counter.get(box, 0) + 1
            xc = (g["rect"].x0 + g["rect"].x1) / 2
            yc = (g["rect"].y0 + g["rect"].y1) / 2
            point_rows.append(dict(panel=panel, row=row, title=title, box=box, dot=counter[box],
                                   x_pt=repr(xc), y_pt=repr(yc), value=repr(float(c0 + c1 * yc))))

    with open("figure_S7_axes.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(axes_rows[0]))
        w.writeheader()
        w.writerows(axes_rows)
    with open("figure_S7_points.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(point_rows[0]))
        w.writeheader()
        w.writerows(point_rows)
    with open("figure_S7_boxes.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(box_rows[0]))
        w.writeheader()
        w.writerows(box_rows)
    print(f"{len(frames)} panels, {len(point_rows)} dots written to figure_S7_points.csv")
    for a in axes_rows:
        print(a["panel"], a["title"], "|", a["y_label"], "| ticks", a["tick_labels"],
              "| tick residual", a["tick_residual"], "| mu", a["mu_annotated"], "sigma", a["sigma_annotated"])


if __name__ == "__main__":
    main()
