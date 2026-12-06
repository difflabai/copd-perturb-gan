# Does baseline exhaled nitric oxide help forecast the reduction in COPD attacks?

In two trials of add-on dupilumab, patients with screening blood eosinophils ≥300/µL and elevated baseline fractional exhaled nitric oxide (FeNO ≥20 ppb) had larger crude reductions in recurrent moderate or severe exacerbations than the remainder of the enrolled patients. The same subgroup’s result in BOREAS gave a closer estimate of the NOTUS result than a whole-trial forecast in both groups. Selecting individuals for treatment using FeNO alone would require stronger evidence.

| Trial and FeNO group | Dupilumab events / patient-years | Placebo events / patient-years | Fewer attacks per 100 patient-years |
| --- | ---: | ---: | ---: |
| BOREAS, ≥20 ppb | 110 / 188.1 | 178 / 180.8 | 40.0 |
| BOREAS, remainder | 186 / 270.1 | 244 / 274.0 | 20.2 |
| NOTUS, ≥20 ppb | 84 / 156.8 | 165 / 160.6 | 49.2 |
| NOTUS, remainder | 179 / 265.7 | 187 / 256.7 | 5.5 |

For each arm, we subtracted the high-FeNO event count and follow-up from the corresponding full analysis. The remainder includes everyone outside the reported high group, including any missing measurement. Published person-time was rounded to one decimal place. These rates count recurrent attacks. Aggregate event counts lack the participant-level clustering needed to quantify the uncertainty around the crude treatment-by-group contrast. In the prespecified high group the reported adjusted rate ratios were 0.625 (95% CI 0.450 to 0.869) and 0.471 (0.328 to 0.675), respectively. The latter estimate is nominal under the NOTUS testing hierarchy. [FDA review, Tables 12, 24, 65 and 73](https://www.accessdata.fda.gov/drugsatfda_docs/nda/2026/761055Orig1s064.pdf#page=203) · [Product summary defining the 20 ppb threshold](https://www.medicines.org.uk/emc/product/8553/smpc)

We evaluated forecasts only in NOTUS. Every method received the same observed NOTUS placebo rate in each group. ParticleGAN’s fixed rate ratio predicted 29.2 and 20.7 fewer events per 100 patient-years in the high group and remainder. The crude overall BOREAS ratio predicted 31.2 and 22.1. Transferring the two crude BOREAS subgroup ratios predicted 41.7 and 16.5. The earlier subgroup information reduced error in both groups, although it still overestimated the benefit in the remainder. This is one retrospective trial-to-trial check. [All forecasts](comparison.csv) · [Reconstructed groups](rates.csv)

A pooled participant-level conference analysis of the same trials reported an interaction between treatment and baseline FeNO (P=0.006). The FDA review describes uncertainty about the threshold, smoking-related variation and whether FeNO adds independent information beyond blood eosinophils. Neither the pooled report nor the subgroup results add an independent trial. The actionable research question is whether FeNO improves a treatment decision over exacerbation history and eosinophils when tested in new patients, with urgent care, daily function and harms measured alongside attack rate. Both trials list qualified-researcher access through Vivli. [Pooled participant-level analysis](https://doi.org/10.1164/ajrccm.2025.211.Abstracts.A1376) · [FDA assessment of the biomarker](https://www.accessdata.fda.gov/drugsatfda_docs/nda/2026/761055Orig1s064.pdf#page=245) · [BOREAS registry](https://clinicaltrials.gov/study/NCT03930732) · [NOTUS registry](https://clinicaltrials.gov/study/NCT04456673)

## Reproduce

The forecasts are the archived ParticleGAN 0.16.2 ALZ Unified v17 results used in the [program review](../README.md). The subgroup analysis reuses those fits. From the repository root, run both checks with Python 3.

```sh
python3 research/replication_priorities/audit.py --check
python3 research/replication_priorities/subgroups/score.py --check
```
