# A cardiac endpoint changed the COPD shortlist

**The stricter check leaves one drug link and no repurposing lead.** The [two-release check](VINTAGES.md) retained four genes. Only ALDH2 had an approval flag without an exact COPD clinical record. The genetics and expression data offer no clear reason to inhibit it with disulfiram.

[Follow-up in 134 people](cells/README.md) found a small ALDH2 difference in former smokers. The four-gene ParticleGAN score tracked faster loss in training and failed to improve prediction in held COPD participants.

**Drop vernakalant and patritumab deruxtecan from this search.** The [phenotype audit](MAPPING.md) traced the only qualifying KCND3 result to a cardiac arrhythmia study. In the 776-target model universe that source alone accounted for 8 of 24 targets above the cutoff. In the full December data it accounted for 57 of 213. [Reproducible report for curators](share.md)

## What changes for the airway work?

- **Vernakalant** blocks several ion channels. Its mapping to KCND3 produced two drug records for the same active ingredient. The [European assessment](https://www.ema.europa.eu/en/medicines/human/EPAR/brinavess) covers monitored intravenous cardioversion and warns about a drop in blood pressure or heart rate. There is no support here for a safe chronic lung exposure or benefit.
- **Patritumab deruxtecan** binds ERBB3. Its 0.523 score came from an [asthma and COPD overlap study](https://pubmed.ncbi.nlm.nih.gov/35104449/), which cannot tell us whether inhibiting or stimulating that receptor would help people with smoking-related damage. An antibody carrying cytotoxic cargo is a poor way to test that question. [HERTHENA-Lung01](https://pmc.ncbi.nlm.nih.gov/articles/PMC10713116/) reported drug-related interstitial lung disease in 12 of 225 cancer patients, including one fatal event. The database flags approval somewhere. The [US application discussed by the sponsors](https://www.merck.com/news/patritumab-deruxtecan-biologics-license-application-for-patients-with-previously-treated-locally-advanced-or-metastatic-egfr-mutated-non-small-cell-lung-cancer-voluntarily-withdrawn/) was withdrawn in 2025. The flag does not verify current authorization.
- **HDAC6, PTGDR2 and GSK3B** had no direct qualifying genetic result. The same held for the separate emphysema check. Only PTGDR2 had a matching phase 2 or later clinical program here. The [AZD1981 trial](https://pubmed.ncbi.nlm.nih.gov/23827726/) found no clear benefit on FEV1 or health status. Keep the [HDAC6 airway function comparison](../hdac6/share.md) separate from the [growth screen](../lincs/README.md). This analysis cannot identify which target caused the kenpaullone signal.

The joint ParticleGAN list included TGFB2 and TLR4. Broadening the threshold from 0.8 to 0.5 accounts for both hits. Only TGFB2 passed the narrower study-label check. Two of the four second-round hits, EDNRA and NR3C1, qualified genetically only through the arrhythmia study. Their clinical records still count in the frozen test. We have left those selections visible.

## Did the models choose better targets?

**Neither primary test passed the [decision rule](PROTOCOL.md).** Each list had 20 distinct genes among 776 eligible targets. We replayed the [full RNA contrasts](../current_v17/FULL_RNA.md) from ParticleGAN 0.18.0, using the same ALZ Unified v17 settings. The Google comparator used the magnitude of each gene’s predicted response in the original CellGemma panel after blank correction. The ranking cannot establish that a drug binds a particular protein.

| [Genetic evidence](risk_scores.csv) | Hits with score ≥ 0.5 | Hits at ≥ 0.8 | Average precision at 0.5 |
| --- | ---: | ---: | ---: |
| Separate ParticleGAN | 0 | 0 | 0.035 |
| Measured expression change | 0 | [0](risk_strict_scores.csv) | 0.036 |

The joint model retrieved 2 and Google retrieved 0 at 0.5. A uniform draw would average 0.62 given 24 qualifying targets. We [froze these lists](https://github.com/difflabai/copd-perturb-gan/commit/c7ef47c) before opening the disease genetics rows. The [source audit](source_traits.csv.gz) traces every match to a study, variant and phenotype. No qualifying burden test surfaced among these eligible genes. The evidence table and source studies can have different quality flags. We retain the source flags.

**After seeing the results**, we also [kept the lists fixed](narrow_scores.csv) and required a plain disease name, a single disease mapping and positive case and control counts. This retained 5 qualifying targets overall and 0 on the primary list. This sensitivity analysis excludes useful subtypes and coded diagnoses too. Even a plain name can include indirect phenotypes.

| [Clinical development](clinical_scores.csv) | Phase 2 or later | Approvals alone |
| --- | ---: | ---: |
| Separate ParticleGAN plus genetics | 4 | 1 |
| Genetics alone | 6 | 2 |

A uniform draw would average 2.14 given 83 qualifying targets. Measured change plus genetics retrieved 4. Drug count alone retrieved 8. Average precision was 0.124 for the primary and 0.232 for drug count. Only 14 eligible targets had [approval records](clinical_strict_scores.csv). We [froze these lists](https://github.com/difflabai/copd-perturb-gan/commit/7734f89) before opening the [clinical rows](clinical_evidence.csv.gz). Mechanism and clinical data can overlap. A stopped, negative or comparator program can still count. The [follow-up filter](investigate.csv) excluded targets with any matching clinical record, even phase 1 or unknown. It required a named drug ID with an approval flag somewhere.

[All primary and comparator predictions](combined.csv.gz) · [Genetic selections](risk_selected.csv) · [Clinical selections](clinical_selected.csv) · [Lead coverage](genetic_coverage.csv) · [Narrow check](narrow_coverage.csv) · [How to reproduce both rounds](REPLAY.md)
