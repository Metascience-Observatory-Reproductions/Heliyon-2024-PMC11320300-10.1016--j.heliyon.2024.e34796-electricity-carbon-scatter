# Reproducing data in "Optimal operation of energy-intensive load considering electricity carbon market" with a random number generator

**Summary**

- In Fig. 3 (page 10), the scatter plot of "Total carbon emissions/tCO2" against "Electricity consumption/MWh", **79 of the 80 data markers** have an x position equal to `500 + 87000·rand` for consecutive draws 2115–2214 of MATLAB's default random stream (Mersenne Twister, seed 5489), in plotting order. Of those 100 draws, 21 are not shown.
- The paper prints no numbers for this figure, so the comparison is between marker positions in the vector graphics and the generator. They agree within 2 MWh (largest difference 1.51 MWh on an axis of 0–90,000), the precision of the PDF coordinates.
- The paper presents the plot as the electricity-to-carbon model of "a paper enterprise" built from "the previous 12 months" of company data. It does not say the consumption values were generated, and the plot has 80 points per series.
- Over the other 297 windows of 100 draws in the first 30,000 draws, at most 2 of the 80 markers match a draw; the expected number by chance is about 0.4.
- The y values (emissions, both series) are not reproduced by any generator the screen tried.

## Paper

Zhou B., Li J., Liu Q., Li G., Gu P., Ning L., Wang Z. "Optimal operation of energy-intensive load considering electricity carbon market." *Heliyon* 2024; 10(15): e34796. [doi:10.1016/j.heliyon.2024.e34796](https://doi.org/10.1016/j.heliyon.2024.e34796) · [Europe PMC](https://europepmc.org/article/PMC/PMC11320300).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Figure

The values are in Fig. 3, caption "Electricity carbon model of a paper enterprise." It is a MATLAB-style scatter plot of two series, "true value" (red stars) and "simulated value" (blue circles); the two series share each point's x. The text under "Example analysis, 4.1" says: "Selecting the electricity consumption, production output, and carbon emissions of the company for the previous 12 months, the models for electricity-to-carbon emissions, electricity-to-production output, and production output-to-carbon emissions are established after removing anomalous data in terms of unit product energy consumption and unit product electricity consumption." and: "The electricity-carbon model excludes a set of monthly data after data processing, and the coefficient of determination R2 is 0.9622." The Data availability statement reads "Data included in article/referenced in article." The article text contains none of the words simulated, random, synthetic, hypothetical or illustrative (the figure legend's "simulated value" labels the second series).

`fig3_markers.csv` transcribes the 80 data markers of each series from the PDF's vector graphics (`extract_markers.py`, needs the PDF in `sources/` and PyMuPDF), converted to data units with the plot's own tick marks, together with the raw page positions in points. Each series also has one legend sample, which is not a data point.

## Finding

MATLAB's default generator reproduces the x positions (the authors say they used MATLAB, "solved using MATLAB with the CPLEX solver"):

```matlab
rng('default')                          % a fresh MATLAB session: Mersenne Twister, seed 5489
u = rand(2215, 1);                      % draws 0-2214 of the stream
skipped = [2116 2119 2126 2135 2136 2143 2148 2152 2154 2157 2159 2168 2175 2183 2191 2192 2195 2198 2202 2204 2213];
kept = setdiff(2115:2214, skipped);     % 79 draws, in order
x = 500 + 87000 * u(kept + 1);          % Electricity consumption/MWh of markers 1-79
disp(x(1:5)')
```

- **Range.** The x values are uniform on 500–87,500 MWh (500 and 87,000 are the round constants that fit; a free fit gives 499.6 + 87,000.7·u, and the round constants leave a largest difference of 1.51 MWh, see item 1 of the checks). The plotted x runs from 3,056 to 85,634.
- **Stream position.** The markers use draws 2115–2214, 2,115 draws after the start of the stream. Markers 1–79 are, in drawing order, 79 of the 100 draws in that range, always in increasing order. The 21 unused draws (listed above, 0-based) would have given x between 1,750 and 84,191 MWh.
- **Marker 80** (x = 3,056 MWh, the smallest) is not at any draw within the first 2,215; see "Not explained".
- **Precision.** PDF coordinates are stored with about 0.003 pt of scatter, which is about 1.5 MWh here. "Reproduced" means within 2.0 MWh of the generator; it is not an equality at printed digits. The screen's fit, with free offset and scale, leaves the same scatter.

Run `python replay.py` (NumPy only), or `octave replay.m` / MATLAB. It writes `compare.csv`, exits non-zero on any mismatch and prints:

    79 of 79 claimed markers reproduced within 2.0 MWh (80 data markers in the figure; marker 80 not identified).

## Published vs generated values

First and last markers (all 80 in `compare.csv`; "published" is the marker position read from the figure and calibrated to data units):

<table>
<tr><th rowspan="2">marker</th><th rowspan="2">draw (0-based)</th><th colspan="3">Electricity consumption/MWh</th></tr>
<tr><th>published (read from Fig. 3)</th><th>generated, 500 + 87000&middot;u</th><th>difference</th></tr>
<tr><td>1</td><td>2115</td><td>9933.9</td><td>9934.0</td><td>-0.1</td></tr>
<tr><td>2</td><td>2117</td><td>54273.9</td><td>54273.9</td><td>-0.0</td></tr>
<tr><td>3</td><td>2118</td><td>49841.5</td><td>49841.6</td><td>-0.1</td></tr>
<tr><td>4</td><td>2120</td><td>65411.1</td><td>65411.2</td><td>-0.1</td></tr>
<tr><td>5</td><td>2121</td><td>58139.2</td><td>58138.9</td><td>+0.3</td></tr>
<tr><td>75</td><td>2209</td><td>7929.3</td><td>7929.6</td><td>-0.3</td></tr>
<tr><td>76</td><td>2210</td><td>5488.2</td><td>5488.6</td><td>-0.4</td></tr>
<tr><td>77</td><td>2211</td><td>55260.9</td><td>55262.2</td><td>-1.3</td></tr>
<tr><td>78</td><td>2212</td><td>69768.8</td><td>69767.6</td><td>+1.2</td></tr>
<tr><td>79</td><td>2214</td><td>30541.8</td><td>30541.8</td><td>+0.0</td></tr>
<tr><td>80</td><td></td><td>3056.4</td><td>not identified</td><td></td></tr>
</table>

## Figure overlays

Red ring: a published marker whose x position the generator reproduces (each marker has a red star and a blue circle at the same x, both are ringed). Black `+`: the generated value, at the marker's own y position. Grey ring: a marker that is not reproduced (marker 80). Run `python make_overlays.py` to redraw them.

![Figure 3: 79 of 80 points reproduced](overlays/figure_3_overlay.png)

Figure 3 of Zhou et al. 2024 (CC BY-NC 4.0), with markers added.

![Figure 3, close-up of the 22 markers with the smallest x](overlays/figure_3_zoom_low_x.png)

Figure 3 of Zhou et al. 2024 (CC BY-NC 4.0), with markers added.

## Supporting observations (`python checks.py`)

1. **Both series use the same x.** Each blue circle is within 0.0013 pt of its red star in x (`extract_markers.py` prints this). The 80 x values lie between 3,056 and 85,634 MWh.
2. **Chance level.** 79 of 80 markers have a draw within 2 MWh in the window 2115–2214. In 297 other windows of 100 draws (positions 0–29,999) the mean is 0.35 markers and the maximum 2; about 0.37 are expected.
3. **The unused draws.** Of the 100 draws, the 21 not shown span 1,750–84,191 MWh; 2 would have fallen below the plotted minimum of 3,056 MWh. The paper says "removing anomalous data" and that the model "excludes a set of monthly data after data processing", but does not say how many rows or which.
4. **Number of points.** The text refers to "the previous 12 months" and "monthly data"; each series has 80 points.
5. **R² of 0.9622 does not reproduce from the plot.** A linear fit of emissions on consumption gives R² = 0.938 (true value) and 0.926 (simulated value) for the 80 plotted points. The paper does not say which points the R² uses.
6. **The y values are unrelated to the stream.** Emissions, or emissions per MWh, against the stream at any offset within ±2000 draws of the x draws: largest |r| 0.35–0.42.
7. **Screen.** `screen/screen_summary.txt` records an `rngdetect` screen of all eight columns of `screen/fig3_columns.csv` (CPU, 88 sequences): the only hits are the x columns, six runs of 6–8 consecutive markers at draws 2127, 2137, 2160, 2176, 2184 and 2205 (all numpy_legacy uniform, seed 5489). The four y and ratio columns have none.

## Not explained

- **Marker 80** (x = 3,056.4 MWh): no draw within 0–2214 comes within 2 MWh (draws 15008 and 27857 do, which is what chance gives over 30,000 draws). It could be a point entered separately, or one from other code.
- **The 21 unused draws** and **what drew 2,115 values before the first marker.** Neither is identified.
- **The y values** of both series, and the paper's R² of 0.9622. No generator tried gives them; they may be real measurements, or generated by code or a stream the screen does not cover.
- **Why the x values have this form.** A placeholder, a generated example inside a real-data study, or padding a small data set would each fit; none is stated.
- **Marker position limits.** Positions are known to ~0.003 pt; a different pair of constants within that range would fit as well.

## Open checks

- Whether the authors' data (the 12 monthly records) exist elsewhere, and whether an earlier version of the work (thesis, conference paper) shows the same figure.
- The y values were not tested against MATLAB's `randn` or other distributions inside this repo. A quick off-repo scan of `randn` found nothing, but it is not included here.
- The paper's other figures and tables were not searched beyond the screen's findings.

## Technical notes

- Stream positions are 0-based doubles. MATLAB's `rand` takes two 32-bit outputs per double, as NumPy's `RandomState.random_sample` does, so `np.random.RandomState(5489).random_sample()` and MATLAB's default `rand` agree. In MATLAB `u(k + 1)` is the draw at position `k`.
- Octave has no MATLAB-equivalent `rng('default')`; `replay.m` loads the state from `mt19937_seed5489_state.txt` (624 words, then `1`).
- **The replay kit disagrees on purpose.** `rngdetect_replay_kit/` replays the screen's own fit of 8 markers in page points (draws 2205–2212, `181.0 + 193.43·u`) and counts a value as reproduced only at float32 precision (about 3 × 10⁻⁸ pt), so it reports "0 of 6 claimed values reproduced (6 more within the screen's fit tolerance)". PDF positions carry about 0.003 pt of scatter, so no marker can match at that precision; this repository's `replay.py` states the tolerance (2 MWh) and covers all 79 markers in data units.
- Axis calibration: x ticks every 10,000 MWh at 179.899 pt (0) and 379.998 pt (90,000); y ticks every 200,000 tCO2 between 652.1115 pt (0) and 494.182 pt (1,200,000).

## Status

- Found with `rngdetect` version 0.1.0 (PDF figure screen, 2026-11-18).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match. It does not establish how or why the values entered the figure.

## About this reproduction

This repository documents one paper. A short script reproduces values that the paper
presents as data or results exactly from a standard random-number generator with a
well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
authors probably used that language), so you do not need to trust any detection tool: run
them and compare the output with the published values.

The match was replayed independently and reviewed against the paper's text. The scripts and
this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
cell it reports as reproduced equals the published value, and any published cell that does
not reproduce is listed under "Not explained".

**Reading it.** A reproduced column shows that the published numbers equal a generator's
output. It does not show how they got there. There can be innocent explanations, such as a
placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
anonymisation. The sections above state what the paper says about the values and what is
still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | https://pmc-oa-opendata.s3.amazonaws.com/PMC11320300.1/PMC11320300.1.pdf [page 10], x 'p10-fam0' | `np.random.seed(5489)`, then `181.00853757035753 + 193.43167246893682 * np.random.random_sample(2213)` | `rng('default')`, then `181.00853757035753 + 193.43167246893682 * rand(2213, 1)` | 2205–2212 | 0 of 6 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **MATLAB.** `rng(seed); rand` gives the same stream as NumPy's `RandomState(seed).random_sample`;
  `rng('default')` is seed 5489. `replay.m` runs in MATLAB and in GNU Octave (Octave loads the
  MT19937 state file).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | the paper, the figure, the generating recipe, checks, what is not explained, status |
| `fig3_markers.csv` | the 80 data markers of Fig. 3, read from the PDF (data units and page points) |
| `extract_markers.py` | reads the markers from the article PDF in `sources/` (needs PyMuPDF) |
| `replay.py` | regenerates the x values with NumPy and compares every marker; exits non-zero on any mismatch |
| `replay.m`, `mt19937_seed5489_state.txt` | the same recipe in MATLAB/Octave, and the state file Octave loads |
| `make_overlays.py`, `overlays/` | draws the reproduced markers and generated values on Fig. 3 (needs PyMuPDF and matplotlib, and the PDF in `sources/`) |
| `checks.py` | consistency checks that need no random-number generator beyond NumPy's stream |
| `compare.csv` | published value, generated value (the generator's exact output) and difference, written by `replay.py` |
| `screen/` | the columns screened with `rngdetect` and the screen's summary |
| `sources/` | the article PDF for local reference; not committed (see `.gitignore`) |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.m` (MATLAB/Octave), and the `compare.csv` they write |

## Run

    pip install -r requirements.txt
    python replay.py
    python checks.py
    python make_overlays.py
    octave --no-gui --quiet replay.m
    cd rngdetect_replay_kit && python replay.py && octave --no-gui --quiet replay.m

**Funding stated** (Acknowledgement). "This research was funded in part by the National Natural Science Foundation of China, grant number U22B20115, 52307195 and 52307005, in part by the Applied Fundamental Research Program of Liaoning Province, grant number 2023JH2/101600036, in part by the Science and Technology Projects in Liaoning Province, grant number 2022-MS-110, and in part by the Guangdong Basic and Applied Basic Research Foundation, grant number 2021A1515110778."
