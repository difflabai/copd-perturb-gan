# Can ParticleGAN recognize which way a drug changes COPD airways?

**Yes for two inhaler comparisons. We still can’t use this score to pick the next drug.** After we trained ParticleGAN on airway samples grouped by smoking history, it picked up a clearer response to budesonide than the average did. The average did a little better with fluticasone. Neither method found a clear shift on our new test with azithromycin.

**Could we tell who benefits from budesonide?** We found a change in airway samples. One gene took the drug from first to eighth when we left it out. Smoking history did not clearly separate the responses. [See the 36-person check](INHALER.md)

![Our model and the average both detect shifts toward the group without COPD on two earlier inhaler comparisons. Both intervals cross zero in the new azithromycin test.](../../../docs/airway-trials.svg)

Each dot compares the treatment group’s change from baseline with the control group’s change. A positive score means gene activity shifted toward the pattern in people without COPD who had also smoked. The size describes how closely the patterns line up, on a scale of −1 to +1. It does not measure how much a drug helped someone breathe. The studies used different tissue samples and treatments. **Don’t use this chart to rank the drugs.**

## What did the model add?

We gave ParticleGAN and both comparisons the same people and genes. “Average” uses the measured difference in each training fold. “Compressed” keeps the same eight numbers per person as the model and reconstructs the average without a generator.

| Treatment comparison | ParticleGAN | Average | Compressed | Model minus average, 95% interval |
| --- | ---: | ---: | ---: | ---: |
| [Azithromycin vs placebo](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE119314), sputum, 11 vs 13 | −0.052 | −0.069 | −0.073 | +0.017 (−0.004 to +0.027) |
| Same trial, blood, 11 vs 11 | +0.060 | +0.054 | +0.055 | +0.006 (−0.016 to +0.023) |
| [Budesonide added to formoterol](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE162120), airway brushes, 16 vs 20 | +0.388 | +0.326 | +0.345 | +0.062 (+0.036 to +0.074) |
| [Fluticasone vs placebo](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE36221), biopsies, 37 vs 16 | +0.291 | +0.311 | +0.321 | −0.020 (−0.055 to +0.021) |

The inhaler studies were known when we designed this test. In the 12-week budesonide comparison our gain over the **compressed** control was +0.043 (+0.024 to +0.052). With fluticasone at six months it was −0.030 (−0.051 to +0.001). Those intervals resample the same people for each method. They do not include the uncertainty of training on a new cohort. Earlier and later visits, drug combinations and treatment arms with overlapping controls are [reported separately](airway/treatment.csv.gz).

The [earlier basal-cell model](../tissue_check/README.md) scored −0.064 on budesonide. Our new airway model scored +0.388 on the same 861 genes. Several things changed together, including who provided the training samples, smoking history and how the model learned the two groups. To compare with the [whole-lung model](TREATED.md), we restricted both to the same 729 genes. The airway model scored +0.379 against +0.088. The six-group average using all participants reproduces the earlier +0.324. These different inputs matter even before training.

## What went wrong on the new test?

We [committed the decision rule](https://github.com/difflabai/copd-perturb-gan/commit/7411e1f2b436d79240a15428cc53b4e7b35642e8) and [froze all scores](https://github.com/difflabai/copd-perturb-gan/commit/ecf6871de1caa3ad75b18f5a72c9ecc12ece9284) before comparing them with this treatment response. We knew the published study. The test was new to our model.

* The [trial investigators](https://pmc.ncbi.nlm.nih.gov/articles/PMC6215914/) randomized 30 people with neutrophilic COPD to 12 weeks of oral azithromycin or placebo with background treatment. We could pair sputum before and after treatment for 24 people, and blood for 22. Nineteen provided both. We cannot separate the paired participants by smoking status. Each pair used the same chip.
* **Sputum was the deciding test.** Of 861 genes, 852 matched. The model’s projection was −0.223. Of 2,496,144 possible assignments with 11 taking the drug, 1,867,885 gave a projection at least that far from zero in either direction (p = 0.748). The alignment interval was −0.212 to +0.139. The two model runs scored −0.050 and −0.054. Training on former and current smokers separately gave −0.040 and −0.059. Omitting a person gave −0.115 to +0.013. Omitting a gene gave −0.059 to −0.039.
* Comparing within chips gave −0.151 (p = 0.280 across 36,000 assignments). Blood went from +0.060 to +0.008 after accounting for chip. When omitting the only person representing an arm on a chip, we leave out that chip too. A single-person arm contributes no variation to its within-chip bootstrap. These tests assume that treatment labels are exchangeable among complete pairs, which can differ from the original randomized sample.
* **Adding genes didn’t settle it.** With 16,144 shared genes the sputum score was +0.028 (−0.075 to +0.102). There were still only 24 paired results. Sputum contains a different mixture of cells from airway brushes. This comparison can’t separate a change in the cells present from a change inside a cell.

A poor match gives us no reason to dismiss the medicine. It tells us that our score didn’t generalize well enough to choose other drugs. The [decision](airway/decision.json) keeps direct measurements as the reference. The next useful evidence would be a second study of the same drugs, comparable airway cells and exposures, with cell counts, barrier function and mucus transport. Neither alignment nor cell growth demonstrates repair or a benefit in people.

## Can the model recognize COPD or predict decline?

[354 people](airway/people.csv) contributed baseline airway RNA in six groups across three studies. We kept current and former smokers separate. The groups differ in age, prior exposure and severity. Time since quitting was available only in the smaller former-smoker study. The [design](AIRWAY_PLAN.md) covers exclusions, folds and sources.

The numbers below give the chance of assigning the higher COPD score to a person with COPD than to a comparison participant. We average across 18 held-out folds or six groups with the entire study excluded. Folds overlap in training. They are not independent experiments.

| 861 genes | Training | Held out | Held out, half the training data | Different study |
| --- | ---: | ---: | ---: | ---: |
| ParticleGAN | 80.6% | 69.5% | 65.6% | 76.0% |
| Average | 90.3% | 72.1% | 62.6% | 76.2% |
| Compressed | 81.6% | 71.4% | 62.6% | 75.8% |

When trained on the other two studies, a one-standard-deviation higher COPD score was associated with **3.6 mL/year faster loss of FEV1** among the [49 people with COPD](../decline/README.md). The interval spanned 18.2 mL/year slower to 25.3 faster. Including all 134 with follow-up gave 7.1 faster (5.0 slower to 19.1 faster). We adjusted for baseline lung function, sex, smoking status, age, pack-years and, in the larger group, diagnosis. We imputed pack-years at the sample median for 3 and 8 people respectively. We cannot reliably predict loss from these scores.

[Held-out results](airway/fold_auc.csv) · [Different studies](airway/transfer_auc.csv) · [Decline](airway/decline.csv) · [All paired gains](airway/paired.csv.gz)

## Reproduce

Use [ParticleGAN 0.19.0](https://github.com/HyperGAN/ParticleGAN/releases/tag/v0.19.0) with the [mixed-label trainer](LABELS.md) and the [profile environment](CONTEXT.md). Every update includes both diagnoses. We train on the 256 most variable genes of 16,581 shared genes, estimate the eight coordinates and reconstruction on training participants only, then estimate the difference at 750, 1,500 and 3,000 steps. The final result averages both seeds and all three folds per group before normalizing. It gives the six groups equal weight. Each treatment score uses the genes available for that comparison. We resample people 5,000 times within the comparison groups for 95% intervals. We use [the prior sampling rules](TREATED_PLAN.md) for earlier studies.

From this directory, use the [smoking study inputs](../cessation/FOLLOWUP.md) and [earlier trial matrices](../tissue_check/REPLAY.md) under `DATA`, plus the [DISARM files and HGNC dictionary](../tissue_check/DISARM.md) under `DISARM`. Put the [trial matrix](https://ftp.ncbi.nlm.nih.gov/geo/series/GSE119nnn/GSE119314/matrix/GSE119314_series_matrix.txt.gz) and [probe mapping](https://ftp.ncbi.nlm.nih.gov/geo/platforms/GPL10nnn/GPL10558/annot/GPL10558.annot.gz) in `AZ`. Use a private folder outside Git for `TRAIN`. [Input hashes](airway/inputs.json) and [fit hashes](airway/models.json) are tracked. No individual changes or sample identifiers are stored here.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=""
python -B -m unittest test_airway
python -B airway_data.py "$DATA" "$TRAIN" --check
python -B airway_fit.py "$TRAIN" --check
python -B airway_fit.py "$TRAIN" --lock --check
python -B airway_direction.py "$TRAIN" --check
python -B airway_response.py "$DATA" "$AZ" "$DISARM" --check
python -B airway_chart.py --check
```
