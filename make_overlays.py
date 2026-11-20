"""Overlay the generated values on Figure 4 of the article PDF (page 8).

Left: the four charts of Figure 4 as published.  Right: the same crop with
  - every dot that replay.py reproduces (upper ERBB2 / DAPI chart of Fig. 4a) circled in red,
  - the generated value (loc + scale * z of NumPy's np.random.seed(0) normal stream) drawn as a black cross
    at the dot's own x position and the y position of the generated value,
  - every other dot extracted from the figure (the three other charts) circled in grey,
  - each reproduced group labelled with its stream positions and loc / scale.

Writes overlays/figure_4_overlay.png and overlays/figure_4_zoom_erbb2_upper.png (a close-up of the
reproduced chart).  Needs PyMuPDF, NumPy and matplotlib, and the article PDF in sources/ (see
extract_points.py).  Reads compare.csv (written by replay.py), figure_points.csv, figure_axes.csv, recipe.csv.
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
PDF = HERE / "sources" / "10.3390--ijms26157522.pdf"
OUT = HERE / "overlays"
ZOOM = 6          # render scale (pixels per pt)
TOL_PT = 0.01     # replay.py: a dot is reproduced within this many pt
GEN = "NumPy np.random.seed(0); np.random.normal()"
RED = "#d62728"


def read(name):
    with open(HERE / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def render(page, clip):
    pix = page.get_pixmap(matrix=fitz.Matrix(ZOOM, ZOOM), clip=clip)
    return np.frombuffer(pix.samples, np.uint8).reshape(pix.h, pix.w, pix.n)[..., :3]


def main():
    OUT.mkdir(exist_ok=True)
    axes_ = {a["panel"]: a for a in read("figure_axes.csv")}
    recipe = {(r["panel"], r["group"]): r for r in read("recipe.csv")}
    comp = {(r["panel"], r["group"], r["dot"]): r for r in read("compare.csv")}
    dots = []
    for r in read("figure_points.csv"):
        c = comp.get((r["panel"], r["group"], r["dot"]))
        a = axes_[r["panel"]]
        d = {"panel": r["panel"], "group": r["group"], "x": float(r["x_pt"]), "y": float(r["y_pt"]),
             "page": int(a["page"]), "repro": False, "y_gen": None}
        if c is not None and abs(float(c["diff_pt"])) <= TOL_PT:      # the rule replay.py applies
            d["repro"] = True
            d["diff"] = float(c["diff"])
            d["diff_pt"] = float(c["diff_pt"])
            # position on the page of the generated value: value = value_at_y0 + value_per_pt * y
            d["y_gen"] = (float(c["generated"]) - float(a["value_at_y0"])) / float(a["value_per_pt"])
        dots.append(d)
    sim = [d for d in dots if d["repro"]]
    other = [d for d in dots if not d["repro"]]
    page = fitz.open(PDF)[dots[0]["page"] - 1]

    xy = lambda rows, k="y": ([r["x"] for r in rows], [r[k] for r in rows])
    handles = [
        Line2D([], [], ls="", marker="o", mfc="none", mec=RED, label="published dot, reproduced"),
        Line2D([], [], ls="", marker="+", color="black", label="generated value (loc + scale z)"),
        Line2D([], [], ls="", marker="o", mfc="none", mec="0.55", label="published dot, not reproduced"),
    ]
    worst_pt = max(abs(d["diff_pt"]) for d in sim)
    worst = max(abs(d["diff"]) for d in sim)
    note = f"max |published - generated| in this figure: {worst:.1e} ratio units ({worst_pt:.4f} pt on the page)"

    def labels(ax, size):
        for (panel, grp), r in recipe.items():
            col = [d for d in sim if (d["panel"], d["group"]) == (panel, grp)]
            if not col:
                continue
            s = int(r["start"])
            text = f"draws {s}-{s + len(col) - 1}\n{float(r['loc']):.6g}\n+ {float(r['scale']):.6g} z"
            top = min(d["y"] for d in dots if d["panel"] == panel)          # row above the star labels
            ax.annotate(text, (np.mean([d["x"] for d in col]), top - 16), ha="center", va="bottom",
                        fontsize=size, color=RED, zorder=6, linespacing=1.05,
                        bbox=dict(boxstyle="round,pad=0.15", fc="white", ec=RED, lw=0.4, alpha=0.95))

    # ---- whole figure: the four charts (a, b; upper, lower) with axes, tick labels and group names
    xs, ys = [d["x"] for d in dots], [d["y"] for d in dots]
    clip = fitz.Rect(max(min(xs) - 40, 0), max(min(ys) - 33, 0), min(max(xs) + 40, page.rect.width),
                     min(max(ys) + 95, page.rect.height))
    img = render(page, clip)
    w_in = 12.0
    h_in = w_in * clip.height / clip.width + 0.9
    fig, axs = plt.subplots(1, 2, figsize=(2 * w_in, h_in), dpi=100)
    for ax in axs:
        ax.imshow(img, extent=[clip.x0, clip.x1, clip.y1, clip.y0], interpolation="lanczos")
        ax.set_xlim(clip.x0, clip.x1)
        ax.set_ylim(clip.y1, clip.y0)
        ax.axis("off")
    axs[0].set_title("Figure 4 as published", fontsize=13)
    axs[1].set_title(f"Figure 4: {len(sim)} of {len(dots)} dots reproduced by {GEN}", fontsize=13)
    ax = axs[1]
    ax.scatter(*xy(other), s=44, facecolors="none", edgecolors="0.6", linewidths=0.8)
    ax.scatter(*xy(sim), s=34, facecolors="none", edgecolors=RED, linewidths=0.9)
    ax.scatter(*xy(sim, "y_gen"), s=16, marker="+", color="black", linewidths=0.8)
    labels(ax, 4.8)
    fig.legend(handles=handles, loc="lower center", ncol=3, fontsize=11, frameon=False)
    fig.text(0.5, 0.045, note, ha="center", fontsize=10, color="0.3")
    fig.subplots_adjust(left=0.005, right=0.995, top=0.94, bottom=0.1, wspace=0.02)
    fig.savefig(OUT / "figure_4_overlay.png")
    plt.close(fig)

    # ---- close-up of the reproduced chart, to show that the crosses sit on the dots
    sx, sy = [d["x"] for d in sim], [d["y"] for d in sim]
    zc = fitz.Rect(min(sx) - 45, min(sy) - 33, max(sx) + 25, max(sy) + 40)
    zimg = render(page, zc)
    fz, azs = plt.subplots(1, 2, figsize=(2 * 7.5, 7.5 * zc.height / zc.width + 0.9), dpi=130)
    for ax in azs:
        ax.imshow(zimg, extent=[zc.x0, zc.x1, zc.y1, zc.y0], interpolation="lanczos")
        ax.set_xlim(zc.x0, zc.x1)
        ax.set_ylim(zc.y1, zc.y0)
        ax.axis("off")
    azs[0].set_title("Figure 4a, ERBB2 / DAPI chart, as published", fontsize=11)
    azs[1].set_title(f"Close-up: {len(sim)} of {len(sim)} dots of this chart reproduced", fontsize=11)
    ax = azs[1]
    ax.scatter(sx, sy, s=70, facecolors="none", edgecolors=RED, linewidths=0.8)
    ax.scatter(*xy(sim, "y_gen"), s=45, marker="+", color="black", linewidths=0.8)
    labels(ax, 6)
    fz.legend(handles=handles[:2], loc="lower center", ncol=2, fontsize=10, frameon=False)
    fz.subplots_adjust(left=0.005, right=0.995, top=0.93, bottom=0.07, wspace=0.02)
    fz.savefig(OUT / "figure_4_zoom_erbb2_upper.png")
    plt.close(fz)
    print("wrote", sorted(p.name for p in OUT.glob("*.png")))
    print(f"{len(sim)} of {len(dots)} reproduced; max diff {worst:.2e} ({worst_pt:.4f} pt)")


if __name__ == "__main__":
    main()
