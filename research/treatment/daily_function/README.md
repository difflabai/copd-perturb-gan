# Did people stay able to climb stairs?

**Stair climbing stood out, but we wouldn’t prioritize a statin for COPD on this evidence.** We followed 416 adults who reported emphysema or chronic bronchitis. At the first interview they all reported they could climb ten steps without difficulty. The [exam comparison](../survey_exams/README.md) found no clear lung function difference between these medicines.

| New difficulty by the third interview | Atorvastatin | Simvastatin |
| --- | ---: | ---: |
| People reporting trouble with stairs | 46 of 233 | 40 of 183 |
| Share after adjustment | 8.7% | 18.4% |

**Why the large difference after adjustment?** The survey weights alone gave a gap of −4.0 percentage points. Giving more weight to similar people widened it to −9.6 points (95% interval −15.6 to −3.6). Calendar year and medical history differed. Giving everyone equal starting weight and then balancing the groups yielded −8.1 points. Omitting any one starting year gave estimates from −11.7 to −7.8. No single person contributed more than 2.8% of either group’s adjusted weight.

**The result didn’t hold up across measures.** There was little difference in new trouble walking three blocks (−0.2 points, interval −8.2 to +7.8). For the same 340 people initially able to do both activities, the stair gap shrank to −4.3 points and the walking gap went the other way (+2.6). We couldn’t check the later years separately. Only 39 simvastatin users had follow-up in that period. After allowing for all 28 comparisons the stair result also fell short (adjusted p = 0.054).

Just 309 of 416 had a smoking response in the second interview, including 100 who said they smoked. The survey can’t distinguish all former smokers from people who never smoked. We need repeat measurements of breathing and walking in people with confirmed smoking-related COPD. Prescribing decisions, joint problems or heart disease could explain the pattern.

[See the results in a chart](https://difflabai.github.io/copd-perturb-gan/follow.html) · [All comparisons](results.csv) · [Checks on the same people](same_users.csv) · [Different ways to balance the groups](weighting.csv)

## What the numbers mean

We used 16 two-year groups from the US Medical Expenditure Panel Survey, starting in 2008–23. Each person counts once per comparison. The raw counts tell us how much information we have. We used survey weights and gave people with similar measured backgrounds more weight in the adjusted percentages. Unmeasured differences, who stayed on treatment and who remained in the survey could explain the results.

We could follow **1 of 28 pairs** in this project. The other survey covered the same pairs at one visit. The follow-up covers 2 medicines whose lab results are still incomplete. It adds a different observation without filling the missing lab readings. No finding here justifies starting, stopping or switching a medicine.

[Plan](PLAN.md) · [Inputs, methods and replay](REPLAY.md) · [Checks by subgroup](details.csv) · [Survey coverage](coverage.csv) · [Coverage for all model lists](picks.csv) · [All 68 planned comparisons](adjusted.csv)
