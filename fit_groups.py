"""Find, for every group of 18 plotted dots of Fig. 4, the stretch of NumPy's seed-0 normal stream it equals.

For each group (chart, treatment) the script correlates the 18 dot positions (page y coordinates, in drawing
order) with every window of 18 consecutive draws of np.random.seed(0); np.random.standard_normal(N)
(N = 300,000 draws, every start position, odd and even).  A window is a match when |r| >= 0.99999 (a
straight line y = a + b * draw through all dots).  In the lower ERBB2 chart some dots sit at the ceiling 1.0
(clipped); the correlation there leaves those dots out.  For matching groups the line is converted to axis
units, value = loc + scale * draw, and written to recipe.csv (read by replay.py).

Run:  python fit_groups.py        (prints one line per group; saved in screen/fit_groups_output.txt)
"""

import csv
from collections import defaultdict

import numpy as np

from replay import HERE, SEED, read_csv

N = 300000
R_MIN = 0.99999
CEILING = 0.9985          # lower ERBB2 chart: dots at or above this are held at 1.0


def main():
    z = np.random.RandomState(SEED).standard_normal(N)
    axes = {r["panel"]: r for r in read_csv("figure_axes.csv")}
    groups = defaultdict(list)
    for r in read_csv("figure_points.csv"):
        groups[(r["panel"], r["group"])].append(r)
    out = []
    for (panel, grp), dots in groups.items():
        ys = np.array([float(d["y_pt"]) for d in dots])
        vals = np.array([float(d["value"]) for d in dots])
        keep = np.where(vals < CEILING)[0] if panel == "4a-lower" else np.arange(len(dots))
        Z = np.stack([z[k:N - len(dots) + k] for k in keep], 1)
        y = ys[keep] - ys[keep].mean()
        Zc = Z - Z.mean(1, keepdims=True)
        r = (Zc @ y) / np.sqrt((Zc ** 2).sum(1) * (y * y).sum())
        order = np.argsort(-np.abs(r))
        best, second = int(order[0]), float(abs(r[order[1]]))
        rec = dict(panel=panel, group=grp, n=len(dots), used=len(keep), start=best, abs_r=f"{abs(r[best]):.9f}",
                   next_best_abs_r=f"{second:.4f}", loc="", scale="")
        if abs(r[best]) >= R_MIN:
            a0, b0 = float(axes[panel]["value_at_y0"]), float(axes[panel]["value_per_pt"])
            A = np.c_[np.ones(len(keep)), z[best:best + len(dots)][keep]]
            loc, scale = np.linalg.lstsq(A, a0 + b0 * ys[keep], rcond=None)[0]
            rec.update(loc=f"{loc:.6f}", scale=f"{scale:.6f}")
        out.append(rec)
        print(panel, f"{grp:20s}", "dots used", len(keep), "best start", best, "|r|", rec["abs_r"],
              "next best", rec["next_best_abs_r"], "loc", rec["loc"], "scale", rec["scale"], flush=True)
    matched = [r for r in out if r["loc"]]
    with open(HERE / "recipe.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(matched)
    print(f"{len(matched)} of {len(out)} groups match the stream (|r| >= {R_MIN}) over {N} draws")


if __name__ == "__main__":
    main()
