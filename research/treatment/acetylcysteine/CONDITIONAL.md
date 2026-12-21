# Could a better model forecast who has a treated flare-up?

**No model using treatment group alone could meet our goal on this test.** Even if we knew the answers, the largest possible reduction in error versus pooling the groups was **0.46%**. We wanted 5%. We found that limit after testing the models and kept the original target.

**We did fix a modeling problem.** When we told ParticleGAN who was assigned acetylcysteine or placebo and preserved each training group’s recorded fraction with an attack, error fell by **16.7%** versus our old model. The new forecast was just **0.09%** better than giving everyone in the same test group the same risk. Chance could explain that small difference.

![The model improved 0.09% over a pooled curve. Even using the answers to pick the best group estimates would give only 0.46% on this dataset. Our 5% threshold was impossible.](../../../docs/first-attack-limit.svg)

**Decision** · Stop tuning these two group curves as a route to finding who benefits. Seek linked baseline and recurrence records. A first treated attack and [subsequent attacks](TIMING.md) answer different questions.

## Why is there a limit?

We forecast whether a person would have a first moderate or severe COPD flare-up by day 365 and by day 700. The only information available to our model about a new person was their treatment group. We could give the acetylcysteine group one probability and the placebo group another. Two people on the same treatment in the same test group had to receive the same forecast.

For each treatment group, date and held group, we calculated the value that would give the least error **after seeing the answers**. For squared error that is the weighted fraction with an attack. We used the original weights for incomplete follow-up. Each selected probability increased or stayed unchanged from day 365 to 700.

| On this set of 924 people | Average error, lower is better |
| --- | ---: |
| Our original model | 0.248728 |
| Simple curve, both arms together | 0.207272 |
| New ParticleGAN model | 0.207076 |
| Best single curve in each test group, using the answers | 0.206999 |
| Best separate curves in each test group, using the answers | 0.206313 |
| Required to improve 5% on the pooled curve | 0.196908 |

The two limits fitted with the answers cannot be used for forecasting. Their difference includes noise in these particular test groups. **Only the test is bounded this way. The drug’s effect remains a separate question.** Risk factors such as previous attacks could separate people within a treatment arm. Better prediction of individual risk would still leave open whether treatment changes that risk.

For a check, let `m` be the weighted fraction with an event in a group. The weighted sum of squared errors at any probability `p` equals its value at `m` plus `sum(weights) × (p − m)²`. That last term cannot be negative. We checked this identity at both dates for 31 methods and two training sizes. An independent numerical minimization gave the same answer. None of the five required comparisons could reach 5%, even with half-size training. [Diagnostic plan](LIMIT_PLAN.md) · [Every limit](conditional/limits.csv) · [By day](conditional/limits_by_day.csv) · [By held group](conditional/limits_by_group.csv)

## What changed in the model?

We kept the same [published workbook](https://pmc-oa-opendata.s3.amazonaws.com/PMC11442465.1/41467_2024_51079_MOESM4_ESM.xlsx), three held groups, two training sizes, two seeds and 3,000 updates per fit. We trained 60 models using [ParticleGAN 0.19.1](https://pypi.org/project/particlegan/0.19.1/) and the [ALZ settings](../formulation.active.json). The original model tried to generate the treatment, time and event together. It estimated zero risk in every half-size fit at the last checkpoint.

Our new model gets the randomized treatment as an explicit label. It learns one time distribution for people with an event and another for those followed without a recorded event. We combine them in their **training** proportions. This preserves how often an event was recorded in training. It does not give the model the final fraction in the held group. A separate test still asked it to learn both time and event status.

| Approach at the final update | Half training | Full training |
| --- | ---: | ---: |
| Earlier joint generator | 0.300468 | 0.248728 |
| Estimate time and event given treatment, v21 | 0.209110 | 0.207673 |
| Preserve recorded fractions, v17 | 0.208554 | 0.207027 |
| **Preserve recorded fractions, v21, primary** | **0.208634** | **0.207076** |
| Same primary method, shuffled training labels | 0.208252 | 0.207341 |
| Resample observed times, same draw budget | 0.208749 | 0.207370 |
| Separate observed survival curves | 0.208722 | 0.207380 |
| Pool both treatment arms | 0.208330 | 0.207272 |

This is the censoring-weighted Brier error averaged across the two dates. Lower is better. With all training data, the primary model beat the shuffled version by a little. With half the data the shuffled comparison did better. The full model’s error was lower than separate curves at both dates. All five paired 95% intervals for its gain over the required controls included zero. Against pooling the interval was −0.001022 to +0.001428 error units. Against the old model the gain was 0.04165 (0.02989 to 0.05334). We used 5,000 paired resamples within test group and treatment, holding predictions fixed. These intervals omit variation from fitting a new model.

We also checked the simulation. Using every measured time at its assigned weight reproduced the observed training curve. The primary model had 1.61% of simulated times below zero before rounding and 1.26% beyond the last observed day for that arm. We set negative days to zero and kept the upper tail as planned. No generated sample adds a patient. [Predicted risks and days](conditional/predictions.csv) · [Both seeds](conditional/by_seed.csv) · [Training checks](conditional/diagnostics_summary.csv) · [All checkpoints and controls](conditional/brier.csv) · [Decision](conditional/evaluation.json)

## Could it recover the observed difference?

At day 700 the three held groups averaged **4.27 fewer people per 100 with a first treated attack** on acetylcysteine. The simple arm curves predicted 4.25 fewer and ParticleGAN predicted 4.89 fewer. The model got the direction right in all three groups. The simple curves did too, with lower average absolute error in that difference, 1.57 against 1.93 percentage points. At day 365 ParticleGAN’s gap error was lower, 4.87 against 6.88 points. These are unweighted averages over three test groups. The training groups overlap. [All contrasts](conditional/contrasts.csv) · [Errors by model](conditional/differences.csv)

The [trial](https://www.nature.com/articles/s41467-024-51079-1) randomized 968 people in China with mild to moderate COPD. We used the 464 on acetylcysteine and 460 on placebo in the attack analysis. Of 924, 524 were current smokers, 244 former and 156 never smokers. Only 137 reported COPD medication at baseline. The workbook lacks linked predictors for this forecast. The trial found no clear benefit on either primary outcome, all attacks or lung function. Hospital admissions were similar. [Review safety, follow-up and the evidence for studying repeat events](TIMING.md#is-it-worth-another-trial).

The useful comparison now would count repeat treated episodes over equal follow-up in people with previous attacks on maintenance inhalers. We would need linked baseline history, smoking and cessation, treatment adherence, withdrawals, deaths and harms. No change to medication follows from this work.

<details><summary>Verify the comparison or refit</summary>

[Plan](CONDITIONAL_PLAN.md) · [Predictions frozen before scoring](https://github.com/difflabai/copd-perturb-gan/commit/fa38fdd761bcfdb34cb270d061caf79ec8d6543c) · [Earlier analysis](README.md#what-did-the-model-add) · [Scoring code](accuracy.py). We knew the initial trial findings and the earlier errors. This comparison uses the same people. No new clinical validation occurred.

Use the [active environment](../requirements.txt) from this directory. The source workbook is cached in a private folder. The first three Python commands below verify the published forecasts and bounds. Only the final block requires retraining. No participant rows or generated time records are published.

```sh
export NAC="$(mktemp -d)" CUDA_VISIBLE_DEVICES=""
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
python -B conditional_eval.py --check
python -B conditional_limit.py --check
python -B -m unittest test_conditional test_conditional_limit

python -m pip download --no-deps --only-binary=:all: -d "$NAC" particlegan==0.19.1
wheel="$NAC/particlegan-0.19.1-py3-none-any.whl"
for fold in 0 1 2
do
  python -B conditional_fit.py "$wheel" "$NAC/rebuild" --fold "$fold" || exit 1
done
python -B conditional_fit.py "$wheel" "$NAC/rebuild" --check
```
</details>
