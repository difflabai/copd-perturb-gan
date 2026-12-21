# Can we tell who benefits from budesonide?

**No. We could often recognize an airway change, but we couldn’t tell who got relief.** Smoking history did not clearly separate the changes. The first-place match to budesonide depended on one gene. We would keep the [trial results and pneumonia risk](COMPARATORS.md) in view and leave this score out of treatment decisions.

![Budesonide was first among nine drugs using all shared genes in COPD, eighth without VIM and ninth on a smaller panel. It came ninth in a separate study.](../../../docs/inhaler.svg)

Our [original ranking](COMPARATORS.md) asked which drugs to investigate for breathing and daily life. Here we compared every prediction with the same samples and asked **which of nine predicted changes in gene activity most resembled what happened when people received budesonide?** We knew the trial design, earlier results and actual drug. We saved [the plan](INHALER_PLAN.md) and [predictions](https://github.com/difflabai/copd-perturb-gan/commit/11b2d45cec70433350dbf1955784bab816ea2022) before making these comparisons.

## Why the first-place match fell apart

We used **ParticleGAN 0.19.0** to represent lung tissue and **Google CellGemma** to predict each drug’s effect. We compared these patterns with the difference between groups in an [inhaler trial](https://clinicaltrials.gov/study/NCT02833480). Both groups took formoterol. One also took budesonide for 12 weeks. The [airway samples](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE162120) came from 16 and 20 people with COPD before and after treatment.

* **Change the people.** Budesonide kept first place each time we left one person out. It was first in 88.5% of 5,000 resamples of people. On a scale from −1 to +1, the match was +0.072. Salmeterol came next at +0.056. The gap to the best rival ranged from −0.012 to +0.032 across the middle 95% of resamples.
* **Change the genes.** VIM supplied **58%** of the sum of the absolute contributions to that match. Removing VIM from every drug changed the match to −0.024 and the rank to eighth. No other single omission cost first place. VIM is absent from the smaller panel. Budesonide finished first on 192 and last on 305 of 2,000 random sets of 727 genes. These panels share genes. They give no extra patients.
* **Change the model.** With simple compression, budesonide went from second to eighth without VIM. With measured tissue it stayed fifth. VIM carried 64.5% and under 1% of the absolute contributions respectively. This dependence is a property of the comparison. It does not establish a role for VIM in how the drug works.
* **Change the study.** In a [placebo crossover](https://pubmed.ncbi.nlm.nih.gov/28116096/) in 11 healthy men, only six showed a change in the predicted direction on the large panel. The change at six hours after a single 1,600 µg dose is a different test from 12 weeks of treatment in people with COPD.

[Full ranking](inhaler/ranks.csv) · [Concentration](inhaler/robustness/concentration.csv) · [Contributions and ranks without each gene](inhaler/robustness/genes.csv.gz) · [Remove genes](inhaler/robustness/trim.csv) · [Random panels](inhaler/robustness/random.csv)

## Could a smoking history help?

We separately asked whether people given budesonide moved further toward the airway pattern in people who had smoked and had no COPD. We used [354 people in three earlier studies](AIRWAY.md) to learn that pattern. Within each smoking group we compared each treated person’s change with each control person’s change. **A 75% score means three in four pairs were in the expected order. It is not a percentage of people who improved.**

| Baseline smoking | Added budesonide | Formoterol alone | Pairs in the expected order | 95% interval |
|---|---:|---:|---:|---:|
| Current | 6 | 10 | 44 of 60 (73%) | 47–95% |
| Former | 10 | 10 | 76 of 100 (76%) | 52–96% |

The difference was **+2.7 percentage points** for former smokers, with an interval from **−31 to +37**. Leaving out a single person could reverse the sign. The average change also gave no clear difference (+0.63 in RNA score units, −0.85 to +2.11). The stable-label check kept 34 people. The result remained uncertain.

* Giving both smoking groups equal weight gave **74.7%** (57–90%) for ParticleGAN, **72.5%** for a plain average and **73.0%** for compression. The paired advantages were +2.2 points (−1.5 to +7.7) and +1.7 (−2.0 to +6.7). Matching model training to each person’s smoking group gave 74.5%.
* The **drug-specific** predictions from CellGemma gave 75% with ParticleGAN and 89% with measured tissue (difference −14 points, −32 to +2). A drug can rank highly against similar predictions yet separate people less well. We cannot pick the better model from this comparison.
* **Five people lacked a pair**, four of 20 with budesonide and one of 21 controls. Two of these four were former smokers at baseline and the missing control was a current smoker. Allowing either baseline status for the other two and putting all missing changes at opposite extremes gives 56.7–80.9%. These are [limits on the observed ordering](inhaler/bounds.csv), separate from sampling uncertainty. The file also shows all allocations ignoring baseline labels.

Smoking groups came from the study records. We measured airway RNA. We have no linked symptom or flare-up outcome for this comparison. A [separate analysis of three trials](https://pubmed.ncbi.nlm.nih.gov/29331313/) in 4,528 patients with past flare-ups connected smoking history and blood eosinophil counts with differences in the effect on flare-ups. That makes both useful comparisons for a future test. It cannot validate an individual prediction here.

[All model comparisons](inhaler/airway.csv) · [Differences](inhaler/differences.csv) · [Drug predictions](inhaler/drug_pairs.csv) · [Paired differences](inhaler/drug_differences.csv) · [Decisions](inhaler/decision.json)

## What if we give the model more choices?

After seeing the first nine ranks, we [specified the follow-up](INHALER_ROBUSTNESS.md). We combined two sets of prior predictions, checked exact agreement on the seven repeated drugs and tested all 29. We also asked whether we could recognize salmeterol when both arms took fluticasone in [GLUCOLD](https://pmc.ncbi.nlm.nih.gov/articles/PMC3888587/). The two visits reuse people.

| Drug we tried to recognize | First with 9,912 genes | Rank of actual drug out of 29 | Rank with 727 genes |
|---|---|---:|---:|
| Budesonide, COPD, 12 weeks | Theophylline | 2 | 28 |
| Budesonide, healthy, 6 hours | Tiotropium | 25 | 12 |
| Salmeterol, COPD, 6 months, 14 vs 37 | Glycopyrronium | 5 | 11 |
| Salmeterol, COPD, 30 months, 10 vs 17 | Icenticaftor | 15 | 22 |

The model **matched the wrong drug in all four comparisons**. These results give no reason to try those drugs. Budesonide came first in only 23% of the 29-drug resamples in COPD. Subtracting the average response across drugs brought it back to first on the large panel, but only 68.5% of resamples agreed. No model passed the [follow-up checks](inhaler/robustness/decision.json). [All ranks](inhaler/robustness/ranks.csv) · [Intervals](inhaler/robustness/summary.csv) · [Drug identities](inhaler/robustness/panel.csv)

## What would change the decision?

We need a separate trial with linked pretreatment measurements and patient outcomes. Hold the other inhaler ingredients fixed. Test whether a score made **before** treatment predicts a difference in daily activity, symptoms or flare-ups beyond smoking history, severity, prior attacks and blood eosinophils. Compare harms including pneumonia at the same exposure. Here we used changes **after** treatment. These data cannot show lung repair.

## Reproduce the comparisons

The 861-gene airway score uses six [smoking comparisons](AIRWAY_PLAN.md). The drug score uses the [two-position prediction](SECOND_GENE_PLAN.md) with blank subtraction at a 1 µM model input. We did not measure lung exposure. Of 10,403 candidate genes, 9,912 were shared with both studies and the airway model, including 727 of the 729 shared with the smaller airway score. [Symbols](inhaler/coverage.csv) · [Locked inputs](inhaler/lock.json)

The drug ranks use centered cosine similarity to the treated minus control change. We average the two smoking strata equally in DISARM. Each bootstrap draw resamples whole participants within arm and baseline smoking group, or paired changes in the crossover. We also report regression intervals with HC3 standard errors for the projected changes. The alternate count scale kept budesonide first of nine but reduced the fraction of first places to 72%. [The original plan](INHALER_PLAN.md) predates those results. We narrowed the missing-visit limits using the available baseline labels after seeing the initial estimates. Only the [follow-up plan](https://github.com/difflabai/copd-perturb-gan/commit/55027786ab0a296dd55a242bd24bfeb9b5d320db) governs the gene and 29-drug checks.

From this folder in the [project environment](README.md), use the saved responses without a GPU. The last two commands also need the [DISARM files](../tissue_check/DISARM.md) and [trial matrices](../tissue_check/REPLAY.md) in `DISARM` and `DATA`.

```sh
export PYTHONPATH=..:../trial_effects
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
python -B inhaler_profiles.py --check
python -B inhaler_analysis.py --check
python -B inhaler_robustness.py --check
python -B -m unittest test_inhaler
python -B inhaler_analysis.py "$DISARM" "$DATA" --check
python -B inhaler_robustness.py "$DISARM" "$DATA" --check
```
