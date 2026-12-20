# Did learning from the whole growth reading help?

**We’re still missing low airway growth.** We used the size of every change and kept a better starting rule when ParticleGAN offered a weaker one. The new list missed all 35 warnings in 20 checks. Cell images caught two.

![In 20 checks, the first ParticleGAN search caught 0 warnings, the full reading with retention 0, the best starting rule 0 and cell images 2.](../../../docs/controller-check.svg)

Keep measuring growth. A promising RNA response needs a direct check of cell number, mucus transport and barrier integrity in airway tissue from people with COPD at a credible exposure. A growth score alone cannot show that breathing improves.

## What changed?

We tried two changes to [the first search](WARNINGS.md). We taught it how far the reading fell instead of giving it only a warning label. We also let the best starting rule stay when none of the new proposals did better on the training data. Each change got its own check.

The 691 compounds came from 365 chemical families. We set aside whole families in four groups. Each rule chose five compounds per group. A warning meant a low reading in the lab. One of two donors had a four-day growth score below −1.96 at 5 µM. We used the lower of the two readings. Across the full set there were **35 warnings**. A random selection of 20 would average 1.0.

| How we chose | Found in 20 | Correct order | 95% interval |
|---|---:|---:|---:|
| Warning only, replace the starter | 0 | 42.2% | 34.1% to 51.4% |
| Warning only, keep a better starter | 1 | 41.7% | 33.0% to 51.4% |
| Full reading, replace the starter | 1 | 46.3% | 35.3% to 57.9% |
| **Full reading, keep a better starter** | 0 | 49.9% | 40.1% to 60.4% |
| Same rule, seed 22 | 0 | 49.9% | 39.3% to 61.3% |
| Same rule, seed 251 | 0 | 49.8% | 40.5% to 60.0% |
| Best starting rule | 0 | 47.3% | 37.1% to 58.9% |
| Average of the best 24 starters | 1 | 53.4% | 42.9% to 63.6% |
| Average of generated proposals | 1 | 52.9% | 42.6% to 63.1% |
| Small random changes | 0 | 48.5% | 37.9% to 60.2% |
| New random rules | 0 | 51.5% | 40.0% to 63.0% |
| Regression on full readings | 1 | 54.5% | 44.6% to 64.4% |
| Regression on warnings | 1 | 39.1% | 29.8% to 49.9% |
| Cell images | 2 | 54.0% | 42.5% to 65.1% |

Correct order means a drug with a warning ranked ahead of a drug without one. Chance is 50%. Ties get half credit. The 5,443 comparisons share compounds. We compared different families in the same held group, then resampled whole families 10,000 times, keeping predictions fixed. Giving each family equal weight gave 53.4% for the new search. Removing the largest family gave 50.0%. The image score measures how much the appearance of cells changed.

## Did either change help?

| Change | Extra warnings | Change in order, percentage points (95% interval) |
|---|---:|---:|
| Keep the starter, warning only | +1 | −0.5 (−8.1 to +7.5) |
| Keep the starter, full reading | -1 | +3.6 (−1.0 to +9.4) |
| Use the reading, replace the starter | +1 | +4.1 (−9.1 to +17.7) |
| Use the reading, keep the starter | -1 | +8.2 (−3.4 to +20.9) |
| Both changes together | 0 | +7.7 (−4.3 to +20.6) |
| New search vs. starting rule | 0 | +2.6 (−3.1 to +8.2) |
| New search vs. cell images | -2 | −4.1 (−15.8 to +7.6) |

Both changes together left 4 of the original 20 choices in place. The new ranking missed the minimum for this lab exercise. Neither change met our [rule for a convincing advantage](CONTROLLER_PLAN.md) over the other ways to choose. A fixed result on a small list can change even when the overall order barely moves.

| Training families used | Original order | New order | New rule, found in 20 | Training pairs before → after |
|---|---:|---:|---:|---:|
| 25.0% | 44.9% | 41.2% | 0 | 975 → 9,783 |
| 50.0% | 45.3% | 55.4% | 1 | 4,926 → 48,219 |
| 100.0% | 42.2% | 49.9% | 0 | 16,329 → 163,701 |

The pair counts are sums over the four training groups, with repeated use of training compounds. The number of independent observations did not grow.

## Does ParticleGAN produce useful alternatives?

We ran ParticleGAN 0.19.0 Unified v21 on the same [16 inputs](WARNING_PLAN.md), including measured RNA, images and the existing [CellGemma responses](CONTEXT.md). We started with 64 rules and used the best 24 as examples. Each seed generated 24 proposals after 1,200 updates. We gave random search and small random changes the same number of attempts. The combined rule averages the two selected sets of weights.

On full readings the 24 proposals made an average of 21.8 distinct five-drug lists. In 4 of eight fits a proposal beat the best starting rule in training, compared with 5 using the original warning. These are choices made on training data.

| Full readings | Training starter | Training proposal | Proposal on held drugs¹ | Hindsight ceiling¹ |
|---|---:|---:|---:|---:|
| ParticleGAN | 53.4% | 53.4% | 48.8% | 67.5% |
| Random search | 53.4% | 52.9% | 51.8% | 68.3% |
| Local search | 53.4% | 52.6% | 53.3% | 66.6% |

¹ The last two columns score the selected proposal and the best available proposal if we could see the answer in advance. They average the two seeds separately after weighting groups by their test pairs. We never used those hindsight results to pick drugs. The earlier table scores the combined rule. The training columns average eight fits equally and refer to continuous ordering. The test columns use the warning labels.

## Sanity check with a known answer

We made a score from its 16 inputs using alternating positive and negative weights. The generated rules got 83.3% of the artificial pairs right. The starting rule got 85.0%. The search kept its starting rule in 8 of eight fits. We therefore report both the proposals alone and the rule that can keep the starter.

| Artificial score | Correct order |
|---|---:|
| Starting rule | 85.0% |
| ParticleGAN 22 | 83.6% |
| ParticleGAN 251 | 81.0% |
| ParticleGAN | 83.3% |
| ParticleGAN with retention 22 | 85.0% |
| ParticleGAN with retention 251 | 85.0% |
| Regression | 98.9% |

This checks whether a simple signal can be recovered **after** features have been made. The test cannot say whether the measurements contain enough information about real growth or cell function. Regression has an advantage on a constructed linear score.

## Check the work

20 December 2026 · Retrospective. We knew the earlier screen. We froze [the rules](https://github.com/difflabai/copd-perturb-gan/blob/7943b962912872643b93fc5c8af4ee73447e2e21/research/treatment/current_v17/CONTROLLER_PLAN.md) and [the predictions](https://github.com/difflabai/copd-perturb-gan/tree/e92c66991195bcb5b93083cab569af896c632857/research/treatment/current_v17/controllers) before evaluating this comparison.

[Choices and observed warnings](controllers/results.csv.gz) · [Scores](controllers/summary.csv) · [Paired comparisons](controllers/paired.csv) · [All training runs](controllers/training.csv) · [Proposal checks](controllers/limits.csv) · [Artificial task](controllers/known.csv) · [Decision](controllers/decision.json)

Use the [warning study environment](WARNINGS.md) here. The first command reuses the archived proposals. Add `--refit` to train all 72 fits again, including the 24 from the original study.

```sh
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
python -B controller_fit.py --check
python -B controller_eval.py --check
python -B controller_chart.py --check
python -B -m unittest test_controller
```
