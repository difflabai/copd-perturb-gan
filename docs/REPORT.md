# Screening 355 marketed drugs for smoking-related COPD

Differential AI Lab · Research report · 3 December 2026 · [Treatment research](index.html)

**One peptide antibiotic, daptomycin, produced a small, repeatable RNA signal in our model of cells from damaged air sacs. No over-the-counter ingredient passed the same checks twice.** Even the highest RNA score in the screen was common when we shuffled donor diagnoses. The study identifies a prediction that can be tested. It gives no evidence that a drug restored lung tissue or improved breathing. [Ranked results](https://github.com/difflabai/copd-perturb-gan/blob/v0.1.0/results/expanded/screen_ranks.csv) · [Model release](https://github.com/difflabai/copd-perturb-gan/releases/tag/v0.1.0)

## What the models saw

We asked whether an existing drug could shift alveolar type II cells, which maintain the lining of the air sacs, toward the RNA profile of smoking-exposed people without COPD. We selected 249 prescription nonpeptides, 63 OTC-listed nonpeptides and 43 peptides or peptide-derived drugs from US marketed products. Disease indications and prior treatment studies did not determine the ranking. Availability was specific to formulation and route. For example, budesonide's OTC listing was for a nasal product. [Drug identities and routes](https://github.com/difflabai/copd-perturb-gan/blob/v0.1.0/data/expanded_compounds.csv) · [Selection protocol](https://github.com/difflabai/copd-perturb-gan/blob/v0.1.0/protocols/expanded.md)

Google CellGemma predicted a response to every chemical structure in cells from each of three emphysema donors, yielding 1,065 initial profiles. We scored the direction of gene-expression change against two human COPD comparisons. The first included eight cases and four controls, all former smokers. The second included two cases and two controls with smoking exposure. Each drug's rank used its weaker score across those two cohorts. Every predicted response also went through nine diagnosis-conditioned ParticleGAN models and 15 lung-function networks. We compared the ParticleGAN results with a simple estimate from the measured cells, giving each donor equal weight. [Model card](https://github.com/difflabai/copd-perturb-gan/blob/v0.1.0/MODEL_CARD.md) · [Donor-level results](https://github.com/difflabai/copd-perturb-gan/blob/v0.1.0/results/expanded/screen_donors.csv)

## Which signals survived a second run?

Eleven drugs scored positively in both human cohorts. Four also passed the donor-consistency, ParticleGAN and measured-cell reference checks. We repeated 16 drugs selected under the original protocol and added two after seeing the rankings so that all four initial hits received a fresh run. Both runs used the same three donors. Positive values below indicate that the predicted RNA shift pointed toward the smoking controls. Their size has no clinical unit. [Prespecified repeats](https://github.com/difflabai/copd-perturb-gan/blob/v0.1.0/results/expanded/repeat_decisions.csv) · [Two additional repeats](https://github.com/difflabai/copd-perturb-gan/blob/v0.1.0/results/expanded/gate_repeat_decisions.csv)

| Candidate | Initial → repeat, weaker cohort | What happened |
| --- | --- | --- |
| Daptomycin | +0.0140 → +0.0030 | Passed the RNA and generator checks twice. Neither lung cell line had a matched measured response. |
| Levocetirizine, oral OTC | +0.0007 → −0.0218 | The signal changed sign in the primary cohort. |
| Nadolol | +0.0110 → −0.0266 | The primary cohort and ParticleGAN changed direction. |
| Difluprednate | +0.0093 → +0.0054 | Both ParticleGAN and the measured-cell reference changed direction. |
| Sildenafil, first by RNA rank | +0.0342 → +0.0284 | ParticleGAN disagreed on both runs. |

![Initial and repeat RNA scores of the leading three compounds in each drug group](replication.png)

## How much confidence does the screen warrant?

In **618 of 1,350** assignments of shuffled donor labels, at least one of the 355 drugs scored as highly as the observed winner (familywise p = 0.458). The 16 prespecified repeats preserved much of the original ordering (Spearman ρ = 0.91), while agreement with measured responses in two lung cancer cell lines was weak (ρ = 0.12–0.21). Only 67 drugs had matching experiments in either line. In an independent check against airway RNA changes in 36 paired participants from a randomized trial, the model ranked the drug actually given, budesonide, **37th of 355** (95% participant-bootstrap rank interval 5–133). [Permutation analysis](https://github.com/difflabai/copd-perturb-gan/blob/v0.1.0/results/expanded/label_permutation.csv) · [Measured-response comparisons](https://github.com/difflabai/copd-perturb-gan/blob/v0.1.0/results/expanded/calibration.csv) · [Randomized trial check](https://github.com/difflabai/copd-perturb-gan/blob/v0.1.0/results/expanded/disarm_identity.json)

The lung-function networks estimated FEV1, the volume a person can forcibly exhale in one second. For 318 of 355 drugs, none of the short predicted gene lists overlapped the networks' selected features, so their sensitivity was exactly zero. Those scores cannot resolve whether a drug changes breathing capacity. In ParticleGAN's external validation, simply resampling measured cells performed better on every external COPD donor. [Lung-function scores](https://github.com/difflabai/copd-perturb-gan/blob/v0.1.0/results/expanded/screen_fev1_folds.csv.gz) · [External donor comparisons](https://github.com/difflabai/copd-perturb-gan/blob/v0.1.0/results/conditional/donor_comparisons.csv)

## What the peptide result means

Daptomycin is an intravenous lipopeptide antibiotic. Lung surfactant inhibits its antibacterial activity in vitro, an example of why a nominal concentration in a model tells us little about drug activity in an air sac. Liraglutide, semaglutide and tirzepatide scored negative in their weaker cohort in both runs. Applying CellGemma's chemical-structure prompt to large peptides extends beyond its small-molecule benchmarks. To assess a repair claim, the next observation would be recovery from a measured deficit in human COPD alveolar cells at an achievable exposure, compared with matched untreated cells. [Surfactant experiment](https://pubmed.ncbi.nlm.nih.gov/15898002/) · [Google CellGemma model card](https://huggingface.co/google/cellgemma-e4b) · [Full research record](https://github.com/difflabai/copd-perturb-gan/blob/v0.1.0/README.md)

[Download models and checksums](https://github.com/difflabai/copd-perturb-gan/releases/tag/v0.1.0) · [Reproduce the analysis](https://github.com/difflabai/copd-perturb-gan/blob/v0.1.0/REPRODUCE.md) · [GitHub repository](https://github.com/difflabai/copd-perturb-gan)
