# Does weak inspiratory pressure identify who gains walking distance from extra training?

In an eight-week Tunisian pilot, 15/17 men assigned to inspiratory muscle training plus endurance training and 10/18 assigned to endurance training alone had a documented improvement of at least 30 metres on the six-minute walk. The difference was +32.7 percentage points (95% CI +2.6 to +56.1). This small study primarily assessed balance. Its published comparison of mean walking-distance change was inconclusive. The individual records support testing walking response, but they provide insufficient evidence for allocating places by baseline inspiratory pressure. [Trial](https://doi.org/10.1371/journal.pone.0257595) · [Participant workbook](https://doi.org/10.1371/journal.pone.0257595.s003) · [Arm counts and intervals](outcomes.csv)

Both groups received treadmill training three times a week. The extra programme added two daily sets of 30 resisted breaths, increasing from 50% to 80% of baseline maximal inspiratory pressure. Of 35 randomized participants, the workbook includes 16 completers per arm. Two people withdrew with exacerbations and one for personal reasons. Counting only completers gives 15/16 versus 10/16. Assigning all possible walking outcomes to the three missing participants gives sample differences from +21.6 to +38.6 points. These are bounds for the observed sample. The missing baseline records limit subgroup analysis to completers. Most participants had GOLD stage 3 disease. Individual smoking exposure and cessation status were unavailable for subgroup analysis. [Training and participant flow](https://doi.org/10.1371/journal.pone.0257595) · [Workbook reconstruction](cohort.py)

Below 60 cm H₂O at baseline, 8/9 versus 5/7 completers improved by at least 30 m. At or above 60, 7/7 versus 5/9 improved. Mean distance increased by 42.3 versus 29.8 m across completers, while maximal inspiratory pressure rose by 22.9 versus 1.7 cm H₂O. An independent double-blind multicentre trial randomized 219 patients with inspiratory weakness to added training or sham during rehabilitation. The between-group difference in its primary walking-distance endpoint was 0.3 m (95% CI −13 to +14). Inspiratory strength and cycle endurance improved more with training. The larger trial limits confidence in a general walking benefit. Walking response, exertional symptoms and respiratory strength remain separate treatment outcomes. [Observed changes](secondary.csv) · [Charususin et al.](https://doi.org/10.1136/thoraxjnl-2017-211417)

## Would targeting the extra places improve outcomes?

We assumed capacity for half the eligible participants. A uniform lottery gives everyone the same chance. Each learned rule estimated the difference in response between the randomized arms within each baseline group using half the participants. We then applied it to the other half and reversed the roles. Gains below are percentage points of documented response relative to the lottery, with conditional 95% intervals. A tied model implements the lottery exactly. [Frozen protocol](PROTOCOL.md) · [Evaluation counts](cells.csv) · [Offer probabilities, policy values and Brier scores](policies.csv)

| Rule | Train on fold 0, test on fold 1 | Train on fold 1, test on fold 0 |
| --- | ---: | ---: |
| Prespecified clinical rule | −4.2 (−44.0 to +44.2) | −8.8 (−40.3 to +37.7) |
| Training-arm frequencies | +4.2 (−44.2 to +44.0) | +8.8 (−37.7 to +40.3) |
| Primary ParticleGAN, positive draws | 0.0 (lottery) | 0.0 (lottery) |
| Primary ParticleGAN, continuous score | +4.2 (−44.2 to +44.0) | +8.8 (−37.7 to +40.3) |
| Challenger, positive draws | 0.0 (lottery) | 0.0 (lottery) |
| Challenger, continuous score | +4.2 (−44.2 to +44.0) | +8.8 (−37.7 to +40.3) |

Group 0 is baseline inspiratory pressure of at least 60 cm H₂O and group 1 is below 60. The primary model tied the groups twice. Direct frequencies and both continuous model scores preferred group 0 in both directions. Their lower limits allow substantial harm from that allocation. No targeting rule met the requirement for positive lower limits in both directions. Each interval conditions on that fold’s trained rule and observed mix of patients. The two directions come from the same trial. A population-level treatment effect and a reliable way to choose individual recipients require different evidence.

## Reproduction

Run from the repository root with Python and openpyxl (tested with 3.1.5). The extractor verifies the published workbook’s SHA-256 digest. Use `--source PATH` for a downloaded copy. The results can be checked using the saved probabilities. To refit, use the pinned training dependencies. The trainer verifies the ALZ formulation digest and checks the installed ParticleGAN code against the latest PyPI wheel with `--check-pypi`. Both ALZ Unified v17 variants use 3,000 updates, seeds 22 and 251, and the same eightfold event enrichment followed by a correction to population odds. The development file for each fit contains only its training fold. [Training dependencies](../risk_readout/requirements.txt) · [ALZ formulation](../inputs/formulation.json)

```sh
root=research/replication_priorities
study="$root/inspiratory_training"
python3 -B "$study/cohort.py"
python3 -B "$study/evaluate.py"
for fold in 0 1; do
  for setting in primary challenger; do
    for seed in 22 251; do
      python3 -B "$root/participant_decisions/train_profiles.py" "$setting" "$seed" \
        --data-dir "$study/fold$fold" --check-pypi || exit 1
    done
  done
done
```
