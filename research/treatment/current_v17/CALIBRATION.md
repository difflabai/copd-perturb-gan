# Did training on real drug measurements improve the shortlist?

**The lab could tell the drugs apart much better than our model.** Repeat airway measurements got 91% of pairs right. With examples from the other series, ParticleGAN, CellGemma and chemistry got 47%. Chemistry alone got 54% and found five RNA signals in ten picks. Our model found four. Belinostat still needs a second level and a test of airway function.

![The combined model picked four passes in ten, chemistry five. A repeat could match 91% of drug pairs to RNA readings. The combined model matched 47%.](../../../docs/calibration.svg)

## What is worth following up?

**Belinostat still has the most specific unanswered airway question.** At 0.1 µM its two RNA readings pointed away from the smoking-matched COPD pattern. This held up across the [earlier checks](CONTROLS.md), but one score was barely positive (+0.00171). The combined model ranked it **41st of 48**. A rule that predicted the same thing for everyone happened to select it by identifier. The [two-level rule](BRONCHIAL_PLAN.md) still lacks another concentration and evidence of better mucus transport or barrier function without cell loss at a tolerable airway exposure.

Our four passes were panobinostat, GW-843682X, resveratrol and I-BET 762. None survived all the processing and smoking checks. For example, resveratrol at 3 µM passed with the measured direction, then missed in one repeat with the ParticleGAN direction.

**What about the list that found seven?** When we fitted CellGemma using the generated lung pattern alone as its starting point, it found 7 passes in 10. We saw that result after comparing many lists. Drug matching was only 47.1% and a constant prediction found six by tie breaking. Two picks survived the stricter stability checks.

* **Apilimod at 1 µM.** The [ALS trial](https://doi.org/10.1093/brain/awae109) reported mean plasma apilimod of 283 ng/mL (SD 135) in the early group at week 12, 60 ± 30 minutes after administration. Using [418.5 g/mol](https://pubchem.ncbi.nlm.nih.gov/compound/Apilimod) and over 99% binding gives an estimated free mean under 0.0068 µM. The nominal test level exceeds that estimate by over 140 times. This sample cannot establish the peak or exposure in the lung. Two separate imaging wells at 1.11 µM had a median count of 53% of background.
* **Bardoxolone at 0.3 µM.** The structure is the acid CDDO. Keep evidence for its methyl ester separate. A [cystic fibrosis model](https://pmc.ncbi.nlm.nih.gov/articles/PMC2777499/) gives a reason to check a response to oxidative stress. The [human phase I study](https://pmc.ncbi.nlm.nih.gov/articles/PMC4490274/) stopped after clotting events in four of seven people with advanced cancer. The cause was uncertain. We lack a usable airway safety margin or evidence that this would improve breathing.

These are reasons to check the existing signals before spending a scarce patient sample. Neither changes the [comparison of available treatments](COMPARATORS.md).

## Can a model learn to recognize a drug?

We asked two different questions. If we can follow up only ten choices, how many pass the RNA test? And if someone removes the labels on two measurements, can we match each to the right drug? A real repeat can answer the second question, but it already uses a lab result. Guessing gets 50% right.

We used [GSE306429](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE306429), the [airway series](CONTROLS.md) with 67 distinct parent structures in 72 drug, concentration and series combinations. Both bronchial readings had to point away from the smoking-matched COPD pattern. Different series or amounts for the same drug count as separate tests. Our ten picks covered ten parents. Two tests had no eligible partner at the same concentration. The repeat check compares one lab reading with the other.

| Method | RNA passes in ten | Correct matches |
| --- | ---: | ---: |
| Chemistry + both networks | 4 | 46.9% |
| Chemistry alone | 5 | 54.3% |
| Chemistry + CellGemma on assay controls | 4 | 54.2% |
| Use measured tissue in place of ParticleGAN | 3 | 50.1% |
| Use compressed tissue in place of ParticleGAN | 4 | 48.1% |
| Both networks with assay controls, no fitting | 4 | 46.7% |
| Both networks without assay controls or fitting | 3 | 49.3% |
| Three chemically similar drugs | 5 | 50.0% |
| A second measurement | — | 90.6% |

We matched 241 pairs from different chemical families in the same block at the same concentration. The same drug appears in many pairs. We weighted the two blocks equally. The combined model scored **54.2% and 39.5%** in the two blocks. Its difference from chemistry was −7.4 percentage points (95% interval −21.2 to +6.2).

| Training families used | Combined passes | Chemistry passes | Combined matching | Chemistry matching |
| --- | ---: | ---: | ---: | ---: |
| Quarter | 3 | 5 | 56.6% | 70.0% |
| Half | 3 | 4 | 50.4% | 58.4% |
| All | 4 | 5 | 46.9% | 54.3% |

The model and chemistry shared **7 of ten** choices. On the rest, our model found 1 pass and chemistry found 2. The difference in passes per ten was −1 (95% interval −4.2 to +2.0). The [decision rule](CALIBRATION_PLAN.md) required at least two extra passes with support across blocks and alternative inputs. Neither test met its rule. Intervals use 10,000 random weightings of whole chemical families on fixed lists and predictions. They omit uncertainty from fitting, donor choice and other studies.

## What changed and what stayed fixed?

Following [Google’s caution about using one readout across experiments](https://huggingface.co/google/cellgemma-e4b/blob/6212145e0131d3744171739ea5232afc6aaa7c76/README.md#5-choosing-an-expressiondecoder), we learned a small mapping from the existing drug predictions to measured changes across 6,934 genes. [ParticleGAN 0.19.0](LABELS.md) supplied the starting tissue pattern alongside untreated cells from the assay. We subtracted CellGemma’s blank prediction from each drug prediction. The main method gave equal weight to chemical similarity and similarity of those predictions. We fitted a separate ridge regression with the same penalty each time. Both networks stayed fixed.

| Test block | Rows to predict | Training rows in the other block | Training families |
| --- | ---: | ---: | ---: |
| ILD1 | 48 | 20 | 19 |
| ILD2 | 24 | 45 | 45 |

We removed training families related to any test drug, learned on the remaining examples and reversed the roles of the two blocks. We chose five in each. These were known experiments. We [recorded the rules](https://github.com/difflabai/copd-perturb-gan/commit/fe53ca935e1495fdc50e6e63ed56bedb9de11811) before fitting, then published [all lists](https://github.com/difflabai/copd-perturb-gan/tree/af5ba97d3e5db3e962b1fa823abadb08333d1fa1/research/treatment/current_v17/calibration) before scoring them. Any overlap with the networks’ original training data is unknown.

**Separate growth check.** In the [A549 imaging study](https://pmc.ncbi.nlm.nih.gov/articles/PMC10246468/) we matched 19 of 72 tests by full parent structure and nearby level, with at least two image wells. **11** had median counts below 80% of background at 48 hours. We checked [material identifiers](../image_counts/PLAN.md) and used the nearest amount between 0.8 and 1.25 times the test level. Counts in a lung cancer line can reflect slower growth or cell loss. They cannot establish safety or toxicity in the target cells. Missing matches give no reassurance.

## Reproduce the comparison

21 December 2026 · [Plan](CALIBRATION_PLAN.md) · [Split membership](calibration/splits.csv) · [Inputs and structures](calibration/roster.csv) · [All picks](calibration/picks.csv.gz) · [Checks by drug](calibration/labels.csv) · [Results](calibration/summary.csv) · [Matching](calibration/recognition.csv) · [Paired changes](calibration/paired.csv) · [Image levels](calibration/image_matches.csv) · [Decision](calibration/decision.json)

Use the [project packages](../requirements.txt) and the [airway setup](CONTROLS.md) with H set to the archived pseudobulk H5AD. From this directory, with the original three checkouts available and LUNG, BONE and NEURON pointing at their roots, run

```sh
export PYTHONPATH=..:../trial_effects
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
python -Bu calibration_fit.py "$H" --check
python -Bu calibration_eval.py "$H" --check
python -B calibration_images.py --check
python -B -W ignore::DeprecationWarning -m unittest test_calibration test_calibration_eval
```

The replay reads the frozen model predictions on CPU. See [numerical checks](calibration/hashes.csv), [model file hashes](calibration/lock.json) and [grading file hashes](calibration/evaluation.json).
