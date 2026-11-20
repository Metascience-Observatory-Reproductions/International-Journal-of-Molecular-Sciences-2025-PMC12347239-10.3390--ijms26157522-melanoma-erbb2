"""Test every dot chart of the article PDF (Fig. 3 on page 6, Fig. 4 on page 8, Fig. 5 on page 9) against seed 0.

Optional (needs PyMuPDF and sources/10.3390--ijms26157522.pdf).  Each chart is a run of 126 black round dots,
7 groups of 18 in drawing order.  For every group the 18 page y coordinates are correlated with every window
of 18 consecutive draws of np.random.seed(0); np.random.standard_normal(300000) (as fit_groups.py does) and the
best |r| is printed.  A match has |r| ~ 1; chance gives about 0.85 to 0.92.
Run:  python scan_pdf.py          (output saved in screen/scan_pdf_output.txt)
"""

import fitz  # PyMuPDF
import numpy as np

from extract_points import PDF

N = 300000
CHARTS = {5: "Fig. 3", 7: "Fig. 4", 8: "Fig. 5"}      # 0-based page index -> figure


def main():
    z = np.random.RandomState(0).standard_normal(N)
    doc = fitz.open(PDF)
    n_match = n_groups = 0
    for pg, fig in CHARTS.items():
        dr = doc[pg].get_drawings()
        dots = [(i, (s["rect"].x0 + s["rect"].x1) / 2, (s["rect"].y0 + s["rect"].y1) / 2) for i, s in enumerate(dr)
                if s.get("fill") == (0.0, 0.0, 0.0) and 1.5 < s["rect"].width < 4
                and abs(s["rect"].width - s["rect"].height) < 0.3 and len(s["items"]) >= 4]
        runs, cur = [], []
        for q in dots:
            if cur and q[0] - cur[-1][0] > 1:
                runs.append(cur)
                cur = []
            cur.append(q)
        runs.append(cur)
        for ri, run in enumerate(runs):
            print(f"page {pg + 1} ({fig}) chart {ri + 1}: {len(run)} dots, centre x={np.mean([q[1] for q in run]):.0f}"
                  f" y={np.mean([q[2] for q in run]):.0f}")
            for g in range(len(run) // 18):
                ys = np.array([q[2] for q in run[g * 18:(g + 1) * 18]])
                Z = np.stack([z[k:N - 17 + k] for k in range(18)], 1)
                Zc = Z - Z.mean(1, keepdims=True)
                y = ys - ys.mean()
                r = (Zc @ y) / np.sqrt((Zc ** 2).sum(1) * (y * y).sum())
                o = np.argsort(-np.abs(r))
                n_groups += 1
                n_match += abs(r[o[0]]) > 0.99999
                print(f"   group {g + 1}: best start {int(o[0])}, |r| = {abs(r[o[0]]):.9f}; next {abs(r[o[1]]):.4f}", flush=True)
    print(f"{n_match} of {n_groups} groups of 18 dots lie on the stream (|r| > 0.99999)")


if __name__ == "__main__":
    main()
