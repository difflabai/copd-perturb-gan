# Could a blood pressure drug prevent COPD hospital stays?

**We still can’t tell.** ParticleGAN and Google’s CellGemma picked **lisinopril** over **losartan**. We recovered 192 more people with follow-up by comparing users who took the same other blood pressure medicines. Even with 643 people, too few had a lung-related hospital stay to draw a conclusion.

**We’d still investigate losartan for serious attacks.** The model gives us no reason to switch that priority or to change treatment. Neither drug has shown here that it repairs smoking damage.

![One hospital comparison and four breathing test comparisons were usable after matching other medicines. None supported a choice.](../../../docs/blood-pressure.svg)

## What changed when we included combination pills?

We looked at 15 pairs of six blood pressure medicines. We first excluded people who also took another drug in the classes we were comparing. This left no usable hospital comparisons. We tried again, keeping comparable groups on the same other listed medicines. Some people took two ingredients in one pill.

| What we could measure | Original pairs | After matching | Supported a choice |
|---|---:|---:|---:|
| Lung-related hospital stay the next year | 0 | 1 | 0 |
| Airflow at a single visit | 1 | 4 | 0 |

Each row starts with 15 comparisons. The two surveys used different people and asked different questions. The pairs overlap. [Every comparison](blood_pressure/background_comparison.csv)

**The hospital comparison we recovered was amlodipine versus hydrochlorothiazide.** We counted 14 of 258 versus 10 of 230. After adjustment, the difference was 0.8 more hospital patients per 100 on amlodipine. The 95% interval ran from 3.6 fewer to 5.2 more. In a [separate trial](https://clinicaltrials.gov/study/NCT00170950?tab=results), both groups also took benazepril. The trial recorded serious COPD events in 42 of 5,740 versus 49 of 5,757. The difference pointed the other way and was also uncertain. The two counts measure different things.

## Did the lisinopril pick hold up?

**The model kept picking it. The human comparisons left the question open.** We tried three input levels, each with and without the drug name. All six choices favored lisinopril with generated lung tissue. At the main setting the measured lung data picked losartan. A rule that simply picked the drug with more survey users chose lisinopril too.

We found one interesting result in everyday activity. We checked new difficulty climbing ten steps in people who could manage them at first.

| Lisinopril vs losartan | New difficulty on lisinopril | On losartan | Adjusted difference per 100, 95% interval |
|---|---:|---:|---:|
| Original comparison | 35 / 186 | 14 / 67 | 12.4 fewer (3.7 to 21.1 fewer) |
| Matched other medicines | 47 / 232 | 20 / 104 | 4.8 fewer (12.8 fewer to 3.1 more) |
| [Earlier, wider comparison](../follow_up_groups/checks.csv) | 59 / 265 | 27 / 104 | 6.7 fewer (15.6 fewer to 2.1 more) |

These groups share participants. The raw difference in the first row was just **2.1 fewer per 100**. Adjustment made a few responses count heavily. None of the findings held up after allowing for the number of extra questions we asked. Reported trouble climbing stairs can have many causes.

**Other checks were mixed.** Counting urgent visits as well as hospital stays gave 2.1 fewer per 100 on lisinopril after matching (95% interval from 7.9 fewer to 3.6 more). For a hospital stay for any reason, the estimate went the other way, 4.0 more per 100 (3.3 fewer to 11.4 more).

## What is worth following up?

In [two COPD trials](../trial_events/README.md), fewer people on losartan than placebo had a serious flare-up recorded. Low blood pressure limited dose increases, and [LEEP](https://pubmed.ncbi.nlm.nih.gov/35649189/) found no slowing of emphysema. A [Taiwanese study](https://pubmed.ncbi.nlm.nih.gov/29563786/) associated the drug class that includes losartan with fewer severe attacks than the class that includes lisinopril. Differences between patients could explain it. That comparison cannot decide between the two individual medicines.

We would look for independently verified hospital admissions for COPD attacks in current or former smokers who also need blood pressure treatment. Track symptoms, exercise tolerance, blood pressure and treatment stops in the same people. The surveys cannot show whether a drug prevented an attack or whether people took it as directed.

[How the model chose](BLOOD_PRESSURE_METHODS.md) · [Original question](BLOOD_PRESSURE_PLAN.md) · [Which hospital records counted](../follow_up_groups/REPLAY.md) · [Strongest existing inhaler evidence we recovered](MATCHED_EVIDENCE.md)
