# Would a different blood study change the COPD results?

**Four COPD results depend on a higher blood estimate.** For amoxapine, imiquimod, risperidone and sitagliptin, the blood levels were too low to cover two readings. These four fell short in the original test. We can’t say how they would do at lower levels.

Fluorouracil depends on how much drug was free in blood. Pilocarpine depends on the study. The other eight medicines still had two readings in every group we checked. **No new medicine passed.** The [original count](../parent_levels/current.csv) describes one set of assumptions. A failed test at those levels does not rule out effects at other levels.

[Check a medicine](https://difflabai.github.io/copd-perturb-gan/#medicines) · [Study results](summary.csv) · [All blood measurements we checked](checked.csv) · [Where two readings become possible](coverage.csv) · [Reproduce](REPLAY.md)

## Why a different study matters

Sitagliptin needed a peak of at least 1 µM for a pair. The [healthy volunteer study](https://www.accessdata.fda.gov/drugsatfda_docs/label/2019/022044s046lbl.pdf#page=16) reported **0.95 µM in total**. Our estimate after protein binding was 0.589 µM. We had previously used 1.166 µM of free drug. The comparison at that level tells us little about the lower one.

We checked **47 group summaries** for the 14 medicines with the biggest source concerns. The same people may appear more than once.

| Two lab readings under the estimated peak | Medicines |
|---|---|
| No pair in the groups checked (4) | amoxapine, imiquimod, risperidone and sitagliptin |
| Depends on the study or protein binding (2) | fluorouracil and pilocarpine |
| A pair across all the groups checked (8) | acebutolol, acyclovir, aspirin, azacitidine, levetiracetam, lidocaine, pomalidomide and triamterene |

The [catalogue](../parent_levels/README.md) had eligible records for 137 of the 170 medicines we could originally assess. We read the sources where even the highest listed total was too low for two readings or where our lower free estimate was at least four times that total. A source can describe a different study, route or formulation. A discrepancy alone does not establish an error. We found no verified transcription error in the original decisions.

A separate [two-source comparison](../plasma_review/agreement.csv) covered 39 of the 170. Using the second estimate removed the pair for 6. These checks overlap.

## Would we still have two readings at a lower peak?

We kept the lab tests fixed. We lowered the estimated peak of unbound drug in blood for each medicine. These are hypothetical changes, not measurements or proposed doses.

| Blood estimate | Medicines with a pair | With at least two plates at each level |
|---|---:|---:|
| Earlier lower estimate | 170 | 123 |
| Half as high | 150 | 103 |
| One tenth as high | 97 | 69 |

The last column asks whether such a pair **exists**. The original rule picks the highest reading within the limit, then the highest at or below half that level. We checked every point where that choice could change, using the direct and ParticleGAN scores separately. Plates repeat the lab work. They do not add donors.

No lower pair cleared both checks. The gene change met our threshold twice for belinostat at some levels, with a growth warning. Acetaminophen and diazoxide lacked matching growth data where the gene change met the threshold. The individual samples retained only the belinostat warning.

## What would close the 359 gaps?

| Where to start | Medicines |
|---|---:|
| Just one level in the main gene data. Find a second measurement. | 144 |
| Two levels exist. We lack a positive lower estimate of free drug in blood. | 54 |
| The lowest pair is above the current lower estimate. Look for lower tests or verify the blood estimate. | 158 |
| Resolve the identity of the tested material first. | 3 |

Of those 158, only **16** would gain a pair by doubling the lower estimate. Only midostaurin and neratinib could appear to pass using any hypothetical peak, even one above the blood estimates. Neither held up in the individual samples.

For 34 of the 144 with one level, [individual samples](../individual_wells/README.md) supply a second level somewhere. Only 15 of those pairs fit the lower estimate. Across all 359 gaps, the samples let us check 31 pairs within that limit. All missed the gene target. These are alternative summaries of the original data.

[Which missing tests could change the answer?](../missing_levels/README.md) · [Where the models helped](../plate_order/README.md)
