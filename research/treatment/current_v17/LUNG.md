# A gene score tracked lung function. It didn’t pick better drugs.

**Keep the score for studying lung function. Leave the drug shortlist alone.** We trained on lung tissue from former smokers. In another study, people with COPD who scored higher tended to blow out less air in one second. A simple average worked about as well as ParticleGAN. When we tried to pick treatments, the extra modeling bought us no extra favorable trial results.

![Of four medicines, two had a favorable result, one did not and one was unresolved. The model with CellGemma and the average with CellGemma picked the same four.](lung/trials.svg)

## Did we choose anything worth trying?

We checked whether our predictions would have picked medicines with a favorable result on a [specific trial measure](../trial_effects/SCORING.md). The trial results were already public and we knew them from earlier work. This tests a shortcut. It cannot tell anyone which medicine to take. A miss on one comparison says little about the drug's other uses.

* **With Google's CellGemma**, the new model and the lung average picked exactly the same four of 14 molecules. The selected comparison favored indacaterol and ensifentrine. AZD1981 missed. For budesonide the selected outcome remained unresolved. There were eight favorable results among the 14, so two in four is close to what we would expect by chance. Three rules using structure or known targets found four in four. These comparisons include drugs developed for the same targets.
* **Using the target genes alone**, the new model found one favorable comparison among five picks from 21 programs. The uncompressed lung measurements found three. A count of drugs already tied to each target found four plus one unresolved. The 14 molecules come from the same set of 21 programs. We cannot add the two counts.

[All trial choices and results](lung/results/trial_choices.csv) · [All ranking comparisons](lung/results/trial_gains.csv) · [Tie and omission checks](lung/results/trial_checks.csv) · [Each CellGemma run](lung/results/trial_seeds.csv) · [Clinical endpoint records](../trial_effects/adjudicated.csv)

## What held up in other people?

We had only four people for the previous [alveolar cell check](LABELS.md). For a different test, we used **whole lung**, mixing several cell types. We trained on [151 former smokers](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE76925) including 111 with severe COPD. We held out whole people. We then tested [another study](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE47460) on two different measuring platforms. It included 254 people labeled as having smoked, after excluding those labeled current smokers. Their time since quitting and lifetime exposure were unavailable. The two platforms are parts of one study.

For each person, we asked how far their gene activity lay along the difference between the groups with and without COPD. We compared that score with **lower FEV1**, the percentage of expected air volume a person can force out in one second. We used only people with COPD for the comparison below and adjusted for age and sex. A positive number means that a higher score tended to go with worse function at the same time.

| Where we checked | People with COPD and a reading | ParticleGAN | Average on the same inputs |
|---|---:|---:|---:|
| Larger platform | 123 | 0.40 (0.23 to 0.56) | 0.40 (0.23 to 0.56) |
| Smaller platform | 66 | 0.36 (0.10 to 0.57) | 0.36 (0.09 to 0.57) |
| Larger, severe cases only | 47 | 0.32 (0.02 to 0.55) | 0.35 (0.05 to 0.57) |
| Smaller, severe cases only | 33 | 0.00 (−0.42 to 0.37) | −0.02 (−0.45 to 0.35) |

These are rank correlations with 95% intervals from resampling people 2,000 times within diagnosis, keeping the trained models fixed. Two people lacked lung function readings. Within the training study the held-out association was weak (0.07 after also adjusting for pack-years). Restricting the range of severity made the result less consistent. FEV1 helps define COPD severity. Tissue mix, surgery and smoking history can affect the result. **We didn’t predict future decline, a response to treatment or repair.**

[Study counts and smoking history](lung/groups.csv) · [All breathing checks](lung/results/clinical.csv) · [Study design](LUNG_PLAN.md)

## Why the model still missed

The general gene pattern repeated, but the size was wrong. The direction agreement for the primary model was 0.58 and 0.58 across the two platforms, where 1 means perfect agreement. The corresponding averages reached 0.62 and 0.59. On both platforms, assuming **no difference** between groups gave a smaller error for the 13 measured drug targets than any model. Eight of the 21 distinct target genes were missing from the common panel.

| Prediction | Held-out people | Larger platform | Smaller platform |
|---|---:|---:|---:|
| No group difference | 1.224 | **0.602** | 1.084 |
| Measured in eight dimensions | **0.880** | 1.018 | 1.068 |
| ParticleGAN 21, shared | 0.914 | 1.044 | 1.085 |
| ParticleGAN 17, shared | 0.987 | 1.013 | 1.077 |
| ParticleGAN 21, separate | 0.929 | 1.060 | 1.104 |
| ParticleGAN 17, separate | 0.929 | 1.051 | **1.033** |

Lower is better. Values are errors in the estimated difference between groups in the eight coordinates learned from training people. We compared both that error and the fit of each group’s distribution. **No method passed all the checks.** Before using this signal to choose a drug, it needs to distinguish a useful change in airway function from a shift in the mixture of cells or smoking exposure.

[Individual checkpoints](lung/results/checkpoints.csv) · [All average errors](lung/results/summary.csv) · [Paired differences](lung/results/contrasts.csv) · [Model decisions](lung/results/decision.csv) · [Drug decisions](lung/results/trial_decision.csv)

## Reproduce this check

[Design](https://github.com/difflabai/copd-perturb-gan/commit/e3e516c8a76f6ff927efad7e086fc37ccbc3ce54) · [24 model fits](https://github.com/difflabai/copd-perturb-gan/commit/3e6ddf00df6671e0f02272df0ab5580b051c8563) · [Frozen drug lists](https://github.com/difflabai/copd-perturb-gan/commit/d87feba8348aa70509ec376747385c415c8ec55a)

ParticleGAN 0.19.0, Unified v21 and v17, [same architecture and update budget](LABEL_PLAN.md). Both training groups use the corrected per-draw labels in the shared models. For the comparison we trained one model per group. We learned all features inside the training folds. We used 12,209 common genes, each ranked within person. Drug scores use mean training predictions across seeds and folds. In the CellGemma comparison we decoded the archived outputs for the measured airway prompts at a nominal 1 µM, subtracted the average of the two blanks and compared against the opposite whole-lung change on 10,465 shared genes. All 42 drug responses reached the 1,024-token cap. These are predictions, with no measurement of active exposure or toxicity. The original clinical comparisons and exposure notes remain [here](../trial_effects/populations.csv).

Use the [recorded environment](RELEASE.md) plus the [CellGemma dependencies](../trial_effects/REPLAY.md). Keep the six [input files](lung_sources.csv) in an external folder named by `INPUT`, and the saved Google snapshot ending in `6212145e0131d3744171739ea5232afc6aaa7c76` in `GEMMA`. Use the file names in the manifest. From this directory run the following. No individual expression or clinical rows need to be shared.

```sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=""
export LUNG="$(git rev-parse --show-toplevel)" PYTHONPATH="..:../trial_effects" TRIALS="$INPUT"
cache="$(mktemp -d)"
python -B lung_data.py "$INPUT" "$INPUT" "$cache" --check
python -B lung_fit.py --lock --check
python -B lung_score.py "$cache" --check
python -B lung_drugs.py "$cache" "$GEMMA" --check
python -B lung_trials.py --check
python -B -m unittest test_lung
```

For a full training replay use `python -B lung_fit.py --train "$cache" --check`. The tests verify that changing a held person's genes cannot change the projection. The locks check the model outputs, input files, prompts, decoder results and exact shortlists.
