"""Read the plotted dots, error bars, significance stars and value axes of Fig. 4 (page 8 of the article PDF).

Optional step: the output (figure_points.csv, figure_axes.csv, figure_errorbars.csv, figure_stars.csv) is
committed, so replay.py and checks.py do not need the PDF or PyMuPDF.  To redo it:

    pip install pymupdf
    python extract_points.py            # reads sources/10.3390--ijms26157522.pdf

Each dot is a small black filled circle drawn as vector graphics, in the order of the plotted data
(18 consecutive dots per treatment group, 7 groups per chart, 4 charts).  The value axis of each chart is
calibrated with its major horizontal grid lines, one per printed label, by a straight line fitted to the
grid-line y positions and the labels.  Each group's red diamond (the mean) and its two red caps are read
too, and the red star labels above the groups.
"""

import csv
import re
from pathlib import Path

import fitz  # PyMuPDF
import numpy as np

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "10.3390--ijms26157522.pdf"
PAGE = 7  # 0-based index of the page that holds Fig. 4
GROUPS = ["CONTROL", "NCTD 0.75", "NCTD 3", "PTX 30", "PTX 60", "PTX 60 + NCTD 0.75", "PTX 60 + NCTD 3"]
N_PER_GROUP = 18
PANELS = {"ERBB2": ("4a-upper", "ERBB2 / DAPI ratio"), "p-ERBB2": ("4a-lower", "p-ERBB2 / ERBB2 ratio"),
          "BRAF": ("4b-upper", "BRAF / DAPI ratio"), "p-BRAF": ("4b-lower", "p-BRAF / BRAF ratio")}


def panel_name(mx, my):
    """Chart of a point: ERBB2 left, BRAF right, total protein upper, phosphorylated lower."""
    return ("p-" if my > 300 else "") + ("ERBB2" if mx < 300 else "BRAF")


def main():
    page = fitz.open(PDF)[PAGE]
    dr = page.get_drawings()
    dots = [(i, (s["rect"].x0 + s["rect"].x1) / 2, (s["rect"].y0 + s["rect"].y1) / 2)
            for i, s in enumerate(dr)
            if s.get("fill") == (0.0, 0.0, 0.0) and 1.5 < s["rect"].width < 4
            and abs(s["rect"].width - s["rect"].height) < 0.3 and len(s["items"]) >= 4]
    runs, cur = [], []
    for q in dots:
        if cur and q[0] - cur[-1][0] > 1:
            runs.append(cur)
            cur = []
        cur.append(q)
    runs.append(cur)
    assert [len(r) for r in runs] == [126] * 4, [len(r) for r in runs]
    words = [w for w in page.get_text("words") if re.fullmatch(r"\d*\.\d+", w[4])]
    grid = [(s["width"], s["rect"].x0, s["rect"].x1, s["rect"].y0) for s in dr
            if s["type"] == "s" and s.get("color") is not None and all(abs(x - 0.922) < 0.002 for x in s["color"])
            and s["rect"].height < 0.01 and s["rect"].width > 100]
    diamonds = [s["rect"] for s in dr if s["type"] == "f" and s.get("fill") == (1.0, 0.0, 0.0)
                and len(s["items"]) == 4 and 3 < s["rect"].width < 4.5]
    caps = [s["rect"] for s in dr if s["type"] == "s" and s.get("color") == (1.0, 0.0, 0.0)
            and s["rect"].height < 0.01 and s["rect"].width > 5]
    stars = [(w[0], w[1], w[4]) for w in page.get_text("words") if set(w[4]) <= {"*"}]
    pts, axs, ebs, sts = [], [], [], []
    for run in runs:
        mx, my = np.mean([q[1] for q in run]), np.mean([q[2] for q in run])
        key = panel_name(mx, my)
        panel, ylab = PANELS[key]
        ys = [q[2] for q in run]
        lines = [g for g in grid if g[1] < mx < g[2] and min(ys) - 40 < g[3] < max(ys) + 40]
        thick = (max(g[0] for g in lines) + min(g[0] for g in lines)) / 2
        major = sorted([g for g in lines if g[0] > thick], key=lambda g: g[3])
        ly = [g[3] for g in major]
        labs = sorted([w for w in words if major[0][1] - 12 < w[0] < major[0][1]
                       and min(ly) - 4 < (w[1] + w[3]) / 2 < max(ly) + 4], key=lambda w: (w[1] + w[3]) / 2)
        assert len(labs) == len(major), (panel, len(labs), len(major))
        lv = [float(w[4]) for w in labs]
        b, a0 = np.polyfit(ly, lv, 1)                 # value = a0 + b * y
        resid = max(abs(a0 + b * y - v) for y, v in zip(ly, lv))
        axs.append(dict(panel=panel, ylabel=ylab, page=PAGE + 1, tick_labels=" ".join(w[4] for w in labs),
                        tick_y_pt=" ".join(f"{y:.4f}" for y in ly), value_at_y0=f"{a0:.6f}",
                        value_per_pt=f"{b:.8f}", pt_per_unit=f"{-1 / b:.6f}", max_tick_residual=f"{resid:.2e}"))
        gx = []
        for k, q in enumerate(run):
            g, m = divmod(k, N_PER_GROUP)
            pts.append(dict(panel=panel, ylabel=ylab, group=GROUPS[g], dot=m + 1, drawing_item=q[0],
                            x_pt=f"{q[1]:.4f}", y_pt=f"{q[2]:.4f}", value=f"{a0 + b * q[2]:.5f}"))
            if m == N_PER_GROUP - 1:
                gx.append(float(np.mean([float(p["x_pt"]) for p in pts[-N_PER_GROUP:]])))
        for g, x in enumerate(gx):               # error bar of each group: diamond, then its two caps
            d = min([r for r in diamonds if abs((r.x0 + r.x1) / 2 - x) < 6 and abs((r.y0 + r.y1) / 2 - np.mean(ys)) < 60],
                    key=lambda r: abs((r.x0 + r.x1) / 2 - x))
            cy = (d.y0 + d.y1) / 2
            cc = sorted(r.y0 for r in caps if abs((r.x0 + r.x1) / 2 - (d.x0 + d.x1) / 2) < 0.05 and abs(r.y0 - cy) < 40)
            ebs.append(dict(panel=panel, group=GROUPS[g], diamond_y_pt=f"{cy:.4f}", cap_top_y_pt=f"{cc[0]:.4f}",
                            cap_bottom_y_pt=f"{cc[-1]:.4f}", centre_value=f"{a0 + b * cy:.5f}",
                            half_height_value=f"{abs(b) * (cc[-1] - cc[0]) / 2:.5f}"))
        for (sx, sy, label) in stars:                # star labels above the group columns
            if abs(sx + 4 - np.mean(gx)) < 130 and sy < min(ys) and sy > min(ys) - 55 and (
                    (my > 300) == (sy > 300)) and (mx < 300) == (sx < 300):
                g = int(np.argmin([abs(sx + 4 - x) for x in gx]))
                sts.append(dict(panel=panel, group=GROUPS[g], label=label))
    for name, rows in (("figure_points.csv", pts), ("figure_axes.csv", axs), ("figure_errorbars.csv", ebs),
                       ("figure_stars.csv", sts)):
        with open(HERE / name, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
        print(name, len(rows), "rows")


if __name__ == "__main__":
    main()
