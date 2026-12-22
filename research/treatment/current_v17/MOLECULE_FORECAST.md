# Could the cell model predict how much relief an inhaler gave?

**It still missed much of the relief from glycopyrronium.** We asked ParticleGAN to use both the change in airflow and Google CellGemma’s prediction of how lung cells respond to each drug. A simple estimate from airflow alone came closer for eight of the 14 medicines.

[What changed when we used drug targets?](TARGET_FORECAST.md) We underestimated the change in breathing scores in both trials.

**Keep glycopyrronium in the comparison.** The [four trials we matched](MATCHED_EVIDENCE.md) tell us more than this model about whether people noticed a difference. They leave open how long the benefit lasts and whether this inhaler is better than tiotropium.

**We tried a different way of reading the model.** It looked better at first. With eight new runs it missed by 1.63 points on average. Airflow alone missed by 1.43. [See what happened when we gave every drug the same score](FORECAST_STABILITY.md)

## How much did we miss?

For [GLOW7](https://pmc.ncbi.nlm.nih.gov/articles/PMC4293291/), the model saw a 136 mL improvement in airflow at 26 weeks, calculated from the [registry averages](https://clinicaltrials.gov/study/NCT01566604?tab=results). It had no examples from the family that included glycopyrronium, tiotropium, aclidinium and revefenacin. We asked how far ahead of placebo people would score on average on a survey about breathing and daily life.

| Estimate for glycopyrronium | Points better |
|---|---:|
| ParticleGAN with measured tissue and CellGemma | 1.19 |
| ParticleGAN with generated tissue and CellGemma | 1.48 |
| A straight line using airflow alone | 3.25 |
| Reported trial difference | 4.92 |

An average score difference tells us little about how many individuals improved. The same trial also reported **about 13 more people in 100** reaching its threshold for improvement. [See the counts](same_question/response.csv)

## What did ParticleGAN add?

**Changing the tissue helped. Adding the drug score didn’t.** Across all 14 medicines the generated tissue reduced error about 11% compared with using measured tissue in the combined model. Removing the drug score entirely from ParticleGAN gave almost the same error as keeping it.

The combined model predicted the right direction in 29 of 40 comparisons. It missed **all six** where the survey favored the other group. A simple rule expecting every drug to help would have called 34 correctly. We would keep checking the actual survey and harms before choosing between inhalers.

[Results and replay](MOLECULE_FORECAST_METHODS.md) · [Every estimate](molecule_forecast/errors.csv) · [Original airflow comparison](LINKED.md) · [Six drugs without a score](molecule_forecast/unmatched.csv)
