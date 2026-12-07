# Does a baseline six-minute walk identify persistent walking limitation after rehabilitation?

Among 32 men with paired walking tests in a separate COPD rehabilitation trial, **all five who walked less than 350 m at baseline were still below 350 m at eight weeks**. All 27 who started at or above 350 m remained at or above it. The exact 95% intervals for later shortfall were 48–100% and 0–13%, respectively. Carrying baseline status forward classified all 32 observed outcomes correctly. An illustrative limit of 11 review places reached the same five people using ParticleGAN or the baseline distance. A lottery reached 1.7 on average. [Target groups](target_groups.csv) · [Training trial](https://doi.org/10.1371/journal.pone.0257595)

**Four of those five gained at least 30 m**, despite remaining below 350 m. Of the other 27, six gained less than 30 m. A repeat walk can separately document persistent limitation and a meaningful change in exercise capacity. The trial randomized 35 men to endurance training with or without extra inspiratory training. The workbook includes 16 completers per arm. Two participants withdrew with exacerbations and one for personal reasons. Their checkpoint and outcome pairs are unavailable. Among those assessed, 2/16 in the added-training arm and 3/16 in endurance training alone finished below 350 m. The study does not establish whether extra training benefits people selected by this threshold. [Walking gains](walking_gain.csv) · [Trial workbook](https://doi.org/10.1371/journal.pone.0257595.s003) · [Treatment and walking response](../inspiratory_training/README.md)

In the source trial of 51 participants receiving whole-body breathing exercise with or without additional active-cycle breathing, **47/51** started below 350 m and only 23/47 of them remained below at about 90 days. In the target trial just **5/32** started below the threshold. This change in case mix, the different programs and the small target group matter for transfer. Source smoking and cessation histories were unavailable, and the small all-male target cannot establish accuracy by smoking history or in women. [Source trial](https://doi.org/10.1371/journal.pone.0349597) · [Training counts](development.csv)

## How accurate were the frozen forecasts?

| Forecast | Risk with no early shortfall | Risk with early shortfall | Brier score | Expected documented shortfalls reached |
| --- | ---: | ---: | ---: | ---: |
| source prevalence | 45.1% | 45.1% | 0.2187 | 1.7 |
| carry forward | 0.0% | 100.0% | 0.0000 | 5.0 |
| source group rate | 10.0% | 49.0% | 0.0491 | 5.0 |
| ParticleGAN primary | 0.1% | 94.0% | 0.0006 | 5.0 |
| ParticleGAN challenger | 0.1% | 97.9% | 0.0001 | 5.0 |

Lower Brier scores indicate more accurate probabilities. We compared forecasts fitted in the source trial against individual outcomes in the separate target trial, pooling rehabilitation arms. The source prevalence also gives the uniform lottery when review places are limited. Missing-outcome bounds in the score table vary outcomes for everyone with a usable checkpoint. These bounds address missingness within the recorded cohort. The primary model failed the prespecified advancement rule. [Protocol](PROTOCOL.md) · [Frozen source forecasts](https://github.com/difflabai/copd-perturb-gan/blob/e252b5544653693df0d63b85d5963ba21d674782/research/replication_priorities/functional_checkpoint/forecasts.csv) · [Scores and missingness bounds](scores.csv) · [Review yields](review.csv)

## Reproduction

Use the shared treatment environment with pandas, SciPy and openpyxl installed. Run from the repository root. The first command downloads the original source file if the path is empty. The target command can also download the published workbook when run without `--source`. All input data files have fixed SHA-256 checks. [ParticleGAN environment](../risk_readout/README.md) · [ALZ formulation](../inputs/formulation.json)

```sh
root=research/replication_priorities
study="$root/functional_checkpoint"
python3 -B "$study/development.py" "/tmp/acbt-walking.xlsx"
for setting in primary challenger; do
  for seed in 22 251; do
    python3 -B "$root/participant_decisions/train_profiles.py" "$setting" "$seed" --data-dir "$study" --check-pypi || exit 1
  done
done
python3 -B "$study/forecast.py"
python3 -B "$study/target.py"
```
