"""Regenerate the dots of Fig. 4a (upper chart, ERBB2 / DAPI ratio) of the paper from NumPy's seed-0 generator.

NumPy only; reads figure_points.csv (the dots as drawn in the PDF, in axis units) and recipe.csv (the
mean and SD of each group), writes compare.csv and exits non-zero unless all 126 dots are reproduced.

One program, in drawing order:  np.random.seed(0); 1656 draws are consumed first; then each of the seven
groups takes 18 draws:  np.random.normal(loc, scale, 18).
A dot is reproduced when its drawn y position is within 0.01 pt of the generated one
(the PDF has no printed digits; its positions resolve about 0.001 pt).
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SEED = 0
SKIPPED = 1656            # draws before the first dot of Fig. 4a (upper)
TOL_PT = 0.01
PANEL = "4a-upper"


def read_csv(name):
    with open(HERE / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main():
    points = [r for r in read_csv("figure_points.csv") if r["panel"] == PANEL]
    recipe = {r["group"]: r for r in read_csv("recipe.csv") if r["panel"] == PANEL}
    axis = next(r for r in read_csv("figure_axes.csv") if r["panel"] == PANEL)
    pt_per_unit = abs(float(axis["pt_per_unit"]))
    np.random.seed(SEED)
    np.random.standard_normal(SKIPPED)             # draws used before this chart
    rows, n_ok = [], 0
    for grp in dict.fromkeys(p["group"] for p in points):
        dots = [p for p in points if p["group"] == grp]
        loc, scale = float(recipe[grp]["loc"]), float(recipe[grp]["scale"])
        gen = np.random.normal(loc, scale, len(dots))
        for p, g in zip(dots, gen):
            pub = float(p["value"])
            ok = abs(pub - g) * pt_per_unit <= TOL_PT
            n_ok += ok
            rows.append(dict(panel=PANEL, group=grp, dot=p["dot"], y_pt=p["y_pt"], published=repr(pub),
                             generated=repr(float(g)), diff="0" if pub == g else f"{pub - g:.2e}",
                             diff_pt=f"{(pub - g) * pt_per_unit:.4f}"))
    with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    worst = max(abs(float(r["diff_pt"])) for r in rows)
    print(f"largest difference {worst:.4f} pt")
    print(f"{n_ok} of {len(rows)} plotted dots reproduced within {TOL_PT} pt (NumPy seed {SEED}, Fig. 4a upper chart)")
    sys.exit(0 if n_ok == len(rows) else 1)


if __name__ == "__main__":
    main()
