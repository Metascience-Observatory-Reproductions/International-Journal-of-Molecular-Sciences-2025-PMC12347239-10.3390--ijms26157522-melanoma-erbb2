"""Consistency checks on Fig. 4 that need no generator beyond what replay.py replays (needs numpy and scipy).

Run:  python checks.py
"""

import numpy as np
from scipy import stats

from replay import HERE, read_csv

CHARTS = ["4a-upper", "4a-lower", "4b-upper", "4b-lower"]
GROUPS = ["CONTROL", "NCTD 0.75", "NCTD 3", "PTX 30", "PTX 60", "PTX 60 + NCTD 0.75", "PTX 60 + NCTD 3"]


def label(p):
    return "***" if p < 0.001 else "**" if p < 0.01 else "*" if p < 0.05 else ""


def main():
    pts = read_csv("figure_points.csv")
    axes = {r["panel"]: r for r in read_csv("figure_axes.csv")}
    recipe = [r for r in read_csv("recipe.csv")]
    compare = read_csv("compare.csv")
    val = {(c, g): np.array([float(p["value"]) for p in pts if p["panel"] == c and p["group"] == g])
           for c in CHARTS for g in GROUPS}

    print("1. Fit quality, Fig. 4a upper chart (7 groups of 18 dots)")
    worst = max(abs(float(r["diff_pt"])) for r in compare)
    print(f"   largest |published - generated| = {worst:.4f} pt over {len(compare)} dots (resolution of the PDF ~0.001 pt)")
    print(f"   smallest |r| of a group with its stretch = {min(float(r['abs_r']) for r in recipe):.9f}; "
          f"largest |r| of any other start (300,000 draws searched) = {max(float(r['next_best_abs_r']) for r in recipe):.4f}")

    print("2. Parameters are not round")
    for dec in (2, 3, 4):
        w = 0.0
        for r in recipe:
            from_replay = [c for c in compare if c["group"] == r["group"]]
            start = int(r["start"])
            z = np.random.RandomState(0).standard_normal(start + 18)[start:]
            loc, sc = round(float(r["loc"]), dec), round(float(r["scale"]), dec)
            pub = np.array([float(c["published"]) for c in from_replay])
            w = max(w, np.abs(pub - (loc + sc * z)).max() * abs(float(axes["4a-upper"]["pt_per_unit"])))
        print(f"   mean and SD rounded to {dec} decimals: largest miss {w:.3f} pt (tolerance 0.01 pt)")

    print("3. Generated mean and SD against the plotted dots (axis units)")
    for r in recipe:
        v = val[("4a-upper", r["group"])]
        print(f"   {r['group']:20s} loc {float(r['loc']):.4f} scale {float(r['scale']):.4f}   plotted dots: mean {v.mean():.4f} SD {v.std(ddof=1):.4f}")

    print("4. Red diamond and caps of every group (28 groups, 4 charts) against the plotted dots")
    eb = read_csv("figure_errorbars.csv")
    d_mean = d_se = d_sd = 0.0
    for e in eb:
        b = abs(float(axes[e["panel"]]["value_per_pt"]))
        v = val[(e["panel"], e["group"])]
        d_mean = max(d_mean, abs(float(e["centre_value"]) - v.mean()) / b)
        d_se = max(d_se, abs(float(e["half_height_value"]) - v.std(ddof=1) / np.sqrt(len(v))) / b)
        d_sd = max(d_sd, abs(float(e["half_height_value"]) - v.std(ddof=1)) / b)
    print(f"   diamond = mean of the dots: largest difference {d_mean:.4f} pt")
    print(f"   half height of the caps = SD/sqrt(18) of the dots: largest difference {d_se:.4f} pt; "
          f"against the SD itself: largest difference {d_sd:.1f} pt")
    print("   (the captions say \"Results are presented as mean ± SD\")")

    print("5. Printed significance stars against tests on the plotted dots (each group against CONTROL)")
    print("   caption: \"ANOVA followed by Tukey's post hoc test\"; Methods: \"ANOVA, followed by the post hoc Dunnett test\"")
    printed = {(s["panel"], s["group"]): s["label"] for s in read_csv("figure_stars.csv")}
    tot_d = tot_t = 0
    for c in CHARTS:
        groups = [val[(c, g)] for g in GROUPS]
        f, pa = stats.f_oneway(*groups)
        dun = stats.dunnett(*groups[1:], control=groups[0]).pvalue
        tuk = stats.tukey_hsd(*groups).pvalue[0, 1:]
        ok_d = [label(dun[k]) == printed.get((c, g), "") for k, g in enumerate(GROUPS[1:])]
        ok_t = [label(tuk[k]) == printed.get((c, g), "") for k, g in enumerate(GROUPS[1:])]
        tot_d += sum(ok_d)
        tot_t += sum(ok_t)
        print(f"   {c}: ANOVA F = {f:.2f}, p = {pa:.2g}; labels agreeing: Dunnett {sum(ok_d)} of 6, Tukey {sum(ok_t)} of 6")
        for k, g in enumerate(GROUPS[1:]):
            if not ok_t[k]:
                print(f"      Tukey differs: {g}: printed '{printed.get((c, g), '') or 'none'}', "
                      f"recomputed '{label(tuk[k]) or 'ns'}' (p = {tuk[k]:.2g})")
    print(f"   all four charts: Dunnett {tot_d} of 24, Tukey {tot_t} of 24 printed labels reproduced")

    print("6. Draws before the chart, and the other groups")
    print("   the first dot is at stream position 1656 = 92 x 18; the seven groups take 1656-1781 without a gap")
    best = []
    with open(HERE / "screen" / "fit_groups_output.txt") as f:
        for line in f:
            if " loc  scale" in line:           # groups without a match
                best.append(float(line.split("|r|")[1].split()[0]))
    print(f"   the other {len(best)} groups of Fig. 4: no window of 18 draws in 300,000 reaches |r| = {max(best):.3f} "
          f"(a match has 0.99999 or more; screen/fit_groups_output.txt)")


if __name__ == "__main__":
    main()
