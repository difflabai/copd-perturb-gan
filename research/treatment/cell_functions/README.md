# Did the new growth tests change which lung drugs to check?

**The original experiment gave us growth readings for 22 more medicines.** Bortezomib and doxorubicin each showed reduced cell growth at two neighboring levels within our earlier blood estimates. Both had already fallen short. This test can’t show whether breathing improves.

![37 samples found by ID in the smaller archive and 22 more in the original data. Of 59 medicines, 18 raised a growth warning and 9 were unclear.](../../../docs/growth-records.svg)

[Look up the recovered medicines](https://difflabai.github.io/copd-perturb-gan/#rawextra) · [Growth warnings](https://difflabai.github.io/copd-perturb-gan/#rawflag) · [All measurements](series.csv.gz) · [Reproduce the check](REPLAY.md)

## What changed?

The [original experiment](https://pubchem.ncbi.nlm.nih.gov/bioassay/651696) recorded 461 samples. Only 272 were represented in the [smaller archive](https://www.ebi.ac.uk/chembl/explore/assay/CHEMBL2114777). We matched the exact chemical structures and read every original series. **22 of our 59 medicines were missing by sample ID.** Of those, 14 gave enough information to compare and 9 raised a warning.

Every submitted label said “inactive”. The underlying readings told us more. Each growth warning here means that human mesenchymal cells produced less than 80% of the solvent control signal at **two consecutive concentrations**. The test measured cell energy after 48 hours. It can flag slower growth, fewer cells or changes in metabolism. A drug’s effect on this signal may have little to do with the disease.

| Which medicines could we check? | Number |
| --- | ---: |
| Exact matches with a result on this rule | 50 |
| Of those, still missing gene or blood data | 28 |
| Of those, no clear answer in either earlier cell search | 15 |
| Readings near both 1 and 10 µM, regardless of gene data | 7 |

The last row is small because the concentrations in the original experiment rarely lined up with the gene tests. A missing growth reading is still missing. We could compare the two experiments 133 times for 43 medicines at levels within a factor of 1.25. They gave different answers 16 times. [Compare both readings](growth.csv).

## Would it change the next experiment?

In a separate test of airway contraction or relaxation, four medicines from our list had results in human tissue or people. Salmeterol, albuterol, montelukast and zafirlukast each appeared in different experiments. The conditions ranged from isolated tissue to a bronchial challenge. The [mouse experiments](https://patents.google.com/patent/US11185548B2/en) measured immune cell movement. The ChEMBL records for voriconazole and miconazole put the test level of 1 µM inside our earlier blood estimates. The two readouts were different and neither quantified better breathing or airway repair.

**Quizartinib needs a recheck.** One value was 77% at 0.00232 µM. The neighboring readings were 96% and 111%. Our earlier growth panel was at 136% near the dip. The blood estimate also needs care. The parent drug is [at least 99% bound in plasma](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=29cdbcfe-497d-4e78-bb7b-2d4acafe8e86). An estimate assuming exactly 99% binding can overstate the amount available. We would not let that isolated dip decide the gene comparison.

## Did any ranking avoid these problems?

CellGemma’s drug list had one growth warning in ten. ParticleGAN’s two lists had three and five, with one unknown in the first list. Replacing the generated inputs with measured ones left all 20 choices the same.

| Ten choices per method | Warning | No such warning | Unknown |
| --- | ---: | ---: | ---: |
| CellGemma drug | 1 | 9 | 0 |
| ParticleGAN | 3 | 6 | 1 |
| ParticleGAN repeat | 5 | 5 | 0 |
| Measured substitute | 3 | 6 | 1 |
| Measured substitute repeat | 5 | 5 | 0 |

All 33 methods had the same 58 medicines to choose from. 17 had a warning among 49 with usable results. Even if every unknown went either way, **230 of 528 pairs of lists** differed in the number of growth warnings. That is a comparison on this lab signal only. It cannot tell us which model would find a working treatment. [Compare the full rankings](methods.csv) · [Every pair of lists](paired.csv.gz).

[Other functional measurements](comparisons.csv) · [Earlier cell tests](../original_screens/README.md) · [Study plan](PLAN.md) · [How we interpreted the measurements](CROSSCHECK.md)
