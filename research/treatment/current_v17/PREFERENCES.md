# Did a wider search find more ways to help people with COPD feel better?

**No. The search still picked one favorable drug in four.** It kept revefenacin. The four largest trials found two, tiotropium and formoterol. When we looked beyond the largest study, five inhaled drugs had encouraging results at least twice. The dose, visit or definition of improvement often changed.

## Which results repeated?

We extended the check to **64 trials**. Fourteen drugs had more than one study. These five met the original statistical test twice or more. Only three had two results above our size screen of four points on the breathing and daily life survey, or five extra people per 100 reaching a trial’s response threshold.

| Drug | Favorable / tested | Also large | Unresolved | Why we would check the details |
|---|---:|---:|---:|---|
| Glycopyrronium | 6/10 | 2 | 4 | The [26-week powder](https://clinicaltrials.gov/study/NCT01566604?tab=results) and [12-week lower dose](https://clinicaltrials.gov/study/NCT01715298?tab=results) used different schedules. |
| Aclidinium | 4/6 | 3 | 0 | [One trial](https://clinicaltrials.gov/study/NCT01437397?tab=results) cleared four points. [Another](https://clinicaltrials.gov/study/NCT01462942?tab=results) at the same nominal dose did not favor treatment. The other large results counted people who improved. |
| Revefenacin | 2/3 | 2 | 0 | One counted people and one used average scores. [Two trials](REVEFENACIN.md) also crossed our warning threshold for serious events. |
| Tiotropium | 6/9 | 1 | 3 | Only [one study](https://clinicaltrials.gov/study/NCT00525512?tab=results) reached four points. [Another](https://clinicaltrials.gov/study/NCT02006732?tab=results) recorded about four more people per 100 with serious events. |
| Formoterol | 2/4 | 1 | 1 | Average benefits of [4.7](https://clinicaltrials.gov/study/NCT02343458?tab=results) and [1.1](RANK_TRANSFER.md) points at the same dose tell different stories. |

The denominators include unresolved trials. More trials mean more chances. A mean difference of four and four points of improvement for an individual answer different questions. The warning counts below use only the largest eligible study. Some reports omit deaths or reasons for leaving.

**Next decision.** Match the same inhaler, dose, visit and background treatment for glycopyrronium. Count how many more people felt better and stayed on treatment. A further reason to study a different use would require an advantage over an available alternative with tolerable harms. These trials do not establish repair of smoking damage.

## Did ParticleGAN add anything?

**It explored more choices.** We asked ParticleGAN to mix the same 16 scores from drug targets and CellGemma. Each run produced 24 proposals. The [earlier settings](RANK_TRANSFER.md) gave one distinct shortlist per completed run at 1,200 updates. The wider search gave **20 and 21**. We used two runs of each configuration and let the training data choose a winner.

6 of 48 new proposals included two favorable results. Small random changes to the starting examples did this 10 times and random proposals did it 2 times. **We could only identify those particular lists by seeing the answers.** Neither run chose one. **One proposal out of 48** included two favorable results and no warning in the studies scored. Nearby variations on the original examples did that three times. The original Alzheimer’s settings produced the same four drugs across all 48 proposals, including two favorable ones. They still included tadalafil. Keeping the best training rule dropped tiotropium. That cost one result.

| How we chose 4 of 25 | Favorable | Unclear | With a warning |
|---|---:|---:|---:|
| Best starting rule | 1 | 1 | 1 |
| ParticleGAN with the option to keep that start | 1 | 1 | 1 |
| Best new proposal per run, combined | 1 | 1 | 1 |
| Average ranks across all proposals | 0 | 2 | 1 |
| Vote across all proposals | 1 | 2 | 1 |
| Average ranks across the best six per run | 2 | 1 | 1 |
| Average ranks across the 24 starting examples | 2 | 1 | 0 |
| Largest trials | 2 | 1 | 0 |

One vote per drug from its largest eligible trial. 3 drugs met our [statistical test](RANK_TRANSFER_EVIDENCE.md) and 14 were unresolved. Warnings can overlap favorable results. They flag an imbalance in reported harms or departures for us to check. A missing report cannot clear a drug. We designed the voting tests after seeing the first results. All these methods reuse the same studies.

The original training rule put **tiotropium fifth** and **formoterol last**. Giving more credit for larger differences moved tadalafil out and kept revefenacin. That happened before training. Removing generated tissue removed the one favorable pick in this version. Under the original rule removing it kept the same four.

[How to check our work](PREFERENCE_METHODS.md) · [Drug by drug](preferences/parents.csv) · [Every trial](rank_transfer/trials.csv) · [Individual rules](preferences/scores.csv) · [Votes and averages](preferences/group_scores.csv) · [Treatment report](../../../RESEARCH.md)
