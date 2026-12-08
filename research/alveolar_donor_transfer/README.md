# Can a model of COPD alveolar cells choose a repair drug or identify steroid response?

**The ALZ Unified v17 model did not earn a place in the COPD repair shortlist.** A mixture of measured cells beat it on held-out donors in all three cohorts. The model's RNA direction detected a response to budesonide in DISARM. In the independent GLUCOLD trial, the six-month fluticasone difference pointed in the same direction, but its interval included zero. The two model seeds also disagreed on the sign of the DISARM effect when scored separately. Keep direct measurements of damaged human alveolar-cell function as the next decision for repair candidates. [Frozen design](PROTOCOL.md) · [Independent test freeze](https://github.com/difflabai/copd-perturb-gan/commit/ee82f391d85d894dcbac35913c583ba50bbef93f)

![Paired changes in two randomized COPD airway studies, comparing the ParticleGAN and measured donor directions with participant bootstrap intervals](airway_trials.png)

Each point is a treatment-minus-comparator difference in within-person change. Bars show 95% participant-bootstrap intervals with gene weights held fixed. The two studies used different assays, inhalers, tissue preparations and follow-up periods. Their score units differ.

## From alveolar training donors to randomized patients

**DISARM.** After a common run-in, patients with stable COPD were randomized to inhaled budesonide/formoterol 400/12 µg twice daily or formoterol alone 12 µg twice daily, among other arms. Paired bronchial brushings were available for 16 of 20 and 20 of 21 participants respectively in the public expression data. At 12 weeks the treatment difference along the frozen model direction was **+1.27 score units (95% interval +0.35 to +2.17)**. Along the measured training-donor direction it was +0.73 (−0.04 to +1.52). Their paired difference of +0.53 (−0.23 to +1.32) leaves the relative performance uncertain. In former smokers alone, the model difference was +1.10 (−0.15 to +2.36), with ten complete pairs per arm. [DISARM trial](https://pubmed.ncbi.nlm.nih.gov/34464242/) · [Expression data](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE162120) · [Paired estimates](airway_effects.csv)

**GLUCOLD.** We froze the same gene weights and the independent comparison before reading the array values. The public series has 221 bronchial biopsies from 90 distinct recorded patient IDs. Of 33,297 array probes, 334 mapped unambiguously to 293 of our 346 genes, retaining 78% of the model's squared weight and 81% of the empirical direction's. DISARM had measured 322 of the 346. GLUCOLD randomized 114 steroid-naive patients with moderate-to-severe COPD to fluticasone propionate 500 µg twice daily for six or 30 months, fluticasone/salmeterol 500/50 µg twice daily, or placebo. Complete paired biopsies form a subset of the randomized population. [GLUCOLD clinical trial](https://pubmed.ncbi.nlm.nih.gov/19841453/) · [Source expression and array annotation](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE36221) · [Available biopsies by assignment and visit](glucold_availability.csv)

| GLUCOLD comparison | Complete pairs, active / comparator | Model RNA difference (95% interval) |
| --- | ---: | ---: |
| Fluticasone alone vs placebo, baseline to six months, **primary** | 37 / 16 | +0.42 (−0.10 to +0.96) |
| Fluticasone/salmeterol vs placebo, baseline to six months | 14 / 16 | +0.83 (+0.12 to +1.52) |
| Continuous fluticasone vs placebo, baseline to 30 months | 17 / 15 | +0.35 (−0.78 to +1.50) |
| Fluticasone/salmeterol vs placebo, baseline to 30 months | 10 / 15 | −0.93 (−2.09 to +0.25) |
| Continue fluticasone vs switch to placebo, months 6 to 30 | 18 / 17 | +0.62 (−0.22 to +1.41) |

The primary difference remained positive after dropping any one participant (+0.28 to +0.52). Its two-sided label-permutation check gave p = 0.191. This approximate check permutes complete participants and does not reconstruct the trial's covariate-adaptive randomization. The empirical signature gave +0.66 (−0.01 to +1.36) at six months. The six-month combination result involves a second active drug and a secondary comparison. Gene weights, patient pairs and treatment were never fitted to these outcomes. Missing follow-up, changes in airway cell composition and platform mapping can affect both analyses. [GLUCOLD estimates and sensitivities](glucold_effects.csv) · [Mapped genes and weight coverage](glucold_coverage.json)

The original GLUCOLD investigators reported clinical and inflammatory effects of inhaled steroids and identified other expression changes associated with FEV₁ decline. The expression matrix supplies no patient-linked FEV₁ trajectory, exacerbation or pneumonia outcome for testing our score. A shift after treatment also cannot establish who would benefit before treatment. A treatment-selection study needs an independent baseline score, randomized treatment assignment and patient-linked benefit and harm outcomes. These airway samples do not measure alveolar regeneration. [Clinical outcomes](https://pubmed.ncbi.nlm.nih.gov/19841453/) · [Original transcriptomic analysis](https://pubmed.ncbi.nlm.nih.gov/23925644/)

## How well did the generator represent diseased cells?

We reused the archived training-only projection and three whole-donor splits for 1,627 AT2 cells from 12 former smokers (eight COPD, four controls). Each minibatch gave training donors equal probability within diagnosis. Two external studies contributed six donors (3,662 cells, Emphysema Cell Atlas) and four smoking-exposed donors (3,007 cells, GSE171541). They had previously been evaluated with the historical EMPF model. Each score below averages donors within diagnosis, then diagnoses and folds equally. Lower energy distance means the generated and observed distributions were closer in that cohort's eight standardized coordinates. [Primary cohort](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE173896) · [External smoking cohort](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE171541) · [Original conditioning audit](../../protocols/conditional.md)

| Distribution | Held-out primary | Emphysema Cell Atlas | GSE171541 |
| --- | ---: | ---: | ---: |
| ParticleGAN, 3,000 updates | 0.872 | 1.578 | 3.035 |
| Measured cells from same diagnosis | 0.847 | 1.589 | 3.052 |
| Measured cells pooled equally across diagnoses | **0.827** | **1.452** | **2.792** |
| Control cells shifted to the training diagnosis mean | 0.882 | 1.640 | 3.135 |

The generator improved slightly over the same-diagnosis average externally because its estimates were closer for the controls. **All five external COPD donors were better represented by measured COPD cells.** For the two donors in GSE171541 the model scores were 3.045 and 2.478 against empirical scores of 2.536 and 1.981. Four independent sampling draws per trained model preserved the conclusion. At 750, 1,500 and 3,000 steps, the model averaged 3.054, 3.001 and 3.035 in GSE171541, and 1.584, 1.542 and 1.578 in the atlas. The decision used 3,000 throughout. [All donor comparisons](donor_energy.csv) · [Learning curves and repeat draws](energy_summary.csv)

The trained generator reproduced only **1.1–4.5% of the measured distance** between the COPD and control group means across six fold–seed pairs. For one pair the generated direction opposed the measured one. A second draw of 4,096 cells gave nearly the same direction for each fitted model (all cosines above 0.998). Across training seeds, the clinical conclusion was less stable. Using seed 22 alone gave a DISARM difference of +2.33 and seed 251 alone gave −0.31. Leaving one fold out gave +1.09 to +1.18. Unit normalization can turn a short and poorly learned diagnosis contrast into a sizable airway score. [Contrast lengths and angles](diagnosis_separation.csv) · [Seed and fold sensitivity](airway_omissions.csv)

Both ALZ configurations used the unmodified, release-verified ParticleGAN 0.16.2 wheel, with two seeds and 3,000 steps. Each seed had a primary and a challenger fit for every fold. The configurations set different RHBI transport parameters, but **all corresponding saved weights and draws were identical** for this eight-dimensional task. These are six distinct final numerical states across twelve runs. The native recipe reported an RHBI weight of zero in both settings. [Configuration and runtime audit](audit.json) · [Shared formulation](../replication_priorities/inputs/formulation.json) · [Model states](weights/)

## What changed for the drug shortlist?

We projected the original signed CellGemma responses for 355 drugs onto the frozen v17 disease contrasts. Among the 55 drugs with matched measurements in both lung cancer lines, we compared five picks per method. A hit required a positive measured RNA direction against both human COPD references in the target line. The five v17 selections were everolimus, sirolimus, hydrocortisone, nadolol and lovastatin. Sirolimus, hydrocortisone and nadolol passed in HCC515. Each line's hit definition and its outcomes were public before the study. [Forecast and gene-weight freeze](https://github.com/difflabai/copd-perturb-gan/commit/48076e814489b35681688348a7edb6a37d01c9a0) · [All selections and hits](five_drug_results.json)

| Ranking rule | HCC515 hits / 5 | A549 hits / 5 |
| --- | ---: | ---: |
| Current ParticleGAN score | 3 | 2 |
| Donor-balanced measured AT2 contrast | 2 | 3 |
| Original two-cohort CellGemma score | 3 | 1 |
| Historical EMPF score | 1 | 2 |
| Measured response in the other lung cell line | **4** | 2 |

Daptomycin's new model cosine changed from −0.051 on the original run to +0.062 on repeat, with the same three donor prompts. It still lacks a confirmed matched lung-cell perturbation. Budesonide scored +0.209 and +0.161 respectively, but its randomized airway findings do not show established emphysema repair. Lung cancer line responses and nominal model input of 1 µM provide no measurement of attainable free alveolar exposure or cell viability. Retain the [independent osteoglycin fragment comparison](https://github.com/difflabai/copd-perturb-gan/pull/86) for functional replication in human COPD cultures, with pretreatment impairment, matched vehicle and viability, before spending a functional slot on these generated rankings. [Daptomycin identity and abundance audit](https://github.com/difflabai/copd-perturb-gan/pull/28) · [Original organoid measurements](https://pmc.ncbi.nlm.nih.gov/articles/PMC11937367/)

## Reproduce

Run from the repository root in the [current Python environment](../../requirements.txt). The two GLUCOLD source files are downloaded and verified by digest, or can be supplied by directory using `--cache` in the GLUCOLD and stability scripts. The GEO study metadata and baselines are public. The full source acquisition also supports preparing the two cell-data matrices from raw counts.

```sh
python -B scripts/fetch.py
python -B scripts/primary.py
python -B scripts/independent.py
python -B scripts/train.py --verify --workers 6
python -B scripts/sample.py --condition copd --fold 0 --seed 22 --count 4
python -B research/alveolar_donor_transfer/distributions.py
python -B research/alveolar_donor_transfer/forecast.py
python -B research/alveolar_donor_transfer/benchmark.py
python -B research/alveolar_donor_transfer/airway.py
python -B research/alveolar_donor_transfer/glucold.py
python -B research/alveolar_donor_transfer/stability.py
python -B research/alveolar_donor_transfer/audit.py
python -B research/alveolar_donor_transfer/figure.py
```

The standard training command without `--verify` regenerates all 12 v17 archives. Their weights and preprocessing support new samples without downloading the trial data. Historical EMPF runs and their original package pin remain available under the [historical reproduction instructions](../../REPRODUCE.md#historical-smoking-related-copd-pilot).
