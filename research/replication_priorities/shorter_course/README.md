# What did shortening systemic steroids after a COPD exacerbation actually change?

In REDUCE, **56/156 participants on five days and 57/155 on fourteen days** of systemic steroid treatment had a documented re-exacerbation within 180 days. Participants were current or former smokers with at least 20 pack-years who presented to a Swiss emergency department for a COPD exacerbation, without an asthma history. Of 314 randomized participants, 289 were hospitalized. The trial’s time-to-event estimate was 37.2% versus 38.4% (short minus conventional difference −1.2 points, 95% CI −12.2 to +9.8). The hazard ratio was 0.95 (90% CI 0.70–1.29) in the intention-to-treat analysis. Both intention-to-treat and per-protocol results met the prespecified noninferiority criterion, which allowed 15 extra events per 100 at a reference risk of 50% (HR margin 1.515). [REDUCE randomized trial](https://jamanetwork.com/journals/jama/fullarticle/1688035)

Mean cumulative prednisone exposure was 379 versus 793 mg, a reduction of 414 mg (95% CI 307–521 mg). Nine versus 13 received open-label glucocorticoids during the index exacerbation and 12 versus 13 died during follow-up. The shorter regimen therefore demonstrated a reduction in exposure. Recorded infections and new or worsening hyperglycemia were similar. This trial compared two durations after a decision to use systemic steroids. [REDUCE, table 3](https://jamanetwork.com/journals/jama/fullarticle/1688035)

## How much extra risk is compatible with the counts?

The reduced-minus-continued difference was **−0.9 events per 100** (two-sided 95% interval −11.4 to +9.7). The one-sided 95% upper limit was **8.0 extra events per 100**. The count limit falls below ten additional documented exacerbations per 100. A five-per-100 tolerance remains unresolved. The tolerances are illustrative. These score intervals cover the documented binary outcome under binomial sampling and omit uncertainty due to incomplete observation. [Arm counts](target.csv) · [Newcombe intervals](effects.csv) · [Tolerance checks](tolerances.csv)

REDUCE’s flow diagram records nine versus six protocol withdrawals and one versus two further losses to follow-up in the short and conventional groups. A conservative sensitivity allows up to ten and eight additional events among these participants. Some could already have had a documented event. Four additional short-arm events with the conventional count fixed would put the crude one-sided upper limit above ten extra events per 100. The original analysis censored participants at last contact and remains the basis for the prespecified noninferiority result. [REDUCE flow and analysis](https://jamanetwork.com/journals/jama/fullarticle/1688035) · [Assumptions](followup.csv) · [Missing-event sensitivity](followup_sensitivity.csv)

## Could an earlier trial predict the reduced-course risk?

Sayiner and colleagues randomized 36 patients hospitalized with a severe COPD exacerbation to three or ten days of methylprednisolone. Among the 17 completers per arm, six after the shorter and five after the longer course had a new exacerbation within six months. The ten-day group improved more on some early physiological and dyspnea measures. One patient in each arm did not complete the study. The larger REDUCE trial used different durations and a different corticosteroid schedule. [Earlier trial](https://doi.org/10.1378/chest.119.3.726)

Each method received the earlier arm counts and the observed continued-course count in the target trial. The target reduced-course arm was excluded from fitting and calibration. All publications were already available and had been inspected. The numerical predictions were committed before scoring. The public ALZ Unified v17 settings were fitted separately per source arm with ParticleGAN 0.16.2, 3,000 updates and seeds 22 and 251. The training data contained only treatment assignment and documented events. [Analysis plan](https://github.com/difflabai/alz-perturb-gan/blob/8e66ccaaa62b1b9166abea84faf4ca018cc478df/research/replication_priorities/shorter_course/PROTOCOL.md) · [Earlier trial counts](development.csv) · [Frozen forecasts](https://github.com/difflabai/copd-perturb-gan/blob/aa45640e3a1615e2f513d902504d45358eccb544/research/replication_priorities/shorter_course/forecasts.csv)

| Forecast | Reduced-course risk | Error (percentage points) | Brier score |
| --- | ---: | ---: | ---: |
| No incremental effect | 36.9% | 0.96 | 0.2302 |
| Earlier odds ratio | 42.9% | 6.96 | 0.2350 |
| Half the earlier log odds ratio | 39.8% | 3.92 | 0.2316 |
| Earlier absolute difference | 42.4% | 6.52 | 0.2344 |
| ParticleGAN primary | 47.6% | 11.70 | 0.2438 |
| ParticleGAN challenger | 46.9% | 11.02 | 0.2423 |

The primary ParticleGAN forecast a 47.6% risk after five days, versus 35.9% observed. Using the continued arm without an incremental treatment difference gave 36.9%. In this setting, a model trained on 34 completers did not improve the duration decision. The randomized target trial supplies the applicable clinical evidence. [Target scores](scores.csv) · [Paired differences in Brier score](brier_contrasts.csv)

For the odds-based forecasts, we applied the source odds ratio (reduced versus continued) to the target continued-course risk. Count estimates used a Jeffreys half-event correction. Model forecasts used the mean of the two seeds’ continuous risks after correction for eightfold enrichment of source events. The Brier comparison intervals hold the forecasts and target comparator count fixed and vary the reduced-arm event probability over its exact binomial interval. Each disease contributes one independent target trial. The scoring and tolerance analyses assess trial-group averages. [Baseline and model formulas](forecast.py) · [Change in the observed risk difference across trials](transport.csv)

## Would adjusting for the published length of follow-up change the result?

Using REDUCE’s 38.4% Kaplan–Meier conventional-course estimate as the comparator, the primary ParticleGAN and challenger predicted 49.2% and 48.6% re-exacerbations with a shorter course. The trial reported 37.2%. The no-increment forecast missed by 1.2 points, consistent with the documented-count analysis. These comparisons use rounded published time-to-event estimates. [REDUCE primary analysis](https://jamanetwork.com/journals/jama/fullarticle/1688035)

This post hoc sensitivity uses the reported continued-arm probability directly and leaves the earlier-trial contrasts fixed. [Six forecast errors](alternative_scores.csv)

## Reproduction

Run from the repository root in the shared treatment environment with SciPy installed. The fit command checks the current published ParticleGAN wheel, its digest and the ALZ formulation. The remaining commands reproduce the held-out comparison, tolerance checks and follow-up sensitivity offline. [Training environment](../risk_readout/README.md) · [Shared formulation](../inputs/formulation.json)

```sh
root=research/replication_priorities
study="$root/shorter_course"
for setting in primary challenger; do
  for seed in 22 251; do
    python3 -B "$root/clinical_events/train_arms.py" enriched "$setting" "$seed" --data-dir "$study" --check-pypi || exit 1
  done
done
python3 -B "$study/forecast.py"
python3 -B "$study/score.py"
python3 -B "$study/followup.py"
python3 -B "$study/alternative.py"
```
