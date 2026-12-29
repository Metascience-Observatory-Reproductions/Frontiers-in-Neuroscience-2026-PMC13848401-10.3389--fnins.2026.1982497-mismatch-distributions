# Reproducing data in "A hardware-aware open-source framework for design space exploration of mixed-signal spiking neural networks" with a random number generator

## Summary

- All 24,000 dots of Supplementary Figure S7 (48 boxes of 500, "Cadence MC" and "Python" in 24 panels) reproduce from `np.random.seed(42)` and 500 `np.random.normal(mean, sd)` draws per box, in order (one box `np.random.lognormal`), draws 0-23,999. Their horizontal spread is the next 24,000 draws.
- The figure presents the "Cadence MC" boxes as Cadence Spectre Monte Carlo results and the "ISI Changes" boxes as circuit and model outputs. In 15 of 24 panels both boxes use the same mean and SD.
- The μ and σ printed in each panel ("extracted from circuit-level simulations") equal the mean and SD of that panel's generated "Cadence MC" dots in 24 of 24 panels.
- The μ and σ printed on main-text Figure 15 (Axon-Hillock, "reference Cadence data") equal the mean and SD of a fresh seed-42 run of the same row's "Cadence MC" recipe, 4 of 4 pairs.

## Paper

Sayma Nowshin Chowdhury, Vineeta Nair, Taseen Forhad, Aishwarya Natarajan, Corey Hart, Sahil Shah. "A hardware-aware open-source framework for design space exploration of mixed-signal spiking neural networks". *Frontiers in Neuroscience* 20 (2026), article 1982497. DOI [10.3389/fnins.2026.1982497](https://doi.org/10.3389/fnins.2026.1982497); Europe PMC [PMC13848401](https://europepmc.org/article/PMC/PMC13848401).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** Open the supplementary file `Data_Sheet_1.pdf` (Supplementary Material of the article, https://www.frontiersin.org/articles/10.3389/fnins.2026.1982497/full#supplementary-material, also on Europe PMC). Page 7 is Figure S7: five rows of panels, (a) Standard LIF to (e) Adaptive LIF, each panel a pair of box plots "Cadence MC" (red dots) and "Python" (blue dots) with 500 dots each. `figure_S7_points.csv` in this repository lists every dot (panel, box, dot number in drawing order, centre on the page in points, and its value on the panel's y axis from the panel's own tick labels). `extract_figure_points.py` writes it from the PDF, so it can be checked against the original.
2. **Get the code.**
   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/Frontiers-in-Neuroscience-2026-PMC13848401-10.3389--fnins.2026.1982497-mismatch-distributions.git
   cd Frontiers-in-Neuroscience-2026-PMC13848401-10.3389--fnins.2026.1982497-mismatch-distributions
   ```
3. **Install.** Python 3, then
   ```
   pip install -r requirements.txt
   ```
   The replay uses NumPy's legacy `RandomState` stream (`np.random.seed`, `np.random.normal`), which has not changed between NumPy versions. PyMuPDF, matplotlib and Pillow are only needed for `extract_figure_points.py` and `make_overlays.py`.
4. **Run the replay.**
   ```
   python replay.py
   ```
   It prints:
   ```
   Supplementary Figure S7 (Data_Sheet_1.pdf, page 7): NumPy np.random.seed(42),
   500 np.random.normal(mean, sd) draws per box (one box np.random.lognormal), draws 0-23999;
   horizontal jitter draws 24000-47999
     row (a): 4000 of 4000 dot heights reproduced
     row (b): 4000 of 4000 dot heights reproduced
     row (c): 6000 of 6000 dot heights reproduced
     row (d): 4000 of 4000 dot heights reproduced
     row (e): 6000 of 6000 dot heights reproduced
   largest |page y - generated y|: 1.0e-03 pt (tolerance 0.002 pt)
   horizontal jitter: 24000 of 24000 dot x positions reproduced (box position + normal(0, 0.04))
   24000 of 24000 plotted dot heights in Figure S7 reproduced
   ```
   Success is the last line `24000 of 24000 ...` and exit status 0. It writes `compare.csv`: for every dot the published value, the generated value and their difference, in axis units and in page points.
5. **Check it by hand, without this repository's code.** In a plain Python session:
   ```python
   import numpy as np
   np.random.seed(42)
   cmem = np.random.normal(505.5, 0.2455, 500)  # Figure S7(a), Cmem, 'Cadence MC' box
   print(np.round(cmem[:5], 4))
   ```
   prints `[505.6219 505.4661 505.659  505.8739 505.4425]`. These are the first five red dots drawn in panel (a) "Cmem Mismatch" (rows 2-6 of `figure_S7_points.csv`), whose centres read 505.6219, 505.4661, 505.6590, 505.8739 and 505.4425 fF on the panel's axis.

## The figure

Supplementary Figure S7 compares, for five neuron circuits, the spread of circuit parameters and of the inter-spike interval (ISI), "Cadence MC" against "Python". Caption: "Comparison of parameter mismatch distributions between Cadence Monte Carlo simulations and the Python models across five neuron implementations. Annotated values indicate the target mean (µ) and standard deviation (σ) extracted from circuit-level simulations." (Supplementary Material, Figure S7).

What the paper says about these values:

- Supplementary Material, section 3 "Mismatch analysis": "physical parameter mismatch distributions were extracted directly from Monte Carlo simulations in Cadence Spectre. Key process-sensitive parameters as listed in Table S1 were modeled as normal distributions characterized by their circuit level mean (µ) and standard deviation (σ) (as depicted in Fig. S7). These statistical bounds were subsequently incorporated into the Python models using vectorized Gaussian random sampling." It ends: "the models closely match the Cadence MC simulation, confirming that the framework accurately reflects non-ideal hardware variability as well."
- Main text, Mismatch analysis: "device parameter mismatch extracted from Cadence Monte Carlo simulations (500 runs) is embedded directly into the neuron's state update dynamics." and "The parameter mismatch variations induced in Cadence simulations were mapped into the Python model as depicted in Figure 15 correspondingly, the resulting ISI variations were evaluated to confirm that the Python predictions closely match the Cadence calculations."
- Main text, Figure 15 caption: "Monte Carlo mismatch distribution comparison (N = 500) between transistor-level Cadence Specter simulations and the PyTorch behavioral model for the Axon-Hillock neuron" and "Mean (μ) and standard deviation (σ) values of the reference Cadence data are annotated."
- Data availability: "The datasets presented in this study can be found in online repositories." The supplement (section 5, "Code") links the authors' GitLab repository (code.umd.edu/sshah389/mixed-signal-snns).

The supplement thus discloses Gaussian sampling for the Python models' parameters. It presents the "Cadence MC" boxes as Cadence Spectre Monte Carlo results, and the "ISI Changes" boxes as the ISI each version produces. We found no statement that the "Cadence MC" values or either ISI box were drawn from a random-number generator, and the authors' repository (checked at commit 0bbf0e9) contains no figure script and no `np.random.seed(42)`; its neuron models sample with `torch.normal`.

## Finding

Every dot height in Figure S7 equals the output of this program (NumPy):

```python
import numpy as np

np.random.seed(42)
N = 500  # dots per box

# Row (a) Standard LIF: "Cadence MC" boxes (draws 0-1999), then "Python" boxes (2000-3999)
a_cadence_Cmem = np.random.normal(505.5, 0.2455, N)   # fF
a_cadence_Vth = np.random.normal(533.5, 5.398, N)     # mV
a_cadence_gleak = np.random.normal(12.38, 1.6, N)     # nS
a_cadence_ISI = np.random.normal(5.516, 0.792, N)     # us
a_python_Cmem = np.random.normal(505.5, 0.2455, N)
a_python_Vth = np.random.normal(533.5, 5.398, N)
a_python_gleak = np.random.normal(12.38, 1.6, N)
a_python_ISI = np.random.normal(5.96, 1.723, N)

# Row (b) Schmitt LIF: Cadence MC (draws 4000-5999), Python (6000-7999)
b_cadence_Vth = np.random.normal(568.53, 4.223, N)    # mV
b_cadence_Cmem = np.random.normal(505.51, 0.24, N)    # fF
b_cadence_gleak = np.random.normal(78.71, 20.195, N)  # nS
b_cadence_ISI = np.random.normal(2.06, 0.034, N)      # us
b_python_Vth = np.random.normal(568.53, 4.223, N)
b_python_Cmem = np.random.normal(505.51, 0.24, N)
b_python_gleak = np.random.normal(76.54, 9.6, N)
b_python_ISI = np.random.normal(2.17, 0.045, N)

# Row (c) Hodgkin-Huxley: Cadence MC (draws 8000-10999), Python (11000-13999)
c_cadence_Cmem = np.random.normal(210, 8, N)          # fF
c_cadence_gating = np.random.normal(107, 5, N)        # fF
c_cadence_INa = np.random.normal(153.1, 0.3, N)       # nA
c_cadence_IK = np.random.normal(163.7, 0.3, N)        # nA
c_cadence_gleak = np.random.normal(42.34, 0.08, N)    # nS
c_cadence_ISI = np.random.normal(8.8, 0.5, N)         # us
c_python_Cmem = np.random.normal(210, 8, N)
c_python_gating = np.random.normal(106, 5, N)
c_python_INa = np.random.normal(153.1, 0.3, N)
c_python_IK = np.random.normal(163.7, 0.3, N)
c_python_gleak = np.random.normal(42.34, 0.08, N)
c_python_ISI = np.random.normal(8.8, 0.45, N)

# Row (d) Axon Hillock: Cadence MC (draws 14000-15999), Python (16000-17999)
d_cadence_Vth = np.random.normal(481.1, 0.3686, N)    # mV
d_cadence_Cmem = np.random.normal(440.7, 22.56, N)    # fF
d_cadence_Cfb = np.random.normal(22.64, 1.159, N)     # fF
d_cadence_ISI = np.random.normal(14.44, 0.5543, N)    # ns
d_python_Vth = np.random.normal(481.1, 0.3686, N)
d_python_Cmem = np.random.normal(440.59, 22.5, N)
d_python_Cfb = np.random.normal(22.64, 1.15, N)
d_python_ISI = np.random.normal(14.42, 0.548, N)

# Row (e) Adaptive LIF: Cadence MC (draws 18000-20999), Python (21000-23999)
e_cadence_Vth = np.random.normal(428, 6.43, N)        # mV
e_cadence_Cmem = np.random.normal(413.5, 20.68, N)    # fF
e_cadence_Ileak = np.random.normal(21.14, 2.272, N)   # nA
e_cadence_Irfr = np.random.normal(5.635, 0.086, N)    # nA
e_cadence_Iadap = np.random.normal(20.64, 7.916, N)   # nA
e_cadence_ISI = np.random.lognormal(np.log(1.9), 0.4, N)  # us
e_python_Vth = np.random.normal(428, 6.43, N)
e_python_Cmem = np.random.normal(413.5, 20.68, N)
e_python_Ileak = np.random.normal(21.14, 2.272, N)
e_python_Irfr = np.random.normal(5.635, 0.086, N)
e_python_Iadap = np.random.normal(20.64, 7.916, N)
e_python_ISI = np.random.normal(2.6, 0.18, N)

# Plotting (draws 24000-47999): each panel's two boxes, Cadence MC at x = 1 and
# Python at x = 2, with the dots spread sideways by normal(0, 0.04)
panels = [
    (a_cadence_Cmem, a_python_Cmem), (a_cadence_Vth, a_python_Vth),
    (a_cadence_gleak, a_python_gleak), (a_cadence_ISI, a_python_ISI),
    (b_cadence_Vth, b_python_Vth), (b_cadence_Cmem, b_python_Cmem),
    (b_cadence_gleak, b_python_gleak), (b_cadence_ISI, b_python_ISI),
    (c_cadence_Cmem, c_python_Cmem), (c_cadence_gating, c_python_gating),
    (c_cadence_INa, c_python_INa), (c_cadence_IK, c_python_IK),
    (c_cadence_gleak, c_python_gleak), (c_cadence_ISI, c_python_ISI),
    (d_cadence_Vth, d_python_Vth), (d_cadence_Cmem, d_python_Cmem),
    (d_cadence_Cfb, d_python_Cfb), (d_cadence_ISI, d_python_ISI),
    (e_cadence_Vth, e_python_Vth), (e_cadence_Cmem, e_python_Cmem),
    (e_cadence_Ileak, e_python_Ileak), (e_cadence_Irfr, e_python_Irfr),
    (e_cadence_Iadap, e_python_Iadap), (e_cadence_ISI, e_python_ISI),
]
dots = []  # (x, y) of every plotted dot
for cadence, python in panels:
    dots.append((np.random.normal(1, 0.04, N), cadence))
    dots.append((np.random.normal(2, 0.04, N), python))
```

- **Distributions.** Each box is 500 draws of `np.random.normal(mean, sd)` with the means and SDs above, in the figure's units, except the "Cadence MC" ISI box of row (e), which is `np.random.lognormal(ln 1.9, 0.4)` (that box is visibly skewed in the figure).
- **Order.** One seed, one pass: in each row the "Cadence MC" boxes, then the "Python" boxes, rows (a) to (e), draws 0-23,999 with no gap. The dots' horizontal positions are the next 24,000 draws (`normal(1 or 2, 0.04)`), so data and plot came from one run.
- **Same constants.** In 15 of 24 panels both boxes use the same mean and SD. The other nine: the five ISI panels, Schmitt LIF gleak, Hodgkin–Huxley gating capacitance, Axon Hillock Cmem and Cfb.
- **ISI.** The "ISI Changes" boxes, described as the resulting spike-timing variation, are drawn directly as normal (once lognormal) numbers, not computed from the sampled parameters.
- **Not stated.** The paper does not say that the "Cadence MC" or ISI values were drawn from a random-number generator.

"How to reproduce" above runs and checks this.

## Published vs generated values

First dot of each box, in the panel's axis units (fF, mV, nS, nA, µs or ns), rows in draw order. The published value is the dot's centre on the page read through the panel's tick labels; it agrees with the generated value to within 0.002 pt on the page (largest 0.001 pt). All 24,000 dots are in `compare.csv`.

| panel | Cadence MC draws | dot 1 published | dot 1 generated | Python draws | dot 1 published | dot 1 generated |
|---|---|---|---|---|---|---|
| (a) Cmem | 0-499 | 505.6 | 505.6 | 2000-2499 | 505.3 | 505.3 |
| (a) Vth | 500-999 | 538.5 | 538.5 | 2500-2999 | 536.6 | 536.6 |
| (a) gleak | 1000-1499 | 14.62 | 14.62 | 3000-3499 | 9.328 | 9.328 |
| (a) ISI | 1500-1999 | 6.132 | 6.132 | 3500-3999 | 7.994 | 7.994 |
| (b) Vth | 4000-4499 | 564.9 | 564.9 | 6000-6499 | 563.8 | 563.8 |
| (b) Cmem | 4500-4999 | 505.3 | 505.3 | 6500-6999 | 505.8 | 505.8 |
| (b) gleak | 5000-5499 | 70.15 | 70.15 | 7000-7499 | 84.08 | 84.08 |
| (b) ISI | 5500-5999 | 2.084 | 2.084 | 7500-7999 | 2.248 | 2.248 |
| (c) Cmem | 8000-8499 | 209.7 | 209.7 | 11000-11499 | 200.6 | 200.6 |
| (c) Gating Caps (Cn,Ck) | 8500-8999 | 119.5 | 119.5 | 11500-11999 | 108.8 | 108.8 |
| (c) INa | 9000-9499 | 153.3 | 153.3 | 12000-12499 | 153.5 | 153.5 |
| (c) IK | 9500-9999 | 163.6 | 163.6 | 12500-12999 | 163.9 | 163.9 |
| (c) gleak | 10000-10499 | 42.29 | 42.29 | 13000-13499 | 42.34 | 42.34 |
| (c) ISI | 10500-10999 | 9.571 | 9.571 | 13500-13999 | 8.994 | 8.994 |
| (d) Vth | 14000-14499 | 481 | 481 | 16000-16499 | 481.4 | 481.4 |
| (d) Cmem | 14500-14999 | 467.2 | 467.2 | 16500-16999 | 420.2 | 420.2 |
| (d) Cfb | 15000-15499 | 22.47 | 22.47 | 17000-17499 | 22.25 | 22.25 |
| (d) ISI | 15500-15999 | 14.39 | 14.39 | 17500-17999 | 15.1 | 15.1 |
| (e) Vth | 18000-18499 | 430.1 | 430.1 | 21000-21499 | 444.1 | 444.1 |
| (e) Cmem | 18500-18999 | 412.4 | 412.4 | 21500-21999 | 435 | 435 |
| (e) Ileak,eff | 19000-19499 | 21.74 | 21.74 | 22000-22499 | 18.06 | 18.06 |
| (e) Irfr,eff | 19500-19999 | 5.664 | 5.664 | 22500-22999 | 5.657 | 5.657 |
| (e) Iadap,eff | 20000-20499 | 23.4 | 23.4 | 23000-23499 | 38.05 | 38.05 |
| (e) ISI | 20500-20999 | 1.224 | 1.224 | 23500-23999 | 2.604 | 2.604 |

## Figure overlays

Red ring: published dot that the generator reproduces; black `+`: the generated value at the dot's own x position; grey ring: published dot not reproduced (there are none; the grey open circles visible in both panels are the figure's own outlier markers). Each box is labelled below its panel with its draws and recipe.

![Figure S7: 24,000 of 24,000 points reproduced](overlays/figure_S7_overlay.png)

Figure S7 of Chowdhury et al. 2026 (CC BY 4.0), with markers added.

## Supporting observations

`python checks.py` prints these:

1. **The boxes are drawn from the dots.** In all 48 boxes the edges equal the dots' quartiles, the solid line their median, the dashed red line their mean, the whiskers the extreme dots within 1.5 × IQR; the 196 outlier circles are the dots beyond (within 0.002 pt).
2. **The printed μ and σ are the generated "Cadence MC" sample.** In 24 of 24 panels the annotated μ / σ, described as "extracted from circuit-level simulations", equal the mean and SD (ddof = 0) of that panel's 500 "Cadence MC" dots, to the printed digits, and in 0 of 24 those of the "Python" dots. Example: panel (a) Cmem, annotated 505.50 / 0.241; generated from `normal(505.5, 0.2455)` draws 0-499, sample 505.50 / 0.241.
3. **Shared constants.** 15 of 24 panels draw both boxes with the same mean and SD (list in the output).
4. **The constants are those of the authors' code** (linked GitLab repository). `standardLIF.py` has `mu_Cmem,  sigma_Cmem  = 505.5e-15, 245.5e-18`, `mu_Vthr,  sigma_Vthr  = 0.5335,     5.398e-3` and `mu_Gleak, sigma_Gleak = 12.38e-9,   1.600e-9`: both boxes of row (a). `ah_neuron.py` has `Cmem=440.59e-15`, `std=22.50e-15` and `Cfb=22.64e-15`, `std=1.150e-15`: the "Python" boxes of row (d); its "Cadence MC" boxes use 440.7, 22.56 and 22.64, 1.159. The SDs in `lif_neuron.py` (`6.43e-3`, `20.68e-15`, `2.272e-9`, `7.916e-9`) are those of both boxes of row (e).
5. **Main-text Figure 15.** See the next section.
6. **Control.** The same program from seeds 0, 1, 41, 43 and 123 places 1 to 5 of the 24,000 dots within the tolerance by chance; seed 42 places all 24,000.

## Main-text Figure 15

Figure 15 shows the Axon-Hillock comparison again ("Cadence MC" against "PyTorch Model", N = 500), as a raster image with its own annotations: Vth 481.10 / 0.361 mV, Cmem 441.42 / 22.042 fF, Cfb 22.77 / 1.170 fF, ISI 14.46 / 0.545 ns, described as "Mean (μ) and standard deviation (σ) values of the reference Cadence data". These differ from the row (d) annotations of Figure S7 (for example 441.77 / 22.697 fF), but they equal, 4 of 4, the mean and SD of the row (d) "Cadence MC" recipe run on its own from a fresh `np.random.seed(42)`: Vth `normal(481.1, 0.3686)` draws 0-499, Cmem `normal(440.7, 22.56)` draws 500-999, Cfb `normal(22.64, 1.159)` draws 1000-1499, ISI `normal(14.44, 0.5543)` draws 1500-1999. For Cmem, 1 of 199,501 start positions in the first 200,000 draws gives both printed numbers. The dots of Figure 15 are in a raster image and were not compared one by one.

## Not explained

- **Nothing in Figure S7.** All 24,000 dot heights and all 24,000 horizontal positions reproduce.
- **Figure 15 dots.** Only the printed annotations were checked; the raster dots, boxes and the "PyTorch Model" boxes were not compared.
- **Constants that differ from the code.** Why the "Cadence MC" boxes of Schmitt LIF gleak and Axon Hillock Cmem and Cfb use other constants than the "Python" boxes, while the other 15 panels share them, is not stated.

## Open checks

- Whether Cadence Spectre Monte Carlo results (500 runs per circuit) exist apart from these figures, and how the σ values in the authors' code were obtained.
- The supplement's "modeled as normal distributions characterized by their circuit level mean (µ) and standard deviation (σ) (as depicted in Fig. S7)" could be read as describing the boxes as fitted normals; the figure labels them "Cadence MC". A reader should weigh this.
- Figures 9 and 10 (raster images) were not checked. No earlier version (preprint, thesis) was searched for.

## Technical notes

- **Positions and tolerance.** Each dot is a small filled circle 1.08 pt wide; `extract_figure_points.py` takes its centre. `replay.py` converts each generated value to a page position with a straight line through the panel's labelled y ticks (largest tick residual 7e-5 axis units, `figure_S7_axes.csv`) and counts a dot when it lies within 0.002 pt of that position. The largest offset is 0.001 pt.
- **The replay kit's count.** The kit below (written by the screen) replays the 16,000 dots the screen found, in page coordinates, one fitted line per block, with a tolerance of about 1e-8 pt (the precision of the coordinates as stored), so its table shows about 0 reproduced per block; `replay.py` places all of them within 0.002 pt. The kit stops at draw 15,999 because the screen's index holds 16,000 draws; rows (d) "Python" and (e) were found here by extending the stream.
- **Draw order and layout.** In rows (b), (d) and (e) the threshold-voltage boxes are drawn first but plotted in the second panel; the jitter draws follow the same order, panel by panel, "Cadence MC" then "Python".
- **Lognormal.** `np.random.lognormal(m, s)` is `exp(m + s z)` with the same standard-normal draw z, so it uses one draw per value like `np.random.normal`.

## Status

- Found with `rngdetect` version 0.6.1 (PMC Open Access supplementary-file screen, supplementary PDF, 2026-12-20).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Opus 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | Data_Sheet_1.pdf [page 7], y 'p7- | `np.random.seed(42)`, then `134.78619448894383 + -7.369800085107945 * np.random.standard_normal(500)` | — | 0–499 | 0 of 498 |
| F1B2 | Data_Sheet_1.pdf [page 7], y 'p7- | `np.random.seed(42)`, then `134.786147192629 + -7.369796808510252 * np.random.standard_normal(2500)` | — | 2000–2499 | 0 of 500 |
| F1B3 | Data_Sheet_1.pdf [page 7], y 'p7- | `np.random.seed(42)`, then `136.0667038442124 + -7.557970695637463 * np.random.standard_normal(1000)` | — | 500–999 | 0 of 499 |
| F1B4 | Data_Sheet_1.pdf [page 7], y 'p7- | `np.random.seed(42)`, then `136.06680771905832 + -7.557973589548686 * np.random.standard_normal(3000)` | — | 2500–2999 | 1 of 499 |
| F1B5 | Data_Sheet_1.pdf [page 7], y 'p7- | `np.random.seed(42)`, then `132.25772893130036 + -9.017366398973683 * np.random.standard_normal(1500)` | — | 1000–1499 | 0 of 500 |
| F1B6 | Data_Sheet_1.pdf [page 7], y 'p7- | `np.random.seed(42)`, then `132.25778983876253 + -9.017362158811391 * np.random.standard_normal(3500)` | — | 3000–3499 | 0 of 500 |
| F1B7 | Data_Sheet_1.pdf [page 7], y 'p7- | `np.random.seed(42)`, then `138.29854782529895 + -4.189383244397639 * np.random.standard_normal(2000)` | — | 1500–1999 | 0 of 499 |
| F1B8 | Data_Sheet_1.pdf [page 7], y 'p7- | `np.random.seed(42)`, then `135.9499257827218 + -9.114019685501226 * np.random.standard_normal(4000)` | — | 3500–3999 | 0 of 500 |
| F1B9 | Data_Sheet_1.pdf [page 7], y 'p7- | `np.random.seed(42)`, then `233.28572792436685 + -8.979519556491516 * np.random.standard_normal(4500)` | — | 4000–4499 | 1 of 499 |
| F1B10 | Data_Sheet_1.pdf [page 7], y 'p7- | `np.random.seed(42)`, then `233.2858828435942 + -8.979521104641456 * np.random.standard_normal(6500)` | — | 6000–6499 | 0 of 498 |
| F1B11 | Data_Sheet_1.pdf [page 7], y 'p7- | `np.random.seed(42)`, then `235.52589833024848 + -7.7964816939357435 * np.random.standard_normal(5000)` | — | 4500–4999 | 0 of 499 |
| F1B12 | Data_Sheet_1.pdf [page 7], y 'p7- | `np.random.seed(42)`, then `235.52577046988338 + -7.796480195032554 * np.random.standard_normal(7000)` | — | 6500–6999 | 0 of 500 |
| F1B13 | Data_Sheet_1.pdf [page 7], y 'p7- | `np.random.seed(42)`, then `236.86136634107896 + -9.827382468182794 * np.random.standard_normal(5500)` | — | 5000–5499 | 1 of 498 |
| F1B14 | Data_Sheet_1.pdf [page 7], y 'p7- | `np.random.seed(42)`, then `237.91735493174951 + -4.671596241274383 * np.random.standard_normal(7500)` | — | 7000–7499 | 0 of 499 |
| F1B15 | Data_Sheet_1.pdf [page 7], y 'p7- | `np.random.seed(42)`, then `245.02234984440278 + -5.266579535288347 * np.random.standard_normal(6000)` | — | 5500–5999 | 0 of 500 |
| F1B16 | Data_Sheet_1.pdf [page 7], y 'p7- | `np.random.seed(42)`, then `227.9833936537956 + -6.970473766394262 * np.random.standard_normal(8000)` | — | 7500–7999 | 0 of 500 |
| F1B17 | Data_Sheet_1.pdf [page 7], y 'p7- | `np.random.seed(42)`, then `334.1086560174131 + -7.2467846326395104 * np.random.standard_normal(8500)` | — | 8000–8499 | 1 of 499 |
| F1B18 | Data_Sheet_1.pdf [page 7], y 'p7- | `np.random.seed(42)`, then `334.1085830420099 + -7.2467713188557425 * np.random.standard_normal(11500)` | — | 11000–11499 | 2 of 500 |
| F1B19 | Data_Sheet_1.pdf [page 7], y 'p7- | `np.random.seed(42)`, then `335.459847575227 + -8.179479458173075 * np.random.standard_normal(9000)` | — | 8500–8999 | 0 of 498 |
| F1B20 | Data_Sheet_1.pdf [page 7], y 'p7- | `np.random.seed(42)`, then `337.0955165101441 + -8.179491669365516 * np.random.standard_normal(12000)` | — | 11500–11999 | 0 of 499 |
| F1B21 | Data_Sheet_1.pdf [page 7], y 'p7- | `np.random.seed(42)`, then `337.7971523227043 + -9.56333247659547 * np.random.standard_normal(9500)` | — | 9000–9499 | 0 of 498 |
| F1B22 | Data_Sheet_1.pdf [page 7], y 'p7- | `np.random.seed(42)`, then `337.79715229644205 + -9.563336734636962 * np.random.standard_normal(12500)` | — | 12000–12499 | 1 of 498 |
| F1B23 | Data_Sheet_1.pdf [page 7], y 'p7- | `np.random.seed(42)`, then `333.4561464758292 + -7.25472404892502 * np.random.standard_normal(10000)` | — | 9500–9999 | 1 of 498 |
| F1B24 | Data_Sheet_1.pdf [page 7], y 'p7- | `np.random.seed(42)`, then `333.4561043649063 + -7.254732160735736 * np.random.standard_normal(13000)` | — | 12500–12999 | 1 of 500 |
| F1B25 | Data_Sheet_1.pdf [page 7], y 'p7- | `np.random.seed(42)`, then `338.31791270720527 + -8.366252118568271 * np.random.standard_normal(10500)` | — | 10000–10499 | 0 of 499 |
| F1B26 | Data_Sheet_1.pdf [page 7], y 'p7- | `np.random.seed(42)`, then `338.3180581123989 + -8.366247262538492 * np.random.standard_normal(13500)` | — | 13000–13499 | 1 of 500 |
| F1B27 | Data_Sheet_1.pdf [page 7], y 'p7- | `np.random.seed(42)`, then `334.60830356951953 + -8.44648223391039 * np.random.standard_normal(11000)` | — | 10500–10999 | 0 of 500 |
| F1B28 | Data_Sheet_1.pdf [page 7], y 'p7- | `np.random.seed(42)`, then `334.6082105186086 + -7.601833231726108 * np.random.standard_normal(14000)` | — | 13500–13999 | 0 of 500 |
| F1B29 | Data_Sheet_1.pdf [page 7], y 'p7- | `np.random.seed(42)`, then `436.5609155866081 + -9.193131574256117 * np.random.standard_normal(14500)` | — | 14000–14499 | 0 of 500 |
| F1B30 | Data_Sheet_1.pdf [page 7], y 'p7- | `np.random.seed(42)`, then `436.62680649412636 + -8.080668609635074 * np.random.standard_normal(15000)` | — | 14500–14999 | 0 of 498 |
| F1B31 | Data_Sheet_1.pdf [page 7], y 'p7- | `np.random.seed(42)`, then `435.19843395460543 + -7.794053631977477 * np.random.standard_normal(15500)` | — | 15000–15499 | 0 of 498 |
| F1B32 | Data_Sheet_1.pdf [page 7], y 'p7- | `np.random.seed(42)`, then `441.3222731506602 + -6.71393846355906 * np.random.standard_normal(16000)` | — | 15500–15999 | 1 of 499 |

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
| `README.md` | this write-up |
| `extract_figure_points.py` | reads Figure S7 from `sources/Data_Sheet_1.pdf` (PyMuPDF): dots, ticks, box elements, annotations |
| `figure_S7_points.csv` | the 24,000 dots: panel, box, dot number, page position, value on the axis |
| `figure_S7_axes.csv` | per panel: frame, tick labels and calibration, title, annotated μ and σ |
| `figure_S7_boxes.csv` | per box: quartiles, whisker ends, median and mean lines, outlier circles |
| `replay.py` | regenerates every dot with NumPy and writes `compare.csv`; exit 1 on any mismatch |
| `compare.csv` | published, generated and difference for every dot (y and x) |
| `checks.py` | observations 1-6 |
| `make_overlays.py` | draws `overlays/figure_S7_overlay.png` |
| `fetch_sources.py` | downloads the published PDF that the figure scripts read into `sources/` (public PMC Open Access copy, SHA-256 checked); the scripts call it themselves |
| `overlays/figure_S7_overlay.png` | the published figure beside the same figure with the generated values marked |
| `requirements.txt` | Python packages |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
python make_overlays.py   # first downloads what it reads into sources/ (fetch_sources.py)
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding). "The author(s) declared that financial support was received for this work and/or its publication. This study was supported by Lockheed Martin University Engagement Funds. Sayma Nowshin Chowdhury was funded via DEVCOM Army Research Laboratory under Cooperative Agreement Number W911NF-24-2-0048 starting January 2024."
