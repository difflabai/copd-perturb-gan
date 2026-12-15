# What did the missing data change for COPD?

The second reference let us compare **18 more medicines**. All 18 fell short. We also checked the two remaining drugs whose lab results could have met both requirements if the missing blood levels were high enough. Neither came close in the human studies we found.

## Could a missing blood level change the result?

Two medicines had some pair of lab readings that met both requirements. For each we checked how high free drug levels would have to be, then compared that with the available data in people.

| Medicine | Lowest peak that could work in the screen | Highest free peak compatible with the selected human estimates |
| --- | ---: | ---: |
| Midostaurin | 0.0412 µM | At most 0.0104 µM |
| Neratinib | 4 µM | At most 0.00137 µM |

For midostaurin we used two [oral exposure studies](https://www.ema.europa.eu/en/documents/product-information/rydapt-epar-product-information_en.pdf#page=21) and [protein binding above 99.8%](https://www.accessdata.fda.gov/drugsatfda_docs/label/2017/207997s000lbl.pdf#page=13). Its lower-level gene changes come from a different pair of readings than the earlier high-level growth warning. For neratinib we used [single and repeat measurements](https://www.accessdata.fda.gov/drugsatfda_docs/nda/2017/208051Orig1s000OtherR.pdf#page=77) and [binding above 99%](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=d1e41dcf-e82a-47c2-a0ad-6c6eef621834).

**Terbinafine** also had two qualifying gene readings but lacked growth data. Even the [oral steady-state estimate](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=2886b2ff-815f-4621-bc28-1fea082c1920) gives an upper limit below 0.043 µM, far short of the 10 µM needed here. Levels in the airways can differ from blood. These results do not tell us what happens in a person’s lungs.

## Where more data would help

In the [original search](../repurpose/PROTOCOL.md), **99 of 440 medicines** had two lab measurements within an estimated peak level of free drug in blood. We asked which missing number could change that decision. We replayed the original rule at every possible peak, without making up any measurements.

| What kept us from completing the original check? | Medicines |
| --- | ---: |
| All tested levels exceeded the original estimate | 164 |
| The only qualifying level missed the gene target | 36 |
| Missing peak and too few lab levels | 40 |
| No possible peak selects a pair meeting the gene target | 95 |
| Every pair meeting the gene target has a growth warning | 3 |
| A suitable peak could leave only growth data missing | 1 |
| A suitable peak could satisfy both checks | 2 |

Those last five rows divide the **141 missing blood estimates**. Only 2 could change the decision by supplying a peak alone. New cell measurements could change which pair the rule chooses for any medicine. A single in-range level that missed cannot be rescued by adding only a lower reading.

## What the second database adds

We matched [e-Drug3D](https://doi.org/10.5281/zenodo.17063565) using the full chemical identity. It supplied **34 missing estimates** of free blood levels. Of these, **18** allowed a two-level comparison. All 18 missed on gene activity. These are existing lab readings paired with another estimate. No new patients or lab observations were added.

We used the second database only when the first lacked a peak. Of 98 medicines with values from both sources, 14 differed by more than tenfold. The typical ratio of the larger estimate to the smaller was 1.939. Formulation, timing, rounding and patient groups can differ. Using the second estimate in place of an existing one would allow 2 additional comparisons that missed. We report those separately. A total blood level alone does not establish free drug exposure.

## Check our work

[Study plan](PROTOCOL.md) · [Decision for every medicine](audit.csv) · [Every possible peak interval](intervals.csv) · [Second reference](reference.csv) · [Human study records and sources](human.csv) · [Study calculations](studies.csv) · [Counts](summary.json)

The rule selects the highest measured level no higher than the peak, then the highest at most half that level. The interval file includes the left endpoint and excludes the right. A blank upper endpoint means no upper limit. Concentrations are in µM. Where binding is given as an inequality we use conservative bounds. Only the separate compiled reference takes its percentages at face value. An interval that includes both passing and failing possibilities stays unresolved.

Run `python3 -B audit.py --check`, `python3 -B studies.py --check` and `python3 -B test_coverage.py` here. These checks need only the standard library. To rebuild the secondary reference, download `e-Drug3D_2118.zip` and `e-Drug3D_2118_PK.csv` from the [pinned record](https://zenodo.org/records/17063565) and run `python reference.py DIRECTORY` with RDKit 2025.9.6. Both input hashes are checked.
