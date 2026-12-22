# Did more people improve without a pneumonia record?

**More people met both conditions in the main analysis. The size of the difference is uncertain.** We checked [our budesonide pick](COMPARATORS.md) over the same 24 weeks for both outcomes. If the reports used the same treatment groups, between **5.8 and 9.2 more people per 100** reported a meaningful improvement without a confirmed pneumonia record. The trial allowed the safety groups to differ. With no information about who changed groups, that range widens to **0.7 to 15.1**. Sampling uncertainty includes no difference.

**[We extended this check to one year](ETHOS_YEAR.md).** More people reported a benefit with budesonide at that visit. More also had pneumonia. The two outcomes remain unlinked.

**What would settle it?** The most useful missing data are a count by original treatment group of how many improved and also had pneumonia, including follow-up after stopping. No new RNA scores can tell us which people these were.

![In ETHOS, 5.8 to 9.2 more people per 100 improved without a pneumonia record if both analyses used the same groups. Allowing different groups widens the range to 0.7 to 15.1. Counting responses after people stopped treatment makes it −0.9 to 13.5.](../../../docs/inhaler-benefit.svg)

## What did we count?

[ETHOS](https://clinicaltrials.gov/study/NCT02465567?tab=results) included current and former smokers with at least ten pack-years, reduced lung function and recent attacks. We compared adding budesonide to glycopyrronium and formoterol in the triple inhaler labeled 320 with taking the same two other ingredients alone. We counted people with a four-point or larger improvement in the St George’s Respiratory Questionnaire, a measure of how breathing affects daily life.

| At 24 weeks | With budesonide | Two drugs alone |
|---|---:|---:|
| Started in the assigned group | 2,157 | 2,143 |
| [Documented improvement](https://www.accessdata.fda.gov/drugsatfda_docs/nda/2021/212122Orig1s000MultidisciplineR.pdf#page=67) | 1,068 of 2,119 | 893 of 2,096 |
| [Confirmed pneumonia during treatment](https://www.accessdata.fda.gov/drugsatfda_docs/nda/2021/212122Orig1s000MultidisciplineR.pdf#page=99) | 43 of 2,144 | 29 of 2,125 |
| Of those, serious pneumonia | 31 | 17 |

The counts come from different reports on the same trial. The questionnaire grouped people by the inhaler assigned. The [safety plan](https://cdn.clinicaltrials.gov/large-docs/67/NCT02465567/SAP_001.pdf#page=30) grouped them by the inhaler received most. Not everyone contributed to both reports. We divided by everyone who started in each assigned group and counted only documented responses. Missing a pneumonia record does not establish that a person avoided illness. A change of safety group here means a mismatch between assigned and recorded treatment. Its actual frequency is unknown.

## What the missing links can change

* If nobody changed group, at worst all 43 pneumonia cases in the triple group were among responders and none of the 29 in the other group were. That leaves 1,025 of 2,157 versus 893 of 2,143. Reversing the overlaps gives the other endpoint.
* **At least 26 safety records under a different inhaler** across the four groups would be needed to push the observed advantage below our [five per 100 benchmark](COMPARATORS.md). The earlier calculation allowed everyone randomized into the safety table and gave 25. The [updated calculation](ETHOS_YEAR.md) excludes those who never took a dose. Even assigning all 155 recorded cases to responders in the triple group leaves a small positive gap. In that extreme, 15 additional unrecorded pneumonia cases among the remaining responders, or 15 additional responses in the comparison group, would be enough to erase it. This does not imply that any such records exist.
* The [original rule](https://cdn.clinicaltrials.gov/large-docs/67/NCT02465567/SAP_001.pdf#page=58) counted people who stopped the drug early as nonresponders. Using the trial’s separate counts that allow responses after stopping gave 1,097 versus 956. The advantage could then disappear even with no extra records.
* Letting anyone outside the main questionnaire totals have improved gives **−1.5 to +16.8** per 100 under unrestricted reassignment. This check does not recover scores missing within those totals.

| Difference in documented improvements per 100 without the stated pneumonia record | Possible in this sample | Including sampling uncertainty¹ |
|---|---:|---:|
| Same groups assumed | +5.8 to +9.2 | +1.0 to +14.0 |
| Allow safety groups to differ | +0.7 to +15.1 | −4.2 to +19.8 |
| Also count responses after stopping | −0.9 to +13.5 | −5.8 to +18.3 |
| Only serious pneumonia, original response rule | +2.9 to +12.8 | −2.0 to +17.6 |
| Lower budesonide label (160) versus two drugs | −1.0 to +13.5 | −5.8 to +18.2 |
| Add glycopyrronium to budesonide and formoterol instead | −1.8 to +12.6 | −6.6 to +17.4 |

¹ The first row assumes no changes. The rest allow any. The last row answers a different treatment question. These ranges do not compare the two strengths directly. The thin lines in the chart are conservative 95% ranges under a binomial sampling model for the recorded outcome in each assigned group. They do not adjust for centers, multiple comparisons or our earlier selection of the drug. **None of the lower limits clears five.**

## Does the other trial confirm this?

[KRONOS](https://clinicaltrials.gov/study/NCT02497001?tab=results) did not require a recent attack. It reported 6.06 more responders per 100 with budesonide (nominal 95% interval 0.30 to 11.82). The planned testing sequence did not support a formal claim. [Table 95](https://www.accessdata.fda.gov/drugsatfda_docs/nda/2021/212122Orig1s000MultidisciplineR.pdf#page=376) gives 12 confirmed pneumonias among 639 versus 10 among 625.

**We couldn’t reconstruct the joint result.** [Table 67](https://www.accessdata.fda.gov/drugsatfda_docs/nda/2021/212122Orig1s000MultidisciplineR.pdf#page=336) shows 49.7% next to 639. No integer divided by 639 rounds to 49.7% at one decimal. A different denominator or an adjustment could explain it. We found 1,642 pairs of possible smaller or equal denominators and counts consistent with the rounded percentages and the 6.06 difference if all three numbers are simple proportions. Even the largest pair covers just 1,217 of the 1,264 shown. We cannot select one pair or assume the reported difference was unadjusted. The [rate-only sensitivity check](inhaler_benefit/replication.json) applies the rounded percentages to those displayed totals without claiming integer counts. It is not a replication. The [KRONOS plan](https://cdn.clinicaltrials.gov/large-docs/01/NCT02497001/SAP_000.pdf#page=29) also separates safety by treatment received.

## What else matters?

Over the longer [ETHOS trial](https://doi.org/10.1056/NEJMoa1916046), confirmed pneumonia during treatment affected 90 of 2,144 versus 48 of 2,125. [Registry safety reports](https://clinicaltrials.gov/study/NCT02465567?tab=results) counted 426 versus 433 people with serious events and 27 versus 47 deaths. A [later search for missing vital status](https://pmc.ncbi.nlm.nih.gov/articles/PMC7924571/) included 30 versus 56 deaths through the week 52 visit in the time-to-death analysis, including deaths off treatment. These populations and time windows differ. In the [24-week KRONOS study](https://clinicaltrials.gov/study/NCT02497001?tab=results) the safety records show 55 versus 68 people with serious events and 6 versus 3 deaths. These figures belong alongside the symptom comparison. The combined measure is too narrow to determine overall benefit or advise a treatment change.

## How to reproduce the limits

[Plan](INHALER_BENEFIT_PLAN.md) · [All groups](inhaler_benefit/records.csv) · [All estimates](inhaler_benefit/ranges.csv) · [Switch limits](inhaler_benefit/switches.csv) · [Feasible tables](inhaler_benefit/witnesses.csv) · [Sources](inhaler_benefit/sources.json)

For an assigned group with **d** more starters than safety records, bringing in **r** pneumonia cases from other safety groups requires at least **r + max(0, r − d)** mismatches. The first d records can occupy unfilled places. Each further case displaces a non-case. We construct a table that attains that minimum, capped by the available cases and places. The remaining arm sizes allow all cases in the opposing group to be nonresponders. Counting overlaps in the opposite direction gives the upper endpoint. Tests verify both endpoints independently using integer optimization. No synthetic patient results enter the trial counts.

For each possible count pair, four one-sided exact binomial limits at 98.75% cover both proportions simultaneously with at least 95% probability under the model. Subtracting endpoints at the extremes gives a conservative envelope. The uncertainty concerns the recorded outcome under this observation process. It cannot correct for unobserved events, nonadherence or different follow-up.

From the [project environment](README.md) in this folder run the following. The first command checks the archived transcription and earlier results. Add a directory before `--check` to verify both public registry files, both analysis plans and the review PDF against their recorded hashes. Counts in the PDF were checked visually. Source files stay outside Git.

```sh
python -B inhaler_benefit_inputs.py --check
python -B inhaler_benefit.py --check
python -B -m unittest test_inhaler_benefit
```
