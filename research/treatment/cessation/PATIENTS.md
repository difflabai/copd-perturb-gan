# Can the lung signal survive separate drug runs and human comparisons?

**Hold linsitinib.** The favorable average hid an inconsistent high-concentration response. The lower concentration missed in all four additional airway comparisons. Within people with COPD, the data remain compatible with both faster and slower subsequent lung-function loss. Nobody here was randomized to linsitinib.

[Analysis plan committed before linking drug profiles with outcomes](PATIENT_PLAN.md) · [All decisions](adjudication.csv) · [Growth evidence](../mechanisms/DOSE.md)

![Seven A549 profiles and one THP1 profile raised growth concerns. In 49 people who had COPD, the later rate of lung function change was uncertain across all seven profiles.](../mechanisms/dose/growth.png)

## A signal that depends on averaging

The [16-weight generator](../mechanisms/SEARCH.md) and the average of its top examples both chose linsitinib. The [primary RNA test](../mechanisms/hits.csv) passed at 10 and 1.11 µM. Both 10 µM responses pointed in the intended direction, but only one exceeded the 0.05424 threshold. The [individual scores](signatures.csv) were 0.0356 and 0.0848, with a [cosine of just 0.0154](agreement.csv) between those full profiles. Recomputing the direction after averaging response vectors gave 0.0857. Normalization explains why the result can exceed both individual scores. The lower profile scored 0.0834. There is just one lower-dose signature.

The two run identifiers, as well as each RNA signature's component wells, do not measure different human donors. The growth findings include a [correction](../mechanisms/CORRECTION.md) and substantial differences between assays. Neither a single growth result nor the normalized RNA score establishes preservation of epithelium.

## Direction in smokers and people who quit

For the four additional groups, a positive cosine means the response points from COPD toward the group without COPD at the same smoking status. We reused [the earlier processing](FOLLOWUP.md). Each group has its own donors. We cannot rule out overlap between separately deposited series. Intervals resample people within groups. For the 8-person quitting study, the contrast is their own post-cessation change.

| Comparison | Controls / COPD | 10 µM, cosine (95% bounds) | 1.11 µM, cosine (95% bounds) |
|---|---:|---:|---:|
| Additional former, bronchial | 40 / 24 | +0.041 (−0.017 to +0.084) | −0.024 (−0.081 to +0.048) |
| Additional current, bronchial | 26 / 14 | +0.009 (−0.038 to +0.057) | −0.053 (−0.104 to +0.036) |
| Current, small airway | 72 / 22 | +0.013 (−0.030 to +0.052) | −0.025 (−0.071 to +0.031) |
| Former, small airway | 14 / 8 | −0.003 (−0.053 to +0.055) | −0.092 (−0.125 to +0.020) |
| Nasal change after quitting | 8 pairs | −0.082 (−0.105 to −0.030) | −0.005 (−0.046 to +0.030) |

All four lower-concentration point estimates stayed negative on leaving any one person out. The wider resampling intervals all crossed zero. Removing the PC3 component and using rank-normalized small-airway measurements are reported [alongside all seven candidates](donors.csv). The original extra check on sample counts caught 63 never smokers coded as non-current in the small-airway series. They have no former-smoker COPD comparator and were excluded before reporting, as intended by the smoking-matched design.

## Is similarity associated with slower loss of lung function?

The [cohort](https://thorax.bmj.com/content/77/1/31) had repeat spirometry over at least four years. Each estimate below is a difference in the **subsequent FEV₁ slope** in mL/year per standard deviation of greater similarity between a person's baseline bronchial RNA and the measured A549 response. Positive numbers are more favorable. These are adjusted associations, not effects of administering the compound. The groups overlap.

| People | 10 µM response, estimate (95% interval) | 1.11 µM response, estimate (95% interval) |
|---|---:|---:|
| 49 with COPD, primary | +10.8 (−8.3 to +29.9) | +5.2 (−22.0 to +32.3) |
| All 134 | +11.6 (+2.2 to +21.0) | +7.1 (−5.6 to +19.7) |
| 85 without COPD | +10.1 (−0.5 to +20.7) | +5.5 (−4.8 to +15.8) |

The positive interval in the whole cohort was one of many comparisons and did not repeat at lower exposure. Within COPD the point estimates exceeded about 87% and 67% of other measured drugs, short of the target at both concentrations. Removing one person changed the adjusted estimates to ranges of +4.7 to +15.2 and −5.9 to +8.7 respectively. The reversed ParticleGAN basal direction gave −2.9 (−22.2 to +16.5) in COPD. [Seven candidates and three controls](clinical.csv) · [Full panel](associations.csv) · [Regression and donor checks](patient.py)

**The other observation worth pursuing is about HSP90.** Luminespib and BIIB021 each aligned with all eight external comparisons (four groups, two exposures). Each had one high-dose signature miss. All four COPD slope intervals for that pair crossed zero, and both inhibited cancer cell growth. These observations motivated a separate [human airway experiment](../hsp90/PROTOCOL.md). The two were found in measured data, outside the primary model's ten choices.

## Why a clean RNA signal would still be insufficient

Linsitinib inhibits IGF1R and insulin receptor signaling. There is [human oral experience in cancer](https://pubmed.ncbi.nlm.nih.gov/25212606/). In [five patients](https://pubmed.ncbi.nlm.nih.gov/26972330/) a single study exposure gave a median peak total plasma concentration of 1,789 ng/mL. At [421.5 g/mol](https://pubchem.ncbi.nlm.nih.gov/compound/11640390) that is about 4.24 µM, below the high culture concentration. This says nothing about sustained unbound drug in airway cells. [A randomized cancer trial](https://pubmed.ncbi.nlm.nih.gov/25795408/) reported grade 3 or worse hyperglycemia. The experience does not establish tolerability for chronic COPD.

[Experimental fibrosis work](https://pubmed.ncbi.nlm.nih.gov/40517732/) suggests a potential effect on fibroblasts. However, [loss of epithelial IGF1R in mice](https://pmc.ncbi.nlm.nih.gov/articles/PMC5115747/) also disturbed the timing of bronchiolar regeneration. Pulmonary fibrosis, toxic injury and smoking-related COPD differ. A useful therapeutic result would require better barrier or transport after injury in viable primary epithelium, followed by evidence of preserved breathing and activity with tolerable metabolic effects. We found no basis to advance this drug from these results.

## Reproduce

Use the [airway sources](REPLAY.md) and the [adjudicated RNA profiles](../mechanisms/REPLAY.md) in the same Python environment. Run `python -B patient.py "$DATA"`, then `python -B -m unittest discover`. Add `--write` only to rebuild tables. The script verifies the original RNA projections and checks that the samples in each disease contrast contain both diagnosis groups. All intervals in the clinical table use HC3 standard errors with a t reference. Leave-one-out fits recalculate dose-profile scaling and clinical imputation. The five-fold prognosis study is separate from these association checks.
