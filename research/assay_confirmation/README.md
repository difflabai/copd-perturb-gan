# Can a repeat A549 screen catch losses that a dose curve would skip?

Six of the 168 A549 measurements that calibrated interpolation would have skipped at 2.5 µM fell below half of vehicle abundance in the earlier primary screen. All 168 were above the floor in the secondary dose-series screen. Retain a direct repeat when advancing a compound depends on clearing this floor.

We recovered 958 of the 1,009 previous external compound series in both phases of Broad PRISM at exactly 2.5 µM. Each pair used the same standardized chemical parent and the same STR-verified A549 line. The remaining 51 had no eligible matched pair. Lower barcode abundance can reflect slower growth or cell loss. This single tumor line supplies no COPD donor replication. The two phases came from the same screening program. [Primary and secondary source release](https://depmap.org/repurposing/) · [Matched measurements](line_pairs.csv)

We trained on 570 parents and reserved 388 from 356 scaffolds. Of 290 held-out compounds above half of vehicle on the first screen, 39 crossed to or below that floor on the second. We allowed 58 retests. The primary model found 17 losses and direct ranking found 18. Random ranking would find 7.8 on average. [Frozen protocol](PROTOCOL.md) · [Retest selections](retest_picks.csv)

## Predicting the second measurement

| Forecast | Mean absolute error | Events found in retest budget |
| --- | ---: | ---: |
| Unchanged first margin | 0.759 | 18 / 58 |
| Development median | 0.906 | 8 / 58 |
| Ridge | 0.713 | 18 / 58 |
| 15-neighbor median | 0.682 | 14 / 58 |
| ALZ v17 primary | 0.680 | 17 / 58 |
| ALZ v17 challenger | 0.680 | 17 / 58 |

The primary reduced mean absolute error by 0.080 log2 units against the original primary measurement (95% whole-scaffold interval 0.031 to 0.127). The difference against the local median was −0.002 (−0.032 to +0.029). Better average prediction did not identify more of the losses that mattered to the retest decision. The model missed the promotion rule. [Paired comparisons](paired_errors.csv) · [All predictions](scored.csv)

## Why the earlier zero-loss result changes

The earlier interpolation study omitted **1,581 of 3,027 concentrations across three intermediate doses** with zero observed losses in the seven-dose screen. Only the 2.5 µM point is independently measured here. Across all 958 matched parents, 183 changed sides of the floor. Of the 168 proposed omissions with a matched measurement, roquinimex measured −2.58 log2 on the primary screen and +0.29 on the secondary. Eprosartan measured −1.84 and +0.77. The other four were nafcillin, lafutidine, uric acid and SIB-1757. For 957 parents the secondary value exactly reproduced the earlier curve value within numeric tolerance. The exception, BMS-754807, has released columns labeled 2.5 and 2.50002 µM, pooled in the original nominal-dose curve. Both summaries classify it below the floor. [Prior dose study](../assay_clearance/README.md) · [Frozen omission audit](omission_audit.csv) · [Compound-level comparisons](omission_by_compound.csv)

## An airway-function control at specified exposure

Schmid and colleagues measured ciliary beat frequency in differentiated primary human bronchial cultures from five lungs. In Figure 5A, before rehydration, plotted means after smoke were about 1.3 Hz without drug and 3.3 Hz with 100 nM roflumilast. After air exposure they were about 4.2 and 6.6 Hz. The smoke gain was about 2.0 Hz compared with 2.4 Hz after air. Roflumilast was present before the smoke challenge. These four means show both general stimulation and a residual smoke deficit. They cannot establish repair after established COPD injury. [Primary experiment, Figure 5A](https://pmc.ncbi.nlm.nih.gov/articles/PMC4628339/) · [Digitized measurements](functional_context.csv)

A second airway study tested the active N-oxide metabolite at 2 nM, which its authors related to free therapeutic plasma concentrations, and observed partial protection of ciliary function with smoke extract. A four-week randomized crossover study in former smokers with COPD and chronic bronchitis found no improvement in scintigraphic mucus clearance at 30, 60 or 90 minutes among eight evaluable participants. Use measured mucus transport as the functional gate for future epithelial candidates, with matched smoke and air conditions, active exposure and cell survival. A faster cilium alone cannot establish easier breathing or better activity. [Active-metabolite study](https://pmc.ncbi.nlm.nih.gov/articles/PMC3448891/) · [Randomized mucus-clearance trial](https://pubmed.ncbi.nlm.nih.gov/30964381/)

## Reproduction

Four new fits use the ALZ Unified v17 formulation with the released ParticleGAN 0.16.2 wheel. Each variant uses seeds 22 and 251, 64 particles, 16 latent dimensions and 3,000 updates. The ALZ generator, critic and particle learning rates are 0.014, 0.021 and 0.0406. The primary uses transport ε = 0.35 and ρ = 6.0, and the challenger uses ε = 0.45 and ρ = 7.5. Both variants gave identical two-seed forecasts in this run. The receipts record development error at 300, 1,000 and 3,000 updates. [Formulation](../patient_outcomes/formulation.json) · [Training curves and weights](fits/) · [Forecast errors and all threshold counts](performance.csv)

Run these commands from the repository root in the project’s Python 3.11 environment. Source recovery uses RDKit 2025.9.6. Set PRISM_CACHE to a directory for the checksummed public Broad files. The replay recomputes all forecasts and scores from the archived weights. The figure or table source check verifies the original published asset.

```bash
python -m pip install -r research/participant_outcomes/requirements.txt rdkit==2025.9.6 openpyxl==3.1.5
python -B research/verify_formulation.py --check-pypi
mkdir -p "$PRISM_CACHE"
python -B research/assay_confirmation/recover.py "$PRISM_CACHE"
python -B research/assay_confirmation/evidence.py --check-sources
python -B research/replay_treatment.py
```
