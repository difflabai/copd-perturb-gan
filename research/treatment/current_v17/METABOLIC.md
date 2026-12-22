# Is there a diabetes drug worth studying for COPD?

[See our later direct comparison of two kinds of diabetes medicine](DIABETES_CHOICE.md)

**Yes, as a research question.** We’d check whether people who already need an SGLT drug, have smoking-related COPD and take **empagliflozin** have fewer treated flare-ups than people on a suitable alternative. We can’t tell whether it makes breathing easier, slows lung damage or helps people stay active. **No new treatment follows from these results.**

**What we found.** A serious report labeled COPD was less common on an SGLT drug in 10 of 12 initial trials and 16 of 24 informative follow-up trials. The new results alone could be chance. The first drug that stood out, **canagliflozin**, lost most of its apparent advantage. Empagliflozin, our actual model pick, had a similar direction both times. The evidence can’t distinguish it from other drugs in the group.

![Serious COPD reports in new trials. The odds ratios were 0.92 for canagliflozin, 0.72 for SGLT drugs together and 0.68 for empagliflozin. Every 95% interval includes equal odds.](../../../docs/metabolic.svg)

## Did the result repeat?

We counted people with at least one **serious adverse event** coded “Chronic obstructive pulmonary disease”. Most trials studied diabetes, heart or kidney problems. The code tells us neither who had COPD at entry nor whether these were treated flare-ups. The follow-up uses different trials from our first search. They can overlap with earlier publications.

| Comparison with placebo | First search | Separate follow-up | New odds ratio (95% interval) |
| --- | --- | --- | --- |
| Canagliflozin | 11/5,104 vs 27/5,100 | 16/3,814 vs 9/2,024 | 0.92 (0.38–2.36) |
| All SGLT drugs including both named drugs | 159/40,028 vs 212/39,983 | 70/20,473 vs 55/11,522 | 0.72 (0.49–1.05) |
| Empagliflozin | 41/11,397 vs 57/11,386 | 18/6,093 vs 14/3,184 | 0.68 (0.32–1.50) |

**Canagliflozin was ninth of nine** with either tissue input. The first two trials gave an odds ratio of 0.41 (0.18–0.85). After accounting for 45 drug and disease comparisons its adjusted P was 0.61. In [CANVAS](https://clinicaltrials.gov/study/NCT01032629?tab=results), the largest follow-up for this drug, **4.85 per 1,000 vs 4.86** had the report. The two doses each had seven people affected. [Both doses and their shared control](additional/dose.csv)

**The group is more interesting than the individual drug.** The first 12 trials gave 0.75 (0.60–0.92), adjusted P 0.059 across the nine class questions. Another 25 of 36 trials had usable counts. One had zero in both arms. The follow-up estimate stayed below one after removing any trial. The adjusted P was 0.17 for the class and 0.98 for canagliflozin, so neither passed our [two-question follow-up](additional/replication.csv). The secondary term naming an infective flare was rare, with 9 versus 12 people across 12 trials. Other [labels for flare-ups](additional/flared.csv) point both ways. We kept them separate.

## Could another explanation fit?

Across 37 trials, 229 of 60,501 on an SGLT drug and 267 of 51,505 on placebo had the code. Comparing **inside** trials gives an odds ratio of 0.74 (0.62–0.89), about **1.3 fewer reports per 1,000** over differing follow-up times. This is a description after seeing the first results. A [2024 review](https://pubmed.ncbi.nlm.nih.gov/38267688/) already reported a similar result. We checked how much the comparison adds.

* **Old trials carry most of the weight.** We isolated studies enrolling at most 400 people or first posting registry results after the review appeared online on 25 January 2024. Nine had counts, **10/6,407 vs 13/6,181**, odds ratio 0.70 (0.27–1.74). Only two first posted later. This is a timing and size check. We have no guarantee earlier research excluded every study. [First posting dates](additional/lung/dates.csv) · [Estimates](additional/lung/timing.csv)
* **Heart and lung symptoms can overlap.** In 11 trials listing heart failure, we saw about 2.1 fewer COPD reports per 1,000. In 26 without that condition listed it was 0.9 fewer, odds ratio 0.79 (0.62–1.01). We classified studies by registered conditions. People with heart failure can be in either set. In the studies with a COPD term, reports coded cardiac failure, pneumonia, any serious event and deaths also tended to be lower where available. A benefit specific to the lungs is uncertain. [All comparisons and denominators](additional/lung/context.csv)
* **One drug doesn’t explain it.** Dropping one drug at a time gave 0.64 to 0.77. Dropping both canagliflozin and the dual inhibitor sotagliflozin gave 0.80 (0.65–0.99). Removing all six reports marked as collected non-systematically removed precisely the canagliflozin studies. The result stayed below one. [Omissions](additional/lung/omit.csv)
* **Missing reports still matter.** Eleven additional studies covering 3,533 treated and 2,083 control participants lacked the exact term. As a stress test only, assume one unreported case in every treated group and none on placebo using the serious-event denominators. The new odds ratio rises from 0.72 to 0.84. With two each it becomes 0.97. If we put all unseen cases on treatment where they have the most effect, 20 could erase the direction in the follow-up. This assumes the same denominators and caps the hidden cases at each serious total. It says nothing about other missing trials. [Hypothetical cases](additional/lung/hypothetical.csv) · [Actual missing terms](additional/lung/missing.csv)

The absolute differences weight each trial by the product of its group sizes divided by their sum. These checks were exploratory. They are neither annual rates nor treatment effects in smokers. Trial-level denominators cannot adjust for time alive or time on drug.

## What about harm and availability?

In 20 of the 37 studies that also reported diabetic ketoacidosis, there were **90/51,424 vs 49/43,569** serious reports, odds ratio 1.61 (1.12–2.33). That is about 0.7 more per 1,000 over their follow-up. Three studies listing type 1 diabetes contributed no exact COPD term and are outside this calculation. These groups, the severity of events and the outcomes differ. We cannot subtract the counts to claim a net benefit. [Trial rows](additional/lung/series.csv)

[Empagliflozin tablets](https://www.dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=942a82a4-cbbd-4e44-9965-8d03f767912b) have existing uses in diabetes, heart failure and kidney disease. Ketoacidosis, dehydration and infections matter. [Canagliflozin](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=5f76e16f-0c24-454a-81af-4080b312c940) has additional warnings including amputation. The model concentration is an input, with no evidence here that human airway tissue reaches that level.

**The useful next comparison** would follow people with confirmed COPD who already have a reason to use one of the trial drugs. Record current versus former smoking, time since quitting, lung function, previous attacks, heart failure, inhalers and drug exposure at entry. Compare adjudicated treated flare-ups, breathlessness, activity, stopping treatment and harms over the same period. A [claims study](https://pubmed.ncbi.nlm.nih.gov/39928303/) compared alternatives in diabetes, but treatment choice can reflect prior health. A [31-person study](https://pubmed.ncbi.nlm.nih.gov/43051472/) saw better lung function after three months of empagliflozin without a comparison group. The [EMPA-REG subgroup](https://pubmed.ncbi.nlm.nih.gov/35314257/) studied heart and kidney outcomes in 707 people with COPD. None settles this question.

## Was our model missing data?

**Yes.** Matching whole-lung data left only one of the four relevant targets and 14 of 15 drugs tied. A probe can be listed on the instrument without a released measurement. We went back to the source files and switched to a separate set of airway samples with **all four targets**. We repeated 72 ParticleGAN fits across six smoking and sampling groups, including half-sized training sets. [Plan before counts](METABOLIC_AIRWAY.md) · [What was measured](metabolic/airway/coverage.csv)

DPP4 and SLC5A2 changed in a consistent direction across three studies, held-out predictions, both model seeds and smoking groups. GLP1R and SLC5A1 did not. ParticleGAN had smaller average target error than the training mean on **one of three** held-out studies. Five DPP-4 drugs tied for the first three places even with all four targets. That explains why we needed molecule-specific information. [Target checks](metabolic/airway/consistency.csv) · [Errors](metabolic/airway/errors.csv) · [Tied ranks](metabolic/airway/orders.csv)

## What did ParticleGAN add?

We ranked 15 drugs by how much their targets changed in tissue. Scores tied at the cutoff in all three diseases. For nine small molecules we could also ask Google’s [CellGemma](SECOND_GENE_PLAN.md) about the drug itself. We compared predicted gene changes with the changes we wanted to reverse. The main model used tissue profiles from [ParticleGAN 0.19.1](RELEASE.md), trained with the same two-group setup across the three projects. The comparison used the original measurements in the same calculation. Both read the first two positions in the model response. We kept both directions of change.

| First three of nine | First | Second | Third |
| --- | --- | --- | --- |
| ParticleGAN and CellGemma | Empagliflozin | Sotagliflozin | Linagliptin |
| Measured tissue and CellGemma | Sotagliflozin | Alogliptin | Linagliptin |

Across all 15 drugs one met our initial screening rule, three fell short and eleven had too little evidence. The model missed the one, canagliflozin. All three of its picks were unresolved. The [first choices](https://github.com/difflabai/copd-perturb-gan/blob/ac31cc7d8cfb1ed110125802ca02277f2d48fe74/research/treatment/current_v17/metabolic/orders.csv) and [additional choices](https://github.com/difflabai/copd-perturb-gan/blob/23bbaaf8c38eded5e0748179b71262dc1ad230ab/research/treatment/current_v17/additional/choices.csv) were public before we collected the corresponding counts for this analysis. We already knew study labels and some published results. Prior model training could include public reports.

We then asked which of two drugs to prefer in 13 randomized comparisons. On **serious reports coded COPD**, nine trials were informative. ParticleGAN picked the side with fewer reports in four, more in four and equal rates in one. The odds ratio for the preferred side was 1.06 (0.63–1.81), versus 1.11 (0.65–1.89) using measured tissue. The models agreed on 7 of 13 choices. **No clear win on any of the 13.** We kept ties and missing results in the budget and required at least two more clear wins than every other rule. No method qualified. [Choices](additional/choices_checked.csv) · [All 29 methods](additional/adjusted.csv) · [Drop a study or pair](additional/remove.csv)

## Where do the numbers come from?

We used the same 97 [randomized trial registrations](../trial_events/REPLAY.md) across the three diseases. Each project asked a different question. We started with 26 large placebo trials and followed up with 71 other trials, including trials with multiple doses and active comparisons. Two and three registrations respectively also appeared in earlier COPD work. We selected studies using the intervention names, group descriptions and event labels in 40,836 registry records. This is a selected sample. We cannot infer how often these diagnoses occur across all trials.

* **The event matters.** Count a person once per term, using that term’s denominator in each group. Only 50 of the 71 additional trials supplied complete counts for the exact term. A missing term is unknown. Two zeros tell us nothing about direction. Similar labels, doses sharing a control and different time windows cannot be added as independent results.
* **Compare inside each trial.** A result below one favors the drug for that coded report. The 95% intervals come from [exact conditional odds](metabolic_math.py) assuming a shared odds ratio. Trial sizes, treatment allocation, safety populations and follow-up differ. Comparing pooled percentages can give a different answer. The figures don’t establish what happened to people who stopped treatment.
* **Keep the two searches separate.** The [initial screen](METABOLIC_PLAN.md) required lower rates in two or more trials and an upper 95% limit below one. A pooled estimate at or above one fell short. An inconclusive lower estimate or no information stayed unresolved. We also required a result stable to study removal and correction for 45 drug questions. We checked nine class questions separately. Neither test family gave a priority. The [follow-up](ADDITIONAL_PLAN.md) adjusted for two planned lung questions and 46 exploratory questions separately. We also adjusted across the 87 model comparisons. None passed. All use Holm correction. Combined estimates are descriptive.
* **Keep chemical identity separate from access.** We used the same checked small-molecule parent at 1 µM in each prompt. We repeated 40 prompts in the first search and 24 in the second across four tissue inputs. The comparison can use molecules beyond a single country’s drug list. It cannot show the concentration reached in a person or establish that a product is on sale. Peptides stayed in the target analysis.

[First trial arms](metabolic/protocols.csv) · [First counts](metabolic/counts.csv) · [Initial decisions](metabolic/decisions.csv) · [Other trial arms](additional/protocols.csv) · [Other counts](additional/fractions.csv) · [All estimates](additional/associations.csv) · [One study left out](additional/omissions.csv) · [Serious events and deaths](additional/exposure.csv)

## Check the analysis

From this directory, use the [current environment](RELEASE.md). The saved predictions, inputs and aggregate tables support these checks without downloading the model or collecting new outcomes.

```sh
export PYTHONPATH=..:../trial_effects
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
python -B metabolic_panel.py --check
python -B metabolic_infer.py --check
python -B metabolic_rank.py --check
python -B metabolic_airway_fit.py --check
python -B metabolic_airway.py --check
python -B metabolic_events.py --check
python -B metabolic_eval.py --check
python -B additional_panel.py --check
python -B additional_infer.py --check
python -B additional_rank.py --check
python -B additional_events.py --check
python -B additional_eval.py --check
python -B additional_pairs.py --check
python -B additional_family.py --check
python -B air_dates.py --check
python -B -m unittest test_metabolic test_metabolic_eval test_additional test_air_reports test_air_dates
```

To repeat inference, pass the pinned local CellGemma snapshot as a positional argument and `--wheel "$W"` to both inference scripts. The [original](metabolic/predictions.json) and [follow-up](additional/predictions.json) receipts identify the environment. Supply the [airway training cache](AIRWAY.md) as `--folder "$TRAIN"` and the same wheel to `metabolic_airway_fit.py` to repeat the 72 fits.

To recheck the registry extraction, set `LABELS` to the [label archive](../trial_events/REPLAY.md) and `AD` to a separate cache. Use the exact archived versions. The commands below stop on changed data. Omit `--fetch` for a populated cache.

```sh
python -B metabolic_panel.py "$LABELS" --check
python -B additional_panel.py "$LABELS" --check
python -B metabolic_events.py "$AD/events" --fetch --check
python -B additional_events.py "$AD/followup" --fetch --check
python -B air_reports.py "$AD" --check
python -B air_dates.py "$AD/dates" --fetch --check
```
