# How many quercetin recipients could have had meaningful symptom relief?

A biomarker-focused COPD pilot randomized nine participants to oral quercetin (2,000 mg/day) and five to placebo for six months. Seven of nine quercetin and one of four assessed placebo participants had any reduction in COPD Assessment Test (CAT) scores. A two-point fall is a published estimate of meaningful improvement. The trial plots each person’s percent change. The eight integer items yield a total from 0 to 40. A 25% fall could be a single point from a baseline of 4 or five points from 20. [Primary trial](https://doi.org/10.1016/j.prenap.2025.100252) · [CAT scoring](https://doi.org/10.1183/09031936.00102509) · [Meaningful CAT change](https://pubmed.ncbi.nlm.nih.gov/24621681/)

For each plotted percentage we enumerated every pair of integer scores compatible with the figure, assuming a positive baseline and ordinary percent change. The supplemental vector plot supports 6–7 of 9 quercetin and 1 of 4 assessed placebo participants achieving at least a two-point fall at the specified ±1 percentage-point tolerance. One randomized placebo participant had no score, giving 1–2 of 5. The corresponding sample treatment difference is +26.7 to +57.8 percentage points. The 95% Newcombe interval envelope extends from −21.7 to +80.6. [Supplemental Figure 1A on page 7](https://ars.els-cdn.com/content/image/1-s2.0-S2950199725001120-mmc1.pdf#page=7)

The main figure places several bars close to percentages that could represent a single point. Its independently extracted values support 3–7 of 9 at the same tolerance, producing a full randomized sample difference from −6.7 to +57.8 points and a 95% envelope from −49.3 to +80.6. Widening the tolerance to ±2 permits 3–7 in the supplement and 2–7 in the main figure. The panels agree about the direction of every individual change. A difference as small as 1.6 percentage points between graphics matters for reconstructing integer scores. Each interval envelope takes the lowest and highest 95% Newcombe limits across feasible counts, including the missing placebo participant. The envelope retains sampling uncertainty and depends on the figure-reading assumptions. [Main Figure 3A](https://ars.els-cdn.com/content/image/1-s2.0-S2950199725001120-gr3_lrg.jpg) · [Extracted panel values](figure.csv) · [All thresholds and tolerances](treatment.json)

All four current smokers in the quercetin group improved to some degree. The paper gives a subgroup change of −6.25 ±3.775 without labeling the dispersion in that sentence. If those are the mean and sample standard deviation in CAT points, the main-panel range narrows to 4–7 at ±1. Smoking-specific treatment effects remain untested. The practical retest is a randomized symptom study reporting baseline and six-month CAT point scores, completion, smoking status and adverse events by arm. This pilot leaves clinical benefit and tolerability for routine use uncertain. [Clinical report](https://doi.org/10.1016/j.prenap.2025.100252)

## Can the model recover the number with both favorable outcomes?

In the chlorhexidine dataset, 44 randomized participants contributed documented four-point SGRQ and one-point BCSS responses at eight weeks. Independence gave lower log loss than either variant in both halves. The uniform count distribution gave the lowest absolute error in half 1.

We gave each method the two documented outcome totals and size of the reserved arm. Missing measurements count as no documented success. Individual linkage was withheld for prediction and restored for scoring. Each arm’s model used 4,096 two-outcome draws per seed from the frozen 3,000-update ParticleGAN 0.16.2 fits with the Alzheimer’s Unified v17 settings. Generated counts were scaled to the real training arm size before smoothing. Published drug outcomes above were analyzed separately from this within-trial forecast. [Decision rule](PROTOCOL.md) · [Reference formulation](../patient_outcomes/formulation.json)

| Method | Log loss, half 0 | Log loss, half 1 | Absolute error, half 0 (pp) | Absolute error, half 1 (pp) |
| --- | ---: | ---: | ---: | ---: |
| Primary | 1.102 | 1.161 | 6.45 | 5.01 |
| Challenger | 1.102 | 1.161 | 6.45 | 5.01 |
| Empirical | 1.013 | 1.195 | 6.09 | 5.31 |
| Independence | 0.684 | 0.887 | 4.08 | 3.78 |
| Uniform | 1.242 | 1.498 | 7.08 | 2.50 |

Both measures favor smaller values. The log score evaluates the probability assigned to the observed joint count. Absolute error measures the difference between the expected and actual proportion of participants with both outcomes. Scores give each arm equal weight. Neither variant consistently improved on all simple references in both halves. Use direct linked outcomes or show feasible bounds when making a decision from separate totals. [Arm-level predictions and observations](scores.csv) · [Decision](decision.json)

## Reproduce

Run from the repository root using the environment documented for the arm-specific study. Each forecast reconstructs the four outcome combinations from its eight saved weights. The clinical calculation uses the public data extracts in this directory. [Environment and weight provenance](../arm_specific_response/README.md)

```sh
python -B research/verify_formulation.py --check-pypi
python -B research/outcome_overlap/estimate.py margins 0
python -B research/outcome_overlap/estimate.py margins 1
python -B research/outcome_overlap/estimate.py forecast 0
python -B research/outcome_overlap/estimate.py forecast 1
python -B research/outcome_overlap/score.py
python -B research/outcome_overlap/treatment.py
```

To regenerate the figure readings, download the two linked publisher originals and run the command below. The script verifies both file hashes, reads page 7 with Poppler and measures the separate main-figure JPEG using Pillow. The primary table stores one observation per plotted person. Within arm and smoking group the rows are matched by rank and carry no patient identifiers.

```sh
python -B research/outcome_overlap/extract_figure.py mmc1.pdf gr3_lrg.jpg
```
