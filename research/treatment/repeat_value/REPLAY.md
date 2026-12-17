# Replaying the forecast after one observation

We recorded [the plan](https://github.com/difflabai/copd-perturb-gan/commit/aeb151fc24feefd837f27fe260dc7913524a2629), [forecasts and fitting records](https://github.com/difflabai/copd-perturb-gan/commit/11e559febbfe5b6e8a4fd8aef6b1f1a741aab3ce) and [the first comparison and follow-up plan](https://github.com/difflabai/copd-perturb-gan/commit/45016bc3b90ac60f4ffe1e22469857323c3d46eb) in separate commits. This is retrospective. The archive and earlier analyses were available. All fitted results are conditional on older disease directions and earlier out-of-fold features.

## Local replay

Use the [pinned environment](../repurpose/requirements.txt) and run from this directory. No network, raw archives or GPU are needed. The two optional training commands regenerate every proposal. The rest verify the frozen forecasts, paired comparisons, cost calculations and chart data.

```sh
set -e
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
unset MKL_CBWR
sha256sum -c --quiet SHA256SUMS
python -B learn.py 22
python -B learn.py 251
python -B forecast.py
python -B evaluate.py
python -B vary.py
python -B report.py
python -B -W ignore::DeprecationWarning -m unittest test_repeat
```

* [Roster](roster.py) combines the earlier [training drugs](../target_check/train.csv), [fixed predictors](../repurpose/rankings.csv), [wider training plates](../wider_plates/REPLAY.md) and [test plates](../equal_repeats/REPLAY.md). Each turn uses a single plate for a single medicine and level. It sees the direct gene score, its ParticleGAN counterpart and the direct score after removing the solvent background where measurable. Copy the direct reading in that slot with fewer than four solvent controls. No average of multiple test plates enters a forecast. The 12 earlier predictions and concentration fill the remaining slots. Original directions, donors, exposure estimates and growth labels remain unchanged.
* [Learning](learn.py) used 446 drugs from 429 chemical families across 2541 levels. Inside each medicine each level has equal weight. Each plate at that level has equal weight. First versus all other readings is equivalent to first versus every other plate with the variance across next plates added back to squared error. We did this in fitting the proposal search and reporting errors. The clamp on the proposal calibration applies to the slope. The intercept is free.
* [Forecasts](forecast.py) include 49 columns of rules and checks. The 12 earlier inputs include CellGemma features and measured and generated views of responses to drugs in other cells. The new training applies to the final combination. Classification flags, growth, IDs, plate counts, names, ranking positions and exposure estimates do not serve as learned features. [Fitted models](models.csv), [weight choices](chosen_22.csv), [second seed](chosen_251.csv), [log](search_22.json) and [second log](search_251.json) preserve the settings, rejected steps and any numerical fallback. The [release](https://pypi.org/project/particlegan/0.18.1/) uses the same [unified_v17 trainer](../repurpose/search.py) as our ALZ search.
* [Evaluation](evaluate.py) scores the locked forecasts. At 10 µM, 2318 observations gave 25580 ordered draws across **428 drugs in 353 families**. The negative control moved 2049 of these observations by cycling the first-reading inputs among drugs with the same concentration, plate count and position in the ordered list. The per-drug paired bootstrap samples families with replacement, keeping the whole family and dividing summed losses by resampled drug count. The error intervals do not account for common plate or project effects. The different-project comparison keeps only eligible draws. A project identifier need not mean a different lab. The analysis does not establish generalization to new donors, laboratories, cell types or times.
* [Alternative orders](vary.py) use the probability of outranking each possible first positive at the same concentration. For each other medicine this is the fraction of its plates that are positive and rank higher. Convolution of these Bernoulli probabilities gives the distribution of how many would be ahead. Sum the probability of being within budget times the chance of this first plate and the fraction of the remaining plates positive. The shared shuffle instead permutes plate IDs together, preserving ties in each drug’s experimental context. Zero lost in a replay is possible when there are no double positives at all. Kept percentages pool the **number** of double positives retained over all replays, divided by the total available. The second test is a different plate, with no claim of a new donor or a later date. Do not add the 5,000 counts as biological observations.
* [Fixed results](fixed.csv.gz) use one plate ordering per drug and level. For the blood comparison the highest repeated eligible concentration is selected regardless of outcome. The earlier test of **all** positive pairs in range includes other concentrations. This distinction matters if proteins bind the drug differently in blood and in lab medium, or an active product circulates in place of the parent drug. [Active forms](../active_forms/README.md) discusses the limitations of the original estimates.

## Learning curve

Mean squared error multiplied by 1,000 on the same held medicines at 10 µM. Fractions refer to the last stage only. Nested subsets use the predeclared hash and round the training family count upward.

| Training families | First reading and level | All inputs |
|---|---:|---:|
| 25% | 1.953 | 1.929 |
| 50% | 1.975 | 1.919 |
| 75% | 1.976 | 1.919 |
| 100% | 1.981 | 1.919 |

[All measurements and differences](metrics.csv) · [Source hashes](lock.json) · [Small exact tests](test_repeat.py)
