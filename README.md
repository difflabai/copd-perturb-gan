# Smoking-related COPD and alveolar repair

[Can an earlier breathing-exercise cohort stand in for the clinic rehabilitation arm?](research/historical_controls/README.md)

[Does a baseline walking forecast sharpen the breathing-exercise trial result?](research/active_rehabilitation/README.md)

[Can baseline activity limitations identify who benefits more from diaphragmatic stimulation?](research/conditioned_benefit/README.md)

[Does diaphragmatic stimulation add a measurable daily-activity benefit in COPD?](research/baseline_prognosis/README.md)

[Did adding doxycycline help outpatients through a COPD exacerbation?](research/program_transfer/README.md)

[Can an earlier COPD trial establish that withdrawing inhaled steroids preserves lung function?](research/withdrawal_margins/README.md)

[Can a first hallway walk rule out low oxygen saturation on the second?](research/followup_screen/README.md)

[Does early noninvasive ventilation reduce deaths during an acute COPD admission?](research/baseline_risk_transfer/README.md)

[Does inspiratory muscle training add walking benefit to COPD rehabilitation?](research/prognostic_adjustment/README.md)

[Does overnight oxygen delay death or long-term oxygen use in COPD?](research/replication_intervals/README.md)

[Does added breathing training relieve breathlessness that limits daily life?](research/symptom_assessment/README.md)

[How well does RSV vaccination prevent hospital admissions relevant to older adults with COPD?](research/forecast_support/README.md)

[Does vitamin D prevent COPD exacerbations in people with low vitamin D?](research/vitamin_d_transfer/README.md)

[How often does a 30-metre walking gain accompany better health status in COPD?](research/meaningful_change/README.md)

[Can one rehabilitation trial predict who will fall short of a 30-metre walking gain in another?](research/functional_transport/README.md)

[How much time does azithromycin add before a first COPD exacerbation?](research/event_free_time/README.md)

[Does simvastatin prevent attacks in smoking-related COPD?](research/statin_repurposing/README.md)

[Does scheduled morphine improve severe chronic breathlessness?](research/symptom_relief/README.md)

[Does nutritional support after a COPD admission improve survival?](research/nutrition_outcomes/README.md)

[How much pulmonary rehabilitation can people complete at home?](research/home_program/README.md)

[Do A549 dose omissions still clear the threshold in a second screen?](research/assay_confirmation/README.md)

[How often does dupilumab improve respiratory quality of life in eosinophilic COPD?](research/clinical_response_replication/README.md)

[How many quercetin recipients could have had meaningful symptom relief?](research/outcome_overlap/README.md)

[How often did respiratory quality of life improve alongside a negative week-eight adverse-event checklist?](research/arm_specific_response/README.md)

[Did respiratory quality of life and daily symptoms improve in the same people?](research/paired_response/README.md)

**Current decision.** Daptomycin repeated a weak predicted RNA shift. On a 55-drug retrospective check, measured A549 responses found four HCC515 hits in five picks, compared with three for the AT2 model.

[At which doses do COPD RNA signals coexist with loss of lung-cell abundance?](research/dose_window/README.md)

[Do the lung RNA candidates suppress A549 cell abundance?](research/molecular_counterscreen/README.md)

[How much re-exacerbation risk can a five-day steroid course exclude?](research/medication_reduction/README.md)

[Does adding balance training to pulmonary rehabilitation prevent falls?](research/falls/README.md)

[How much does maintenance azithromycin help people with frequent COPD exacerbations?](research/treatment_setting/README.md)

[Does the telmisartan airway signal transfer beyond a pretreatment assay?](research/telmisartan/README.md)

[Which airway result merits a COPD retest?](research/assay_exposure/README.md)

[Can a bronchodilator’s spirometry result predict how patients feel?](research/clinical_surrogates/README.md)

[How much does cessation medication increase sustained quitting in COPD?](research/prevention_offers/README.md)

[Did itepekimab reduce exacerbations consistently in former smokers?](research/external_program/README.md) · [Does adding breathing training improve walking capacity in stable COPD?](research/functional_followup/README.md) · [Which inhaler comparisons reduce COPD exacerbations?](research/head_to_head/README.md) · [How many patients might gain three months before readmission or death?](research/event_readout/README.md) · [How much time does home ventilation add before a first readmission or death?](research/treatment_timing/README.md) · [Can background pneumothorax rates guide endobronchial valve decisions?](research/local_risk/README.md) · [What is the early pneumothorax risk after endobronchial valves?](research/arm_transport/README.md) · [Who gains quality of life after lung-volume-reduction surgery?](research/clinical_decision_transfer/README.md) · [Adding roflumilast for COPD with recurrent exacerbations](research/benefit_harm_transfer/README.md) · [Selecting an oral-rinse intervention by baseline symptoms](research/treatment_policy/README.md) · [Respiratory quality of life after oral rinse](research/functional_response/README.md) · [Oral steroids by eosinophil count during an exacerbation](research/subgroup_transfer/README.md) · [Treatment decisions across all six studies](research/treatment_decisions/README.md) · [Marketed candidates and clinical evidence](research/candidate_translation/README.md) · [Functional compound tests](research/functional_transfer/README.md) · [Randomized treatment outcomes and v17 replay](research/patient_outcomes/README.md) · [Research overview](RESEARCH.md) · [Candidate leaderboard](RESEARCH.md#candidate-leaderboard) · [Benchmark leaderboard](RESEARCH.md#benchmark-leaderboard) · [Branded report](https://difflabai.github.io/copd-perturb-gan/)

[Read the 355-drug research report](https://difflabai.github.io/copd-perturb-gan/screen.html) · [Download the trained models](https://github.com/difflabai/copd-perturb-gan/releases/tag/v0.1.0) · [Model card and quickstart](MODEL_CARD.md)

**A 355-drug model screen found one reproducible RNA lead, the peptide antibiotic daptomycin.** Its weaker-cohort score fell from +0.014 to +0.003 on repeat. We found no matching measured lung-cell response for it, no OTC candidate passed both runs, and the screen provides no evidence of recovered lung tissue or breathing capacity. [All 355 rankings](results/expanded/screen_ranks.csv) · [Repeat decisions](results/expanded/repeat_decisions.csv)

The project asks whether a drug can preserve breathing capacity and daily function after long-term smoking, and eventually recover function already lost. The project focuses on alveolar type II (AT2) cells, which maintain the lining of the air sacs. The available measurements are snapshots of human lung RNA, spirometry and a published mouse perturbation study. [Study design and amendments](protocols/pilot.md) · [Reproduction and model use](REPRODUCE.md)

Correcting how ParticleGAN receives diagnosis and samples training cells improved its distribution estimates on both external cohorts. Donor-balanced resampling still scored better for every external COPD donor. The CellGemma screen used measured RNA from the outset. [ParticleGAN conditioning audit](#particlegan-conditioning-audit)

## Expanded model screen of marketed drugs

We selected 249 prescription nonpeptides, 63 OTC-listed nonpeptides and 43 peptide or peptide-derived drugs from a US marketed-product snapshot. Every ingredient had a distinct molecular structure. Of the 63 OTC entries, 34 also matched an active OTC ingredient by exact name in Drugs@FDA. Availability applies to the listed route. For example, the OTC budesonide product is nasal. [Catalog and routes](data/expanded_compounds.csv) · [Selection protocol](protocols/expanded.md) · [FDA NDC Directory](https://www.fda.gov/drugs/drug-approvals-and-databases/national-drug-code-directory)

Google CellGemma predicted a response to each structure in alveolar type II (AT2) cells from three emphysema donors. We scored all 1,065 predictions against two human comparisons of COPD with smoking-exposed controls. We also projected each prediction onto the control-versus-COPD difference from nine trained ParticleGAN generators, compared that result with a donor-balanced estimate from real cells, and scored it through 15 trained lung-function networks. We ranked drugs by the weaker of the two human RNA scores. Eleven drugs had positive means in both cohorts. Four also passed the donor, generator and real-cell checks. [Donor scores](results/expanded/screen_donors.csv) · [ParticleGAN scores](results/expanded/screen_gan_folds.csv.gz) · [FEV1 sensitivities](results/expanded/screen_fev1_folds.csv.gz)

We repeated 16 prespecified candidates with fresh samples from CellGemma on the same three donors. After seeing the initial scores, we also repeated nadolol and difluprednate so that every drug passing the initial checks received a second run. Scores below are cosines, with positive values indicating a prediction closer to the smoking-control RNA profile. [Prespecified repeats](results/expanded/repeat_decisions.csv) · [Two exploratory repeats](results/expanded/gate_repeat_decisions.csv)

| Candidate | Initial rank | Weaker cohort, initial | Weaker cohort, repeat | What decided the result |
| --- | ---: | ---: | ---: | --- |
| Sildenafil | 1 | +0.0342 | +0.0284 | ParticleGAN disagreed in both runs. |
| Daptomycin | 6 | +0.0140 | +0.0030 | Passed the RNA and generator checks twice. Neither lung cell line had a matched experiment. |
| Nadolol | 8 | +0.0110 | −0.0266 | The primary cohort score changed sign. The measured A549 result also disagreed in the second cohort. |
| Difluprednate | 9 | +0.0093 | +0.0054 | Both the generator and the real-cell comparison changed sign. Its listed route is ophthalmic. |
| Budesonide | 10 | +0.0038 | +0.0036 | Both measured lines agreed, but the initial real-cell comparison was negative. Only one of three repeat prompts scored positive in the second cohort. |
| Levocetirizine dihydrochloride | 11 | +0.0007 | −0.0218 | The oral OTC antihistamine lost its primary-cohort signal. |

![Initial and repeat scores for the three leading drugs in each group](results/expanded/replication.png)

The model reproduced much of the ranking among the 16 prespecified repeats (Spearman ρ = 0.91). Its agreement with measured 24-hour lung cancer cell-line perturbations was much weaker (ρ = 0.12–0.21). Only 67 drugs had matching data in at least one line, including 55 in both. In 618 of 1,350 donor-label permutations, at least one of 355 candidates achieved a score as high as the actual winner (familywise p = 0.458). In a separate check against 36 paired participants in the randomized DISARM airway study, the model ranked the actual drug, budesonide, 37th of 355 by RNA agreement (95% participant-bootstrap rank interval 5–133). The lung-function networks gave exactly zero sensitivity for 318 drugs because the short gene lists missed their features. Their sensitivity scores have no calibration to a treatment-related change in FEV1. [Calibration](results/expanded/calibration.csv) · [Permutation results](results/expanded/label_permutation.csv) · [Trial identity check](results/expanded/disarm_identity.json)

**Peptides.** Daptomycin is an intravenous lipopeptide antibiotic. Pulmonary surfactant inhibits its antibacterial activity in vitro. Its weak model signal would need a directly measured response at achievable exposure and recovery from a documented deficit in human COPD alveolar cells to support a repair hypothesis. Liraglutide, semaglutide and tirzepatide scored negative in the weaker cohort on both runs. We detected no GLP1R RNA in AT2 profiles from 13 COPD donors. That leaves effects through other cell types or organs open. In a separate randomized trial of 40 people with obesity and COPD, liraglutide improved forced vital capacity, gas transfer and symptom scores. FEV1 and six-minute walking distance showed no significant improvement. Chemical prompting for large peptides extends beyond the small-molecule benchmarks for this task. [Peptide target expression](results/expanded/peptide_targets.csv) · [Daptomycin and surfactant](https://pubmed.ncbi.nlm.nih.gov/15898002/) · [Liraglutide trial](https://pubmed.ncbi.nlm.nih.gov/35237033/) · [CellGemma model card](https://huggingface.co/google/cellgemma-e4b)

## Discovery from measured drug responses

We took the 2,001 single ingredients with at least one prescription or over-the-counter product in the US Drugs@FDA snapshot of December 2, 2026. An exact ingredient-name match, paired up/down signatures after 24 hours, and coverage in both A549 and HCC515 lung cancer cell lines left 56 drugs and 257 perturbation signatures. For each drug we asked whether its expression changes opposed the COPD-associated differences in alveolar type II cells from 12 former smokers. We ranked by the weaker agreement across the two lines. The ranking used no treatment indications or clinical outcomes. We locked the first three hits and three middle-ranked comparison drugs before checking them against GSE171541, a second cohort with two smoking-exposed COPD donors and two smoking controls. [LINCS gene sets](https://maayanlab.cloud/Enrichr/#libraries) · [Drugs@FDA source](https://open.fda.gov/apis/drug/drugsfda/download/) · [All 56 ranks](results/discovery/discovery_ranks.csv)

| Discovery rank | Drug | Discovery score, weaker line | Discovery p across 56 drugs | Held-out donor pairs positive in both lines | CellGemma, discovery RNA | CellGemma, held-out RNA |
| ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 1 | Hydrocortisone | +0.060 | 0.080 | 3 of 4 | −0.028 | +0.048 |
| 2 | Amcinonide | +0.029 | 0.702 | 0 of 4 | −0.085 | +0.142 |
| 3 | Budesonide | +0.026 | 0.764 | 2 of 4 | +0.009 | +0.022 |

Hydrocortisone stayed first after omitting any one discovery donor and after adjustment for age, sex and sample wave. In 18 of the 225 within-wave diagnosis-label permutations, at least one drug matched or exceeded its score. A549 gave a positive hydrocortisone score for all four held-out pairs, and HCC515 did so for three. In the two additional AT2 cohorts, neither hydrocortisone nor budesonide had positive scores in both lines. The four held-out comparisons share donors. [Donor sensitivity](results/discovery/donor_sensitivity.csv) · [All transfer scores](results/discovery/transfer.csv)

We ran 36 new CellGemma predictions across six compounds, three emphysema donor profiles and two sampling seeds. Budesonide had positive mean scores against both smoking-exposed cohorts under each seed. For each cohort it exceeded the median of the three comparison drugs in all three prompt donors after averaging seeds. The means were small. Budesonide fell to sixth in the covariate-adjusted discovery ranking. Amcinonide had the highest predicted transfer score of the three hits and the most negative predicted discovery score. The nominal concentration was 1 µM. These signed residual scores measure gene-expression direction and give no estimate of lung exposure, structural recovery or breathing benefit. [Raw predictions](results/discovery/cellgemma) · [Individual generations](results/discovery/model_draws.csv) · [Per-donor comparison](results/discovery/model_donors.csv)

The next three drugs after budesonide were mometasone furoate, dexamethasone and hydrocortisone valerate. An exploratory class comparison specified after seeing this cluster used the 29 drugs with an exact FDA class annotation. Six annotated corticosteroids outranked an annotated nonmember in 96% of pairings in discovery (adjusted permutation p = 0.018 across the two eligible classes), falling to 60% in the four-person transfer cohort (p = 0.33). The other 27 drugs lacked an eligible class annotation. The formal class comparison therefore covers fewer corticosteroids than can be identified from individual product labels. [Class analysis](results/discovery/classes.csv) · [Mometasone furoate label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=18ef90de-f74d-492f-a125-49da1875bd29) · [Hydrocortisone valerate label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=fd68f7a2-fa0d-4d56-8e92-71cd955cc7a9)

## Does budesonide reverse established damage?

**A randomized COPD airway dataset did not confirm consistent reversal of the two alveolar RNA signatures.** In DISARM, participants received formoterol alone or budesonide plus formoterol. We used the public bronchial brushings to compare each person's 12-week change with that of participants on the same bronchodilator. Complete pairs were available for 16 of 20 participants with budesonide plus formoterol samples and 20 of 21 with formoterol-alone samples. The analysis plan was fixed before examining the expression outcomes. All 61,783 count identifiers mapped to the study's GENCODE release. [RNA data](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE162120) · [Trial](https://pmc.ncbi.nlm.nih.gov/articles/PMC9138653/) · [Analysis plan](protocols/budesonide_trial.md)

| Fixed RNA direction | Mean difference in change from adding budesonide | 95% participant bootstrap interval |
| --- | ---: | ---: |
| Toward former-smoker controls, GSE173896 | −1.30 | −3.52 to +0.83 |
| Toward smoking controls, GSE171541 | +2.14 | −0.26 to +4.61 |
| Along CellGemma's predicted budesonide response | +0.32 | −0.14 to +0.77 |

These scores are projections of log₂-expression change onto unit-length RNA signatures. The co-primary directions shared 1,899 genes. The intervals describe uncertainty across trial participants with complete pairs and treat the reference signatures as fixed. The directions also disagreed in the 20 former smokers with complete pairs. Bronchial brushings sample the airway lining. The trial did not sample alveolar cells for this analysis or measure regeneration. The hydrocortisone prediction was scored as a comparator on budesonide-treated patients; DISARM had no hydrocortisone arm. [Participant changes](results/disarm/participant_changes.csv) · [All estimates and intervals](results/disarm/effects.csv)

In a separate randomized trial, 254 current smokers with COPD received inhaled budesonide or placebo for two to four years. Both groups lost lung density. The difference in the prespecified primary CT measure favored budesonide by 0.7 g/L per year (95% CI −0.1 to +1.5, p = 0.09). The percentage of low-density lung increased more slowly on a secondary CT measure (0.4 versus 1.1 percentage points per year, p = 0.02). Annual FEV1 loss was 54 versus 56 mL (p = 0.89), and gas-transfer decline was similar (p = 0.30). There may be a slowing effect worth distinguishing from structural recovery. Former smokers were excluded from this trial. [Randomized CT trial](https://doi.org/10.1080/15412550902772593)

Functional experiments also weigh against prioritizing budesonide for alveolar regrowth. In cultures exposed to cigarette-smoke extract, budesonide further reduced organoid number and size. Giving it to mice during smoke exposure increased airway organoid yield without improving alveolar organoid yield. Those budesonide experiments tested treatment during injury. Separately, cells taken from mice after four months of smoke exposure formed more alveolar organoids with misoprostol or iloprost, providing possible positive controls for a post-exposure experiment. A comparable human structural-repair trial of hydrocortisone was not identified in this search. [Organoid experiments, Fig. 4 and Fig. S1](https://doi.org/10.1126/sciadv.abj9949)

A decisive laboratory comparison would use alveolar cultures from former smokers with established emphysema, document a functional deficit before treatment, and compare each donor's matched cultures on budesonide, hydrocortisone and vehicle. Prespecify recovery of barrier function and surfactant secretion, track viable cell number, and assess whether a gain persists after withdrawal. Quantifying both improvement from the damaged baseline and improvement over vehicle distinguishes recovery from slower deterioration. Human alveolar cultures from COPD donor lungs already reproduce measurable structural and surfactant abnormalities. A patient-level repair claim would still require a randomized improvement in lung structure with corroborating function such as gas transfer. [Human alveolosphere model](https://doi.org/10.1186/s12931-026-03628-z)

## Original eight-drug CellGemma pilot

**The first CellGemma screen nominated zero of eight existing drugs for lung repair.** All 48 predictions pointed away from the non-COPD reference in the primary cohort. The same predictions gave positive average scores for every drug against two other AT2 cohorts. Changing the human reference changed the conclusion for every compound. This pilot supports retiring this ranking rule as a basis for selecting a treatment.

The primary contrast used **1,627 AT2 cells from 12 former smokers**, including eight donors with COPD and four without COPD. Each person received equal weight. All had quit smoking at least two months before surgery for lung cancer. The COPD group was older, with a median age of 72 years compared with 61.5 in controls. There were four eligible exposed controls, which limits adjustment for age, time since quitting, cumulative exposure, medications and other differences. The comparison describes RNA associated with COPD after smoking cessation. It cannot isolate damage caused by smoking or demonstrate what happens to a person over time. [Original study](https://doi.org/10.1165/rcmb.2021-0555OC) · [Donor inclusion](results/cohort.csv)

We ran Google's CellGemma-E4B on measured AT2 profiles from three additional emphysema donors using each drug's molecular structure and two sampling seeds. We used 4-bit NF4 inference and a common nominal 1 µM concentration. Each score is the cosine between the first 32 distinct predicted signed genes and the measured direction from COPD toward controls. Only 4 to 32 of those genes overlapped the eligible panel per prediction. These short lists represent a residual relative to the Tahoe drug-screen baseline. Quantitative AT2 drug effects, tolerated lung exposure and repair were unmeasured. [Model card](https://huggingface.co/google/cellgemma-e4b) · [Raw model outputs](results/cellgemma) · [All scores](results/drug_scores.csv)

![Drug RNA scores compared across three human AT2 cohorts](results/drug_scores.png)

The small blue points show the six individual primary scores per drug. The larger symbols show means. A positive value indicates alignment with the expression difference toward the control group. The independent Emphysema Cell Atlas included three diseased and three comparison donors. Its three diseased donors also provided the model inputs. The GSE136831 sensitivity check included 10 smoking-exposed COPD donors and seven controls aged at least 40, of whom six were recorded as nonsmokers and one lacked smoking information. Its smoking-exposed control group alone had only one donor with 20 or more usable AT2 cells. The protocol records why we changed primary cohorts before scoring. [Emphysema Cell Atlas](https://cellxgene.cziscience.com/collections/03cdc7f4-bd08-49d0-a395-4487c0e5a168) · [GSE136831 study](https://doi.org/10.1038/s41467-022-28062-9) · [Smoking metadata](https://pmc.ncbi.nlm.nih.gov/articles/PMC11368564/)

| Existing drug | Primary AT2 | Emphysema Cell Atlas | GSE136831 AT2 | Former-smoker whole lung, adjusted |
| --- | ---: | ---: | ---: | ---: |
| Tretinoin | −0.018 | +0.048 | +0.054 | −0.011 |
| Misoprostol | −0.021 | +0.063 | +0.067 | −0.005 |
| Pirfenidone | −0.042 | +0.021 | +0.053 | +0.004 |
| Metformin | −0.043 | +0.016 | +0.061 | −0.010 |
| Amlexanox | −0.047 | +0.005 | +0.059 | +0.019 |
| Iloprost | −0.049 | +0.037 | +0.073 | −0.009 |
| Roflumilast | −0.049 | +0.036 | +0.066 | +0.005 |
| Losartan | −0.065 | +0.014 | +0.065 | −0.004 |

For all eight drugs the primary mean stayed negative after dropping any one donor and after adjustment for age, sex and sample wave. The primary disease signature correlated negatively with the Emphysema Cell Atlas (Spearman −0.247 across 1,971 genes) and GSE136831 (−0.405 across 1,902). The correlation with adjusted whole-lung expression was +0.132 across 1,838 genes. The full 32-gene result held after a within-study median-ratio normalization. With only the first 16 genes and median-ratio normalization, one drug had a positive primary mean. The order of the eight drugs also varied between the two sampling seeds within each prompt donor (Spearman 0.33–0.43). Disease stage, tissue acquisition, cell-state composition and smoking histories differ across studies. The present data cannot disentangle their contributions. [Rankings and donor sensitivity](results/drug_ranking.csv) · [Signature comparisons](results/signature_agreement.csv) · [List-length and normalization check](results/sensitivity_positive_counts.csv)

## What the trained networks learned

The original COPD generator and critic were trained from scratch using ParticleGAN EMPF and whole-donor splits. This implementation gave each network the diagnosis, while the native EMPF penalty received only the real and generated cell coordinates. They learn distributions of eight principal-component coordinates from a 256-gene panel fitted within each training fold. The 300-update pilot's average held-out energy distance was 0.851 versus 0.879 for same-group cell resampling, 0.893 for pooled resampling and 0.929 for a mean-shift baseline. Lower is better. The generator beat same-group resampling in six of nine fold/seed fits. [Donor-level scores](results/generator_scores.csv) · [Splits](results/generator_splits.csv)

### Training duration in the original implementation

All **18 confirmation fits ran for 20,000 updates apiece**. Within each of the three outer folds, three fits reserved additional donors for duration selection and three used all outer-training donors. We evaluated nine checkpoints per validation fit. The earliest checkpoints within 1% of the best validation energy were **300, 2,000 and 1,000 updates** for folds 1, 2 and 3 respectively. The validation minimum in each fold came before the final two checkpoints. [Frozen stopping rule](protocols/pilot.md#training-duration-confirmation) · [Validation scores](results/duration/learning_curves.csv)

![Validation energy distance across nine checkpoints in three whole-donor splits](results/duration/learning_curves.png)

On the held-out primary donors, the selected models scored **0.841**. Continuing to 20,000 updates worsened the score to **0.882**. The stronger baseline, using every measured training cell and weighting donors equally, scored **0.847**. The selected models beat it in five of nine fold/seed comparisons. Swapping the COPD and control labels worsened the selected models' score to 1.099. These outer donors also appeared in the earlier pilot evaluation. [Held-out comparisons](results/duration/heldout_summary.csv)

For a separate test, we took the selected generators to **six donors and 3,662 AT2 cells in the Emphysema Cell Atlas**. Each training panel had 255 of 256 genes measured there. The selected generators scored **1.622**, compared with **1.589** for the donor-balanced baseline. Averaged over fits, the baseline performed better for all three emphysema donors and the generator performed better for all three controls. The small advantage within the training study did not transfer to the independent disease group. Measured donor RNA supplies the references used in the drug screen. [External donor results](results/duration/external_at2_scores.csv) · [Retained model weights](models/duration)

### ParticleGAN conditioning audit

The original project adapted the small ALZ paper-watch harness. Both networks read a stored diagnosis label. ParticleGAN 0.10.0 decides whether to use its conditional regularizer from the arguments supplied to the penalty. Our wrapper omitted the label at that call. Its checkpoint retained 64 shared prototypes, and the running conditional-energy statistic stayed at its initial 0.5. The production ALZ comparison explicitly passed context to the penalty. This was an integration error in the COPD project. [Original ALZ harness](https://github.com/difflabai/alz-perturb-gan/blob/03897c5c65910ffccef242faf45793b4872ad3a6/paper_watch/alztest/harness.py) · [ALZ production comparison](https://github.com/difflabai/alz-perturb-gan/blob/274c88b46cb6fe022ff7517eb17e942191f8a412/analysis/empf_comparison_20261117/README.txt) · [Released EMPF implementation](https://github.com/HyperGAN/ParticleGAN/blob/952c3b62ba434f7da194067923351ff5748ef8dd/particlegan/_empf/penalty.py#L530-L555) · [Prespecified comparisons](protocols/conditional.md)

The corrected implementation supplies a categorical diagnosis for each real and generated row. One arm used the same initialization and real batches as the original. The second also sampled fresh cells by drawing a training donor uniformly and then a cell uniformly within that donor. In the three outer folds, the frozen pools contained 304 of 1,362, 302 of 401 and 375 of 1,491 available training cells, respectively. All three arms used the compact 64-particle generator, eight PC coordinates, and the same training-only projection within each split. The production ALZ configuration uses 512 particles and donor-level expression profiles. The COPD experiment isolates conditioning and minibatch selection within its smaller architecture. [ALZ model configuration](https://github.com/difflabai/alz-perturb-gan/blob/274c88b46cb6fe022ff7517eb17e942191f8a412/configs/microglia_default.json)

The diagnosis is a group label. These data contain no within-person treatment trajectory.

The independent GSE171541 test used 3,007 author-annotated AT2 cells from two COPD donors and two controls, all recorded as smokers. The GEO count columns use barcodes, while the annotations use numeric cell indices. Using the manufacturer's original 96-position bead codebooks, we uniquely joined 65,978 of 66,610 labeled cells by donor and identifier. We excluded the 632 unmatched cells before applying eligibility. One donor contributed 2,600 cells and another contributed 76, so each donor was weighted equally within diagnosis. Duration and all three arms were fixed before scoring this cohort. [Source study](https://pubmed.ncbi.nlm.nih.gov/36539833/) · [Manufacturer's codebooks](https://bd-rhapsody-bioinfo-docs.genomics.bd.com/steps/steps_cell_label.html) · [Donor inclusion](results/conditional/GSE171541_donors.csv)

All **36 new fits** reached 20,000 updates. The fixed-pool arm selected 300, 12,000 and 1,000 updates. For the all-cell arm, fold 2 met the late-improvement criterion. Its three validation fits and three outer-training fits continued to 40,000. The final validation-selected durations were **300, 16,000 and 1,000**. The retained outer checkpoints recorded one penalty evaluation per optimizer update, an active conditional-energy calculation and zero pooled prototypes in every corrected fit. [Checkpoint audit](results/conditional/checkpoint_audit.csv) · [All-cell learning curves](results/conditional/native_all/learning_curves.png)

| Selected model or comparator | Held-out primary donors | Previously inspected atlas | New smoking-exposed cohort |
| --- | ---: | ---: | ---: |
| Original ParticleGAN | 0.8412 | 1.6220 | 3.1415 |
| Explicit diagnosis, original cells | 0.8490 | 1.6107 | 3.0940 |
| Explicit diagnosis, fresh draws from every training donor | **0.8232** | 1.5939 | 3.0603 |
| Donor-balanced empirical baseline | 0.8474 | **1.5885** | **3.0517** |

Scores are group-balanced energy distances. Lower is better within each cohort. Correcting the diagnosis path alone improved transfer to both external cohorts and slightly worsened the primary average. Giving the corrected model all training cells improved all three cohort averages relative to the original implementation. The all-cell model beat the baseline on all five external controls, while the baseline beat it on all five external COPD donors. In the new cohort, mean COPD energy was 2.387 for the corrected model and 2.258 for the baseline. [Comparisons](results/conditional/comparison.csv) · [Per-donor scores](results/conditional/donor_comparisons.csv)

![Energy distance relative to the empirical baseline by cohort and diagnosis](results/conditional/generalization.png)

Across eight paired draw seeds in the new cohort, the corrected all-cell model improved over the original in all eight. Its difference from the baseline ranged from −0.009 to +0.081 and averaged +0.013. It beat the baseline in three draws. With only four eligible people and opposing errors in cases and controls, empirical resampling remains the stronger comparator for the external COPD donors. Training and sampling now default to the corrected implementation. Ranking treatments requires measured perturbations and functional outcomes. [Draw sensitivity](results/conditional/draw_sensitivity.csv) · [Reproduce the comparison](REPRODUCE.md)

### Lung function

A separate network estimated FEV1 percent predicted from a whole-lung expression sample, age, sex and pack-years in **151 former smokers**. The cohort included 111 severe COPD cases and 40 controls with normal lung function. Five-fold out-of-sample mean absolute error was **20.89 percentage points** for the three-seed neural ensemble, 23.35 for ridge regression on the same inputs, 23.79 for clinical covariates alone and 28.24 for the training mean. Neural error was 15.17 in cases and 36.77 in controls. The 15 neural fits converged in 67–206 L-BFGS iterations. A tenfold-higher iteration cap and a tighter tolerance changed aggregate error from 20.894 to 20.896 points. A single person's future FEV1 decline or response to a drug falls outside what these data measure. [Source cohort](https://pubmed.ncbi.nlm.nih.gov/28287180/) · [Held-out estimates](results/fev1_predictions.csv) · [Optimizer checks](results/fev1_convergence.csv)

## Which existing drugs have human evidence?

**Metformin is the strongest lead in this eight-drug panel for slowing structural emphysema progression.** In the COPDGene observational study, 115 of 1,687 participants with five-year follow-up used metformin at baseline. Both groups lost lung tissue. The adjusted increase in the percentage of lung affected by emphysema on CT was 0.92 percentage points smaller among metformin users (95% CI 0.14–1.70 points smaller). The difference in FEV1 decline was statistically inconclusive. Users differed from nonusers in smoking status, baseline emphysema and other characteristics. This comparison supports testing a protective effect. It cannot establish a reason to prescribe metformin for emphysema or show that it repairs existing damage. The 36-month randomized phase III AMICO trial is testing lung-function decline and CT emphysema progression. [COPDGene study](https://pmc.ncbi.nlm.nih.gov/articles/PMC8521702/) · [AMICO trial design](https://pubmed.ncbi.nlm.nih.gov/42980248/) · [Trial registration](https://clinicaltrials.gov/study/NCT06999343)

**Roflumilast has an established clinical use for reducing flare-ups.** In two pooled one-year randomized trials in people with severe airflow obstruction, chronic bronchitic symptoms and previous exacerbations, moderate or severe flare-ups averaged 1.14 per patient-year with roflumilast and 1.37 with placebo. The RNA screen tested a different endpoint. For persistent breathlessness, long-acting bronchodilator inhalers such as tiotropium/olodaterol have human evidence for symptom relief. [Roflumilast trials](https://pubmed.ncbi.nlm.nih.gov/19716960/) · [Tiotropium/olodaterol study](https://pubmed.ncbi.nlm.nih.gov/32928003/) · [GOLD clinical guidance](https://goldcopd.org/2027-gold-report-and-pocket-guide/)

## Which compounds still merit a functional comparison?

**Iloprost and misoprostol have the closest published evidence for a post-exposure laboratory test.** In one experiment, researchers isolated epithelial progenitor cells from mice after four months of smoke exposure. Adding either compound to the cultures increased the number of alveolar organoids. Misoprostol also increased the number expressing surfactant protein C. A separate arm gave the drugs during smoke exposure and found that both preserved organoid-forming capacity. These are measurements of cell function. Whether either drug can restore gas exchange in an already damaged lung remains open. We retained iloprost as the prespecified comparator and misoprostol as its paired comparison. Amlexanox also promoted organoid formation and improved lung structure and function when given preventively in a mouse elastase model. [Prostaglandin study](https://pmc.ncbi.nlm.nih.gov/articles/PMC8942365/) · [Amlexanox study](https://pmc.ncbi.nlm.nih.gov/articles/PMC8965750/)

We checked the model against actual drug measurements from the prostaglandin study. Six mice received iloprost during smoke exposure and six received misoprostol. We compared the measured epithelial RNA difference between the drugs with the difference in their predicted signed gene lists. Across 12,855 mapped genes, 61 had a nonzero predicted difference. The cosine was **0.0088**. Of 924 allocations of the 12 treated samples, 69.0% gave at least as large an absolute cosine. One gene, *Spag6*, had conflicting counts for the same reference animals in the two source tables and was excluded. This exploratory two-drug, cross-species comparison provides little support for choosing between the drugs on this model output. [Measured-response check](results/mouse_drug_check.json) · [Source data](https://pmc.ncbi.nlm.nih.gov/articles/PMC8942365/)

Human evidence constrains that choice. In a placebo-controlled crossover trial of 16 people with COPD-associated pulmonary hypertension, acute iloprost failed to improve six-minute walking distance and worsened resting oxygen saturation. A separate 24-person COPD trial found no improvement in maximal exercise time. The product information reports peak serum concentrations of about 100–200 pg/mL after inhalation and a risk of bronchospasm. Active concentration at the AT2 cells remains unknown. Misoprostol is rapidly converted to the active acid, while the screen used the parent structure. Losartan failed to slow CT emphysema progression in the LEEP trial, and the FORTE retinoid trial found no overall improvement in lung function, CT density or quality of life at six months. [Iloprost trial in COPD with pulmonary hypertension](https://pubmed.ncbi.nlm.nih.gov/23300624/) · [Exercise trial](https://pubmed.ncbi.nlm.nih.gov/33721696/) · [Iloprost product information](https://www.ema.europa.eu/en/documents/product-information/ventavis-epar-product-information_en.pdf) · [Misoprostol label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=4ab12da7-5731-4e06-bf1c-bc3f2e711f12) · [LEEP](https://pmc.ncbi.nlm.nih.gov/articles/PMC9799269/) · [FORTE](https://pubmed.ncbi.nlm.nih.gov/17099008/)

The next decision is whether any compound produces recovery after a measured deficit in human COPD-derived epithelium. A blinded comparison should measure AT2 progenitor function before treatment, follow organoid formation and AT2-to-AT1 differentiation against vehicle, and assess epithelial barrier function, viability and free active exposure. A change in RNA or organoid count alone cannot establish recovered gas exchange. Evidence in people would require lung function, gas transfer, symptoms or daily activity alongside harms.
