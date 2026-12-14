# Smoke exposure and persistent COPD need different tests

**Stop using this basal-cell score alone to select drugs.** It separated severe COPD from healthy nonsmokers in [cultured basal cells](../current_v17/FULL_RNA.md). In six smoking-matched comparisons using bronchial or small airway brushings, it put the person with COPD higher only 27–43% of the time. The direct difference between the original groups did about as poorly. These findings challenge the **tissue reference** underlying our [drug screen](../mechanisms/PROTOCOL.md) even if a computer can predict drug RNA accurately.

![Smoke markers fell in seven or eight of eight people after quitting. The ParticleGAN score fell in five and ranked the person with COPD higher in fewer than half of smoking-matched comparisons.](airway.png)

## A practical intervention on the cause

For people still smoking, **helping them stop** directly reduces the injurious exposure. The [randomized Lung Health Study](https://pubmed.ncbi.nlm.nih.gov/7966841/) tested a structured cessation program in early obstruction. In a [separate analysis of smoking behavior](https://pubmed.ncbi.nlm.nih.gov/10673175/), annual loss of FEV1 after the first year averaged 31 mL in sustained quitters versus 62 mL in continuing smokers. Successful quitting was not randomly assigned. This does not imply repair of established emphysema or forecast what a particular person will regain.

* In a [trial in 504 people with mild to moderate COPD](https://pubmed.ncbi.nlm.nih.gov/20864613/), 12 weeks of varenicline increased confirmed continuous abstinence over weeks 9–52 to 18.6% versus 5.6% on placebo. Weeks 9–12 were primary. The study excluded known psychiatric disturbances. Nausea, unusual dreams and insomnia were among the common adverse events. This trial measured quitting. It cannot assign a lung function effect to varenicline.
* For a second approach, a [Polish trial in smokers](https://pubmed.ncbi.nlm.nih.gov/21991893/) reported 8.4% versus 2.4% sustained abstinence at a year with cytisine versus placebo. Gastrointestinal complaints were 5.7 percentage points more frequent. The [Australian comparison](https://pubmed.ncbi.nlm.nih.gov/34228066/) did not establish that a 25-day course of cytisine was within the prespecified margin of 12 weeks of varenicline. Neither trial was specific to COPD. We cannot compare percentages across populations as if these were one experiment.

These are existing clinical findings. Our analysis tests **which RNA measurements are useful controls**. For people already abstinent, a drug must address persistent impairment. For either group a change in a smoke marker cannot stand in for fewer major exacerbations, slower loss of lung function, easier breathing or sustained activity.

The [drug-specific follow-up](PATIENTS.md) links all seven two-concentration RNA hits to smoking-matched airway comparisons and subsequent lung-function loss in 49 people with COPD. No signal cleared the planned checks.

## One positive control and one failure

The [nasal study](https://pubmed.ncbi.nlm.nih.gov/31061400/) followed eight people through a quit attempt. The authors used biochemical measures of exposure and quality checks. We averaged each person's available post-cessation RNA values at 4–24 weeks and compared with their own baseline. We also checked a [separate bronchial series](https://pubmed.ncbi.nlm.nih.gov/17894889/) of 52 current and 31 former smokers, plus 21 never smokers.

| Predefined measure | Nasal score fell | Paired P | Current scored higher than former, 95% interval |
|---|---:|---:|---:|
| CYP1B1 | 8/8 | 0.008 | 84% (74–93) |
| Smoke marker panel | 7/8 | 0.016 | 89% (79–97) |
| Bronchial smoking difference from 85 people without COPD | 7/8 | 0.023 | 82% (71–91) |
| Separate ParticleGAN fits | 5/8 | 0.633 | 63% (50–75) |
| Direct basal difference | 5/8 | 0.523 | 63% (51–75) |

The five-gene smoke panel lost AHRR on the older bronchial array. In the nasal study only three people attended all visits and six reached the 24-week visit. RNA quality changed, the late average for ParticleGAN was more favorable and there was no control group of continuing smokers. Treat marker changes as exposure checks only. In the bronchial series median age was 46 for current and 59 for former smokers. Adjustment for age and cumulative smoking left the mean exposure directions intact. [Every visit and integrity check](visits.csv) · [Time since quitting](elapsed.csv) · [All smoking contrasts](contrasts.csv) · [Cohort summaries](cohorts.csv)

## Why an unexpected direction matters

For each comparison a high score was fixed to mean **more COPD-like**. We averaged the four separate ParticleGAN 0.18.0 fold directions trained with ALZ Unified v17. Each score used the available genes from the [899-gene landmark intersection](../mechanisms/direction.csv). A second calculation with the Mann–Whitney statistic reproduced all reported orderings. Intervals use 5,000 resamples of people within groups.

| Comparison | With / without COPD | Proportion ordered as expected | 95% interval |
|---|---:|---:|---:|
| Bronchial with follow-up, current | 16 / 43 | 27% | 13–42% |
| Bronchial with follow-up, former | 33 / 42 | 43% | 30–56% |
| Bronchial without follow-up, current | 14 / 26 | 43% | 26–61% |
| Bronchial without follow-up, former | 24 / 40 | 35% | 22–49% |
| Small airway, current | 22 / 72 | 42% | 28–57% |
| Small airway, former | 8 / 14 | 33% | 11–59% |

[Initial plan](PROTOCOL.md) · [Follow-up after the first two results](FOLLOWUP.md) · [All scores](confirmation.csv) · [Paired gains](paired_gain.csv) · [Decision](confirmation_rule.csv)

The first four comparisons use [one cohort](https://pubmed.ncbi.nlm.nih.gov/23471465/). No subject was in both follow-up subsets. The [current smokers with COPD](https://pmc.ncbi.nlm.nih.gov/articles/PMC3145669/) in the small airway study included 9 at GOLD I, 11 at II and 2 at III. Among the [former smokers](https://pubmed.ncbi.nlm.nih.gov/24298892/), median time since quitting was 8.5 years with COPD versus 15.5 without it. Adjusting additionally for that difference reversed the sign in those 22 people. These are small comparisons with different disease severity, sampling sites, cell mixtures and assay platforms. Rank normalization and a processing sensitivity check did not rescue the score. The opposite direction **also failed** the prespecified confirmation test. Do not invert the score and select the other end of the list.

A direct way to resolve this is to compare basal cells and whole brushings from the same smoking-matched donors. Require a functional measurement such as [transport in viable airway cells](../hdac6/functional/README.md) before treating a compound as promising. [Replay](REPLAY.md) · [Measurements by stratum](subsets.csv) · [Platform audit](arrays.csv)
