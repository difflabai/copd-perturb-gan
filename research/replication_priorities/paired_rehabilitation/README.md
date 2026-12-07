# Did inspiratory training improve both walking and balance in the same people?

At eight weeks, **6/17** men assigned inspiratory muscle training plus endurance training and **0/18** assigned endurance training alone had documented improvements of at least 30 metres on the six-minute walk and at least 5 points on the Berg Balance Scale. The difference was +35.3 percentage points (95% CI +10.1 to +58.7). Walking alone improved by at least 30 m in 15 versus 10 participants. Of those walking responders, 9 and 10, respectively, fell short of the five-point balance gain. These are paired observations from one small Tunisian study. An independent pulmonary rehabilitation cohort estimated that a 5–7 point Berg gain is perceptible and exceeds measurement error. [Pilot trial](https://doi.org/10.1371/journal.pone.0257595) · [Original participant data](https://doi.org/10.1371/journal.pone.0257595.s003) · [Balance threshold study](https://journal.chestnet.org/article/S0012-3692%2815%2900099-9/abstract)

| Required alongside the 30 m walking gain | Added inspiratory training | Endurance alone | Documented difference in percentage points (95% CI) |
| --- | ---: | ---: | ---: |
| At least 5 Berg points | 6/17 | 0/18 | +35.3 (+10.1 to +58.7) |
| At least 7 Berg points | 2/17 | 0/18 | +11.8 (−7.8 to +34.3) |
| At least 19 points on self-rated balance confidence | 1/17 | 0/18 | +5.9 (−12.4 to +27.0) |

Sixteen in each arm provided follow-up records. One intervention and two comparison participants lack joint outcomes. Allowing every possible result for these three yields +24.2 to +41.2 points for the five-point balance threshold in this sample. One of the 16 intervention completers and three comparison completers started above 51 on the 56-point Berg scale, leaving insufficient room for a five-point gain. Two people withdrew after exacerbations and one for personal reasons. Most participants had GOLD stage 3 COPD. Individual smoking history and cessation were unavailable. The primary finding warrants replication in women and a broader COPD population, with baseline balance, exertional symptoms, falls and treatment burden recorded. [Outcome counts](endpoints.csv) · [Threshold and missing-outcome comparisons](differences.csv) · [Baseline ceiling counts](context.csv)

### What the balance gain can predict

A separate multicentre trial in 219 people with COPD and inspiratory weakness found a 0.3 m between-group difference in six-minute walking distance for added inspiratory training versus sham (95% CI −13 to +14 m), despite improvement in inspiratory strength. A different trial tested balance training added to pulmonary rehabilitation in adults at high fall risk. Among the 178 providing falls information, 41/91 in the added-training group and 33/87 controls fell at least once in follow-up. The fall incidence was 128 per 100 person-years in both groups. This gives a direct reason to retain actual falls as an endpoint when fall prevention is the treatment goal. [Multicentre inspiratory-training trial](https://doi.org/10.1136/thoraxjnl-2017-211417) · [Randomized fall-prevention trial](https://doi.org/10.1186/s12890-024-03215-2)

## Can the model forecast who will meet both goals?

We held out whole participants. Each forecast had only the treatment assignment and baseline inspiratory pressure below or at least 60 cm H₂O. One ParticleGAN learned the documented joint outcome directly. Another approach multiplied the two component forecasts, which assumes conditional independence. The baselines used Jeffreys-smoothed trial counts. Each half trained the forecast for the other half. Only the 32 people with baseline workbook records could enter that check. Brier scores below average individual squared probability error, with lower values indicating greater accuracy.

| Forecast | Tested in half 0 | Tested in half 1 | All held-out participants |
| --- | ---: | ---: | ---: |
| Training half, arm rate | 0.1341 | 0.1168 | 0.1265 |
| Training half, arm and baseline group | 0.1431 | 0.1373 | 0.1405 |
| Product of observed component rates | 0.1298 | 0.1266 | 0.1284 |
| ParticleGAN fit to joint response | 0.1247 | 0.3571 | 0.2264 |
| Product of ParticleGAN component forecasts | 0.2778 | 0.3571 | 0.3125 |

Neither ParticleGAN approach beat all three frequency baselines in both halves. These checks test prediction within one small trial. Matching an observed response probability does not identify who would benefit more from one treatment than the other. [Held-out probabilities](predictions.csv) · [Predicted and observed arm differences](accuracy.csv) · [Study protocol](https://github.com/difflabai/alz-perturb-gan/blob/03a7974c40edef92d3f7311b069afec845c42502/research/replication_priorities/paired_rehabilitation/PROTOCOL.md)

## Reproduction

The extractor checks the original workbook digest and the first component’s earlier whole-person split. The clinical denominator includes all randomized participants except for the explicitly labeled baseline subgroup. A known failure on either component rules out a joint response even when the other assessment is missing. Sample ranges address missing statuses, and the reported 95% intervals address sampling uncertainty in the difference in documented response. [Workbook extractor](cohort.py) · [Cross-tabulations](patterns.csv)

Run from the repository root in the pinned treatment environment with openpyxl. The first two commands check the study. Pass `--source PATH` to the extractor for an offline copy. The loop checks all three targets from training data with the same ALZ Unified v17 formulation and ParticleGAN 0.16.2. The first component reuses the identical fitted folds from the original single-outcome study. [Training environment](../risk_readout/README.md) · [ALZ formulation](../inputs/formulation.json)

```sh
root=research/replication_priorities
study="$root/paired_rehabilitation"
first="$root/inspiratory_training"
python3 -B "$study/cohort.py"
python3 -B "$study/evaluate.py" --first-study "$first"
for fold in 0 1; do
  for data in "$first/fold$fold" "$study/fold$fold/second" "$study/fold$fold/both"; do
    for seed in 22 251; do
      python3 -B "$root/participant_decisions/train_profiles.py" primary "$seed" --data-dir "$data" --check-pypi || exit 1
    done
  done
done
```
