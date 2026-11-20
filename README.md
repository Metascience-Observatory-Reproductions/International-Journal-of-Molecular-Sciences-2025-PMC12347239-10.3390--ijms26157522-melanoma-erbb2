# Reproducing data in "Pentoxifylline and Norcantharidin Synergistically Suppress Melanoma Growth in Mice: A Multi-Modal In Vivo and In Silico Study" with a random number generator

**Summary**

- The **126 dots** of the upper chart of Fig. 4a (ERBB2 / DAPI ratio, seven treatment groups of 18 dots) equal, point for point, draws of NumPy's `np.random.seed(0)` normal generator: each group is 18 consecutive draws, `np.random.normal(loc, scale, 18)`, with its own `loc` and `scale`. The groups lie back to back on the stream (positions 1656 to 1781).
- The paper presents the dots as immunofluorescence measurements: "18 data points per group (n = 6 mice)". It does not say anything was simulated or generated.
- The seven groups fit with |r| of at least 0.999999991 and a largest difference of 0.0042 pt on the page; no other window of 300,000 draws gets above |r| = 0.884. The red means and bars of the chart are computed from these dots.
- The other 21 groups of Fig. 4 (three charts), and the 49 groups of Fig. 3 and Fig. 5, do not lie on this stream.

## Paper

Israel Lara-Vega, Minerva Nájera-Martínez, Armando Vega-López, "Pentoxifylline and Norcantharidin Synergistically Suppress Melanoma Growth in Mice: A Multi-Modal In Vivo and In Silico Study", *International Journal of Molecular Sciences* 26(15), 7522 (2025). DOI: [10.3390/ijms26157522](https://doi.org/10.3390/ijms26157522); Europe PMC: [PMC12347239](https://europepmc.org/article/PMC/PMC12347239).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Dataset

The paper has no data table or spreadsheet. The values are the dots of Fig. 4 on page 8, drawn as vector circles in the PDF: four charts (a, b; total protein over DAPI in the upper chart, phosphorylated over total protein in the lower), each with 7 groups of 18 dots. `extract_points.py` reads every dot's y position and converts it to axis units with the chart's grid lines and labels (`figure_points.csv`, 504 dots). The published value is therefore a position on the page, with no printed digits.

What the paper says. Fig. 4 caption: "Quantification of total protein expression (protein/DAPI ratio, upper graphs in each panel) and phosphorylation status (phosphorylated protein/total protein ratio, lower graphs in each panel) for (a) ERBB2 and (b) BRAF." Also: "For each sample, three regions of interest were analyzed per tumor section, resulting in 18 data points per group (n = 6 mice). Results are presented as mean ± SD. Statistical analysis was performed using ANOVA followed by Tukey's post hoc test." Methods, 4.7: "Image analysis (mean fluorescence intensity) was performed using ImageJ"; 4.9 (Statical Analysis): "The results were analyzed by ANOVA, followed by the post hoc Dunnett test." Data availability: "The raw and proceeded data from RNA-seq supporting the conclusions of this article are available in the GEO (Gene Expression Omnibus) NCBI Repository: GSE301760. The raw data supporting the conclusions of this article will be made available by the authors on request." The only "random" statements concern random assignment of mice to groups; "simulation" refers to molecular docking.

## Finding

Python (NumPy) code that generates every claimed dot (`replay.py` runs the same recipe and compares):

```python
import numpy as np

np.random.seed(0)
np.random.standard_normal(1656)      # 1656 draws come before this chart

groups = ["CONTROL", "NCTD 0.75", "NCTD 3", "PTX 30", "PTX 60", "PTX 60 + NCTD 0.75", "PTX 60 + NCTD 3"]
loc = [0.592844, 0.325162, 0.321314, 0.426545, 0.323867, 0.369046, 0.239889]
scale = [0.167601, 0.115825, 0.127195, 0.182356, 0.127954, 0.121988, 0.183164]

for g, m, s in zip(groups, loc, scale):
    values = np.random.normal(m, s, 18)     # 18 dots of the group, in drawing order
    print(g, np.round(values, 5))
```

- **Distribution.** Normal, `loc + scale * draw`, per group. `loc` and `scale` are in axis units (ERBB2 / DAPI ratio) and are least-squares fits to the dots, to 6 decimals. They are not round: rounded to 4 decimals they miss by up to 0.014 pt, to 3 decimals by 0.094 pt (`checks.py`, 2).
- **Stream positions.** Group k (CONTROL = 0) takes positions 1656 + 18k to 1673 + 18k, in the order the dots are drawn. 1656 draws precede the chart; this repository does not say what used them.
- **Not generated values.** The generated `loc` and `scale` differ from the mean and SD of the plotted dots (PTX 30: 0.4265 against 0.3810), as expected for 18 draws.
- **The paper does not say the dots were generated.**
- **Tolerance.** A dot is reproduced when its drawn y position is within 0.01 pt of the generated one (largest difference 0.0042 pt; positions resolve about 0.001 pt, 1 pt = 0.01 axis units here). The replay kit counts only 1e-8 and so reports "0 of 119": that is the float32 precision of the page coordinate, not a mismatch.

Run `python replay.py`; it ends with:

```
126 of 126 plotted dots reproduced within 0.01 pt (NumPy seed 0, Fig. 4a upper chart)
```

## Published vs generated values

"Published" is the dot position read from the PDF in axis units; "generated" is the code's output rounded to 5 decimals. Dots 1 to 3 and 16 to 18 of each group; all 126 are in `compare.csv` (exact values and differences).

<table>
<tr><th rowspan="2">dot</th><th colspan="2">CONTROL</th><th colspan="2">NCTD 0.75</th><th colspan="2">NCTD 3</th><th colspan="2">PTX 30</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>1</td><td>0.78529</td><td>0.78531</td><td>0.36968</td><td>0.36968</td><td>0.59519</td><td>0.59518</td><td>0.55402</td><td>0.55404</td></tr>
<tr><td>2</td><td>0.44021</td><td>0.44018</td><td>0.44213</td><td>0.44211</td><td>0.38089</td><td>0.38088</td><td>0.37205</td><td>0.37206</td></tr>
<tr><td>3</td><td>0.82794</td><td>0.82796</td><td>0.20872</td><td>0.20872</td><td>0.33568</td><td>0.33565</td><td>0.22554</td><td>0.22555</td></tr>
<tr><td>16</td><td>0.76277</td><td>0.76279</td><td>0.16228</td><td>0.16230</td><td>0.24768</td><td>0.24768</td><td>0.46538</td><td>0.46539</td></tr>
<tr><td>17</td><td>0.30286</td><td>0.30285</td><td>0.13929</td><td>0.13929</td><td>0.10607</td><td>0.10605</td><td>0.53586</td><td>0.53584</td></tr>
<tr><td>18</td><td>0.69153</td><td>0.69152</td><td>0.49413</td><td>0.49412</td><td>0.41408</td><td>0.41408</td><td>0.37981</td><td>0.37980</td></tr>
</table>

<table>
<tr><th rowspan="2">dot</th><th colspan="2">PTX 60</th><th colspan="2">PTX 60 + NCTD 0.75</th><th colspan="2">PTX 60 + NCTD 3</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>1</td><td>0.38283</td><td>0.38283</td><td>0.11030</td><td>0.11029</td><td>0.27530</td><td>0.27528</td></tr>
<tr><td>2</td><td>0.27255</td><td>0.27256</td><td>0.14471</td><td>0.14473</td><td>0.47750</td><td>0.47752</td></tr>
<tr><td>3</td><td>0.19959</td><td>0.19960</td><td>0.60896</td><td>0.60897</td><td>0.42329</td><td>0.42330</td></tr>
<tr><td>16</td><td>0.08759</td><td>0.08760</td><td>0.36787</td><td>0.36787</td><td>0.26471</td><td>0.26470</td></tr>
<tr><td>17</td><td>0.40117</td><td>0.40117</td><td>0.14980</td><td>0.14981</td><td>0.24817</td><td>0.24816</td></tr>
<tr><td>18</td><td>0.11534</td><td>0.11536</td><td>0.27118</td><td>0.27118</td><td>0.58045</td><td>0.58045</td></tr>
</table>

## Figure overlays

Red ring: a published dot that the generator reproduces. Black `+`: the generated value, at the dot's own x position. Grey ring: a dot of the figure that is not reproduced (`python make_overlays.py`).

![Figure 4: 126 of 504 points reproduced](overlays/figure_4_overlay.png)

Figure 4 of Lara-Vega et al. 2025 (CC BY 4.0), with markers added.

![Figure 4a, ERBB2 / DAPI chart, close-up: 126 of 126 points reproduced](overlays/figure_4_zoom_erbb2_upper.png)

Close-up of the upper chart of Figure 4a of Lara-Vega et al. 2025 (CC BY 4.0), with markers added.

## Supporting observations (`python checks.py`)

1. **Fit.** All 126 dots are within 0.0042 pt of the generated values. Each group's |r| with its stretch is at least 0.999999991; no other window of the 300,000 draws gives any group an |r| above 0.884 (`fit_groups.py`).
2. **Contiguous blocks.** The seven stretches follow each other without a gap or overlap, 18 draws each.
3. **Bars follow the dots.** In all 28 groups of Fig. 4 the red diamond is the mean of the plotted dots (largest difference 0.0095 pt). The caps are mean ± SD/√18 (largest difference 0.0026 pt), not mean ± SD as the caption says (the SD would be 4.2 times taller; difference up to 15 pt).
4. **Printed stars.** For the upper ERBB2 chart, tests on the 18 plotted dots per group give all 6 printed labels with Tukey's test (the caption's) and 5 of 6 with Dunnett's (the Methods'). The three other charts agree in 3 to 6 of 6 (Tukey): 4a lower 3, 4b upper 6, 4b lower 4.
5. **Ceiling.** In the lower ERBB2 chart 10 of 126 dots sit at 1.0.

## Not explained

- **Three of the four charts of Fig. 4** (ERBB2 phosphorylation, BRAF, p-BRAF; 21 groups). No window of 18 draws of the seed-0 normal stream in 300,000 reaches |r| = 0.920 (`screen/fit_groups_output.txt`; the lower ERBB2 chart was tested without its ceiling dots). `rngdetect` found no hit for any chart other than the upper ERBB2 one (`screen/rngdetect_screen_summary.txt`: 11 charts, 29 generator families, 1,105 seeds, no deep pass).
- **Fig. 3 and Fig. 5** (7 charts, 49 groups): none lies on the stream (`screen/scan_pdf_output.txt`, groups at full length only).
- **The 1656 earlier draws** and the origin of `loc` and `scale`.
- **Printed labels** in the lower charts that tests on the plotted dots do not give (observation 4), and the Tukey/Dunnett difference between caption and Methods.

## Open checks

- What the authors' source data hold, and whether the 18 dots per group are regions of interest from the 6 mice, as the caption says.
- A Preprints.org version (DOI 10.20944/preprints202507.0534.v1, Europe PMC PPR1048428) exists; its download returned HTTP 403, so it was not compared.
- The paper says analysis and graphics were done in R; the stream here is NumPy's, so there is no R replay.

## Technical notes

- `np.random.seed(0)` initialises the Mersenne Twister with `init_genrand(0)`; `normal(loc, scale)` is `loc + scale * gauss`, the polar Box-Muller method that emits two values per pair. Position 1656 is even, so no value is pending when the chart starts. In `rngdetect`'s naming: `numpy_legacy:normal:even`, seed 0.
- The replay kit ("Generator details") treats the float32 page coordinates as printed digits at 1e-8 and so reports 0 of 119 claimed. It leaves out 7 dots that it reads as held at a column bound (one in each of five groups, two in a sixth); they lie on the same lines, and `replay.py` reproduces all 126.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access article-PDF screen, 2026-11-20).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- The repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

This repository documents one paper. A short script reproduces values that the paper presents as data or results exactly from a standard random-number generator with a well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the authors probably used that language), so you do not need to trust any detection tool: run them and compare the output with the published values.

The match was replayed independently and reviewed against the paper's text. The scripts and this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every cell it reports as reproduced equals the published value, and any published cell that does not reproduce is listed under "Not explained".

**Reading it.** A reproduced column shows that the published numbers equal a generator's output. It does not show how they got there. There can be innocent explanations, such as a placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed anonymisation. The sections above state what the paper says about the values and what is still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | https://pmc-oa-opendata.s3.amazonaws.com/PMC12347239.1/PMC12347239.1.pdf [page 8], y 'p8-fam1' | `np.random.seed(0)`, then `165.40504683832216 + -16.709085851352803 * np.random.standard_normal(1674)` | — | 1656–1673 | 0 of 17 |
| F1B2 | https://pmc-oa-opendata.s3.amazonaws.com/PMC12347239.1/PMC12347239.1.pdf [page 8], y 'p8-fam1' | `np.random.seed(0)`, then `192.09217558808746 + -11.54717482734759 * np.random.standard_normal(1692)` | — | 1674–1691 | 0 of 17 |
| F1B3 | https://pmc-oa-opendata.s3.amazonaws.com/PMC12347239.1/PMC12347239.1.pdf [page 8], y 'p8-fam1' | `np.random.seed(0)`, then `192.47623014937898 + -12.680812865961027 * np.random.standard_normal(1710)` | — | 1692–1709 | 0 of 17 |
| F1B4 | https://pmc-oa-opendata.s3.amazonaws.com/PMC12347239.1/PMC12347239.1.pdf [page 8], y 'p8-fam1' | `np.random.seed(0)`, then `181.9845719416815 + -18.179646455052634 * np.random.standard_normal(1728)` | — | 1710–1727 | 0 of 17 |
| F1B5 | https://pmc-oa-opendata.s3.amazonaws.com/PMC12347239.1/PMC12347239.1.pdf [page 8], y 'p8-fam1' | `np.random.seed(0)`, then `192.2204243924284 + -12.755375600655093 * np.random.standard_normal(1746)` | — | 1728–1745 | 0 of 18 |
| F1B6 | https://pmc-oa-opendata.s3.amazonaws.com/PMC12347239.1/PMC12347239.1.pdf [page 8], y 'p8-fam1' | `np.random.seed(0)`, then `187.71659009860758 + -12.1611635609577 * np.random.standard_normal(1764)` | — | 1746–1763 | 0 of 16 |
| F1B7 | https://pmc-oa-opendata.s3.amazonaws.com/PMC12347239.1/PMC12347239.1.pdf [page 8], y 'p8-fam1' | `np.random.seed(0)`, then `200.59312747857646 + -18.259599468744238 * np.random.standard_normal(1782)` | — | 1764–1781 | 0 of 17 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `figure_points.csv`, `figure_axes.csv`, `figure_errorbars.csv`, `figure_stars.csv` | dots, axes, red diamonds and caps, star labels read from page 8 of the PDF |
| `recipe.csv` | per group: stream start, `loc`, `scale`, fit |
| `replay.py`, `checks.py` | regenerate and compare (NumPy); supporting observations (needs SciPy) |
| `compare.csv` | written by `replay.py`: published, generated, diff per dot |
| `extract_points.py`, `fit_groups.py`, `scan_pdf.py`, `screen/` | how the recipe was found (PyMuPDF and the PDF in `sources/` for the first and third); saved outputs |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |
| `make_overlays.py`, `overlays/` | draws the figure overlays above (PyMuPDF, matplotlib; needs the PDF in `sources/`) |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
python make_overlays.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding statement). "This research was supported by Secretaría de Investigación y Posgrado (SIP)—Instituto Politécnico Nacional (IPN); SIP code SIP20240926."
