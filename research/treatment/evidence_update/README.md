# Could azithromycin prevent more COPD flare-ups?

**About 11 fewer people per 100 had a treated flare-up** when azithromycin was added to usual care for one year in a selected high-risk group. Hearing changes, heart rhythm risks and antibiotic resistance limit who might benefit.

![In the MACRO trial 317 of 558 vs 380 of 559 had a treated flare-up. Serious adverse events affected 217 of 570 vs 217 of 572.](../../../docs/flare-ups.svg)

The trial did not establish fewer hospital admissions or recovery of damaged lungs. This is an existing restricted use. Our review found no new indication.

## What changed in one year?

The [MACRO trial](https://www.nejm.org/doi/full/10.1056/NEJMoa1104623) compared an antibiotic with placebo on top of usual care. The main outcome was time to a first COPD flare-up that required treatment. The median was **266 days on azithromycin and 174 days on placebo**. A person could have more than one flare-up.

* **People.** At least one treated flare-up affected 317/558 people on azithromycin and 380/559 on placebo. The unadjusted difference was 11.17 fewer people per 100 with a 95% interval of 5.49 to 16.75 fewer.
* **Episodes.** The two groups experienced 1.48 and 1.83 flare-ups per person-year. The difference of 0.35 episodes includes repeat events.
* **Hospital care.** The trial recorded 156 and 200 COPD admissions. The [time-to-event comparison](https://pmc.ncbi.nlm.nih.gov/articles/PMC3220999/#T2) gave a hazard ratio of 0.82 with an interval of 0.64 to 1.07. That interval includes no difference.

In a [second, smaller trial](https://pubmed.ncbi.nlm.nih.gov/24746000/), participants had needed treatment for at least three flare-ups in the preceding year. Repeat flare-ups fell, but diarrhea affected 9/47 people on azithromycin and 1/45 on placebo. The two trials used different schedules.

## Would the missing visits change the result?

The larger trial randomized 570 people to azithromycin and 572 to placebo. Twelve and thirteen people respectively had no follow-up for the flare-up comparison.

Assign a flare-up to every missing person on azithromycin and none on placebo. The advantage still comes to **8.71 fewer people per 100**. Reverse those assignments and the difference is 13.09 fewer. This [sensitivity check](https://github.com/difflabai/alz-perturb-gan/blob/4c6c5d73841fa60042008abd2c7ca0ca95435f61/research/treatment/available_medicines/tables/missing.csv) holds all observed outcomes fixed. It cannot determine what happened after the last visit or beyond one year.

## What does the overall safety count miss?

At least one serious adverse event affected 217 people in each group. Similar totals can hide important differences in which harms people experienced. The trial excluded people with hearing impairment, a high resting heart rate or apparent risk of an abnormal heart rhythm. Hearing decline was more frequent on azithromycin. [Safety findings and the drug label](https://github.com/difflabai/alz-perturb-gan/blob/main/research/treatment/available_medicines/COPD.md).

Among newly colonized people who had bacteria tested, [the registry](https://clinicaltrials.gov/study/NCT00325897?tab=results) reports macrolide resistance in 38/47 vs 44/108. Treatment could change who entered that subgroup. These results cannot tell us how many extra people developed resistant infections across the whole trial.

## What should we compare next?

For people still having frequent flare-ups despite optimized care, the question is whether a treatment reduces admissions with harms they can tolerate. The [RELIANCE study](https://clinicaltrials.gov/study/NCT04069312) compared azithromycin with roflumilast. Its main outcome combines hospitalization for any reason with death. Those outcomes and treatment discontinuations deserve separate scrutiny. [NICE guidance for selected patients](https://www.nice.org.uk/guidance/ng115/chapter/Recommendations).

This analysis uses trial counts. We ran the new [JEPA and ParticleGAN benchmark](https://github.com/difflabai/alz-perturb-gan/blob/main/research/treatment/seaad_jepa/BENCHMARK.md) in Alzheimer’s brain data only. It provided no lung treatment predictions.

## Check the evidence

The [two rows behind this chart](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/evidence_update/events.csv) come from the [trial report](https://github.com/difflabai/alz-perturb-gan/blob/4c6c5d73841fa60042008abd2c7ca0ca95435f61/research/treatment/available_medicines/tables/supplement.csv) and [registry extraction](https://github.com/difflabai/alz-perturb-gan/blob/4c6c5d73841fa60042008abd2c7ca0ca95435f61/research/treatment/available_medicines/tables/records.csv). The [calculation](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/evidence_update/chart.py) subtracts placebo risk from treatment risk and checks unadjusted 95% Newcombe intervals. It uses the participants with data for each outcome.

[Full COPD review](https://github.com/difflabai/alz-perturb-gan/blob/main/research/treatment/available_medicines/COPD.md) · [Losartan and other leads](https://github.com/difflabai/alz-perturb-gan/blob/main/research/treatment/available_medicines/extension/FLARES.md) · [Medication prices and availability](https://github.com/difflabai/alz-perturb-gan/blob/main/research/treatment/available_medicines/ACCESS.md) · [Three-disease research summary](https://github.com/difflabai/alz-perturb-gan/blob/main/research/treatment/seaad_jepa/HANDOFF.md)
