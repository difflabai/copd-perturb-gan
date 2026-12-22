# Did more people feel better without pneumonia?

**More people felt better. More also had pneumonia.** At one year, adding budesonide to two inhaled medicines meant about **8 extra people per 100** reported better breathing and daily life. About **2 extra people per 100** had confirmed pneumonia during treatment. We don’t know how many people experienced both. Subtracting two from eight would give a misleading answer.

**Why we flagged it.** Our [drug search](COMPARATORS.md) picked an established combination. Ranking by trial size picked it too. We flagged the pneumonia difference even though [fewer people left after adverse events](COMPLETION.md). This was a check in our project. The [original drug review](https://www.accessdata.fda.gov/drugsatfda_docs/nda/2021/212122Orig1s000MultidisciplineR.pdf#page=99) described pneumonia as a known risk with inhaled steroids. We have no evidence here of a new regulatory review.

![At one year, 44.2% with budesonide and 36.5% without reported better breathing and daily life. Confirmed pneumonia affected 4.2% versus 2.3%. Serious cases affected 3.0% versus 1.3%.](../../../docs/ethos-year.svg)

[ETHOS](https://doi.org/10.1056/NEJMoa1916046) enrolled current and former smokers with at least ten pack-years, moderate to very severe COPD and recent flare-ups. Both groups took glycopyrronium and formoterol. We compared adding budesonide in the higher-strength triple inhaler (320) with taking those two ingredients alone. This comparison cannot tell us who should take it or whether it repairs lung damage.

| What the trial measured | With budesonide | Two drugs alone | Our difference per 100 (95% interval) |
| --- | ---: | ---: | ---: |
| [Improved at week 52](https://des-pneumo.org/wp-content/uploads/2020/09/Rabe-ETHOS-nejmoa1916046_appendix.pdf#page=28) | 937 / 2,119 | 766 / 2,096 | +7.7 (+4.7 to +10.6) |
| [Confirmed pneumonia during treatment](https://des-pneumo.org/wp-content/uploads/2020/09/Rabe-ETHOS-nejmoa1916046_appendix.pdf#page=33) | 90 / 2,144 | 48 / 2,125 | +1.9 (+0.9 to +3.0) |
| Of those, serious pneumonia | 64 / 2,144 | 28 / 2,125 | +1.7 (+0.8 to +2.6) |

Improvement meant a drop of at least four points on the 100-point St George’s Respiratory Questionnaire. The [analysis plan](https://cdn.clinicaltrials.gov/large-docs/67/NCT02465567/SAP_001.pdf#page=58) counted anyone who stopped treatment early as a nonresponder. Week 52 was an additional outcome. The difference at [24 weeks](INHALER_BENEFIT.md) was similar, but we don’t know who improved at both visits. The [adjusted estimate](https://www.accessdata.fda.gov/drugsatfda_docs/nda/2021/212122Orig1s000MultidisciplineR.pdf#page=67) was 7.51 extra responders per 100 at week 52.

## Could more time on the inhaler explain the pneumonia gap?

**The difference was still there after accounting for time.** Participants in the triple group spent [7% more time on treatment](https://portal.dimdi.de/data/ctr/O-2715529-1-0-1B1C11-20210610122040.pdf#page=25) in total. The trial counted [93 versus 51 confirmed episodes](https://www.astrazenecaconnect.net/siteassets/norge/ta/resp/kols/ethos-rabe.pdf/#page=12), or **49.1 versus 28.8 per 1,000 person-years**. Some people had repeat episodes. The [time to first pneumonia](https://des-pneumo.org/wp-content/uploads/2020/09/Rabe-ETHOS-nejmoa1916046_appendix.pdf#page=32) also favored the two-drug group (hazard ratio for the triple group 1.78, 95% interval 1.26 to 2.53). Neither analysis follows everyone equally after stopping.

## The two counts that would settle the observed difference

For each group **as originally assigned**, how many of its week-52 responders also had a confirmed pneumonia record during treatment? One count among the **937** responders and another among the **766** would answer the question for the recorded outcomes. We need no names or individual records.

The questionnaire kept people in their assigned groups. The [safety report](https://cdn.clinicaltrials.gov/large-docs/67/NCT02465567/SAP_001.pdf#page=30) counted them under the inhaler they received most. We tested all possible overlaps consistent with the totals, including assignments that would be surprising in a blinded trial.

- If everyone in the safety report stayed in their assigned group, **3.5 to 9.9 more per 100** improved without a pneumonia record. Even here, sampling uncertainty includes no difference.
- To fall below our [five per 100 benchmark](COMPARATORS.md), as few as **59 of the 937** responders would need a pneumonia record if none of the 766 had one. That is possible even with unchanged groups.
- To erase the entire observed advantage under the same assumption would take **166 of the 937**. With just 90 confirmed cases in the triple safety group, at least **140 records across the four arms** would have to fall under a different inhaler. We don’t know how many did. Any overlap among the 766 raises the number needed.

These numbers describe possibilities. A missing record does not establish that someone avoided pneumonia. Benefit and harm can both matter to the same person. For a treatment decision, we would also want outcomes after stopping, severity, time on treatment and prior flare-ups.

<details>
<summary>Check the assumptions, alternative comparisons and calculation</summary>

We divided by all randomized to each inhaler. If the two overlap counts are x and y, the difference per 100 is `100 × ((937 − x) / 2157 − (766 − y) / 2143)`. If both groups kept the same members, putting all 90 cases among triple responders and none of the 48 among dual responders gives the lower end. Reversing the overlaps gives the upper end. The safety column totals stay fixed when we allow different groups.

| Extra documented responders per 100 without the specified record at one year | Range in this sample | With sampling uncertainty |
| --- | ---: | ---: |
| Same groups, confirmed pneumonia | +3.5 to +9.9 | −1.2 to +14.6 |
| Allow different groups, confirmed pneumonia | −6.6 to +22.1 | −11.2 to +26.5 |
| Allow different groups, serious confirmed pneumonia only | −1.4 to +16.9 | −6.1 to +21.4 |
| Lower strength (160) vs two drugs, allow different groups, confirmed pneumonia | −7.8 to +21.1 | −12.3 to +25.5 |

The wide ranges admit deliberately extreme allocations. They carry no probabilities. The lower strength is a separate comparison with the same two drugs. These ranges cannot establish that one strength is safer.

**Why 140?** At least 76 more cases (166 minus 90) would have to move into the original triple group. [Figure 1](https://www.astrazenecaconnect.net/siteassets/norge/ta/resp/kols/ethos-rabe.pdf/#page=5) shows that only 2,156 assigned to that inhaler received any treatment. With 2,144 already counted in that safety group, there is room for at most 12 extra people. At least 64 other records would have to move out. That makes 76 + 64. An independent [integer calculation](test_ethos_year.py) found a feasible table at this limit. It also verified both ends of every range, preserving all four safety group sizes and all response counts. It keeps the 8,509 participants in the main efficacy analysis within the 8,529 safety records and excludes people never treated.

This also refines one [24-week estimate](INHALER_BENEFIT.md). Allowing every randomized person to enter the safety report gave a minimum of 25 records to cross below five. Excluding people never treated raises it to **26**. The earlier endpoints stay the same.

**Avoiding double counts.** The two pneumonia windows include 43 and 48 people in the triple group, with one in both. The two-drug group includes 29 and 22, with three in both. We counted 90 and 48 distinct people respectively. The [timing table](ethos_year/timing.csv) includes both other groups. We kept [episodes and exposure](ethos_year/exposure.csv) separate.

The first table uses unadjusted Newcombe intervals for independent proportions. The last column above uses the [earlier conservative 95% binomial calculation](inhaler_benefit_math.py), taking the outer limits over the possible overlaps. Neither corrects for centers, repeat enrollments, selection of the drug or multiple outcomes. The [plan](ETHOS_YEAR_PLAN.md) was written after seeing the published totals. The exposure check was added afterward. This reanalysis uses no synthetic patients or new model predictions.

[Source files and hashes](ethos_year/sources.json) · [Rates](ethos_year/rates.csv) · [Full bounds](ethos_year/bounds.csv) · [Thresholds](ethos_year/thresholds.csv) · [Code](ethos_year.py)

Run from `research/treatment/current_v17` in the [project environment](RELEASE.md).

```sh
python -B ethos_year.py
python -B -m unittest test_ethos_year test_inhaler_benefit
```

For direct PDF checks, add `--pdf-dir FOLDER --synopsis FOLDER/synopsis.pdf` to the first command. Use the filenames and hashes in the source file and install Poppler’s `pdftotext`. Routine checks use the saved transcriptions offline.

</details>
