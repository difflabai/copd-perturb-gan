# Can we tell which drugs will slow airway cell growth?

**No. ParticleGAN missed all 35 warnings in its 20 choices.** A simple measure of how much cells changed shape found two. A random list would average one. We would keep a direct growth measurement for every compound.

![Airway growth. ParticleGAN found zero warnings in 20 checks, the best starting rule one, regression one, the equal average one and magnitude of image change two.](../../../docs/cell-warnings.svg)

We asked a different question from our [search for improved airway growth](../wider_tests/README.md). We wanted to catch an unusually **low** reading in either of two donors. The cutoff was a growth Z score below −1.96 after four days at 5 µM. A low signal could reflect slower division or fewer surviving cells. This screen cannot tell us about mucus clearance, airway repair or breathing.

**Abacavir illustrates the risk of excluding a predicted problem.** ParticleGAN put it first in one group for concern. It actually showed higher growth in both donors, and the signal repeated. The earlier [identity and exposure review](../wider_tests/README.md) describes why that result still cannot support treatment.

**What to do next.** The study needs an independent airway readout at a credible free exposure, with cell number, mucus clearance and barrier function measured together. Keep the [barrier comparison](../basal/function/README.md) as a research control.

[All 20 choices for each rule](warnings/choices.csv) · [All compounds and readings](warnings/outcomes.csv) · [Original screen](../wider_tests/README.md) · [Airway screen](https://doi.org/10.1242/jcs.263487)

## What did the extra data buy?

We started with **691 compounds from 365 chemical families**. The images added a measurement for **17** compounds with no close RNA measurement. Requiring all three kinds of measurements would leave only **191**. We kept every compound and recorded each gap. A blank tells us that an input is missing.

| Information from a separate experiment | Compounds | With a warning in our test |
|---|---:|---:|
| RNA within a factor of two of the reference level | 588 | 27 |
| Cell images from JUMP | 366 | 17 |
| A549 counts at two levels | 278 | 21 |
| All three | 191 | 13 |
| At least one | 605 | 28 |
| None | 86 | 7 |

Only full recorded structure matches count. Another 172 records had a unique match on how the atoms connect, but we could not verify the full structure match for JUMP. The same 3D structure, formulation and exposure in two experiments are never guaranteed. [Check each match](warnings/inputs/coverage.csv) · [Count the gaps](warnings/coverage.csv)

## What did ParticleGAN add?

We let [ParticleGAN 0.19.0](https://github.com/HyperGAN/ParticleGAN/releases/tag/v0.19.0) propose combinations of 16 scores. They came from chemistry, measured RNA, cell images and [Google’s CellGemma with four different starting profiles](CONTEXT.md). ParticleGAN supplied one of those profiles as well. We kept related compounds together, taught the model with three groups, and asked it to choose five tests in a fourth, unseen group. Each of four groups took its turn. We were looking for **warnings**, so finding more is better. In the shared [score table](../../rounds/2026-12-20-cell-warnings/round.json), “pass” means the model caught a warning.

**Found** counts warnings in 20 choices. **Missed** counts warnings outside those choices. **Ordered correctly** asks how often a warning ranked above a clear reading for a drug from a different family in the same group. A coin flip averages 50%. The 95% ranges come from resampling entire chemical families. They describe a fixed set of predictions in this screen.

| Method | Found | Missed | Ordered correctly | 95% range |
|---|---:|---:|---:|---:|
| ParticleGAN, combined | 0 | 35 | 42.2% | 34.1%–51.4% |
| ParticleGAN, run 1 | 0 | 35 | 47.0% | 38.6%–55.8% |
| ParticleGAN, run 2 | 0 | 35 | 42.4% | 33.0%–52.9% |
| Best starting rule | 1 | 34 | 43.1% | 33.0%–54.0% |
| Average of 24 examples | 2 | 33 | 48.4% | 37.7%–58.8% |
| 24 more random rules | 0 | 35 | 48.6% | 38.8%–58.5% |
| 24 small variations | 0 | 35 | 45.9% | 35.8%–55.6% |
| Regression | 1 | 34 | 39.1% | 29.8%–49.9% |
| Average of 16 inputs | 1 | 34 | 49.9% | 40.7%–59.0% |
| Average of lab inputs | 2 | 33 | 47.8% | 35.6%–60.5% |
| Regression on lab and chemistry | 1 | 34 | 47.5% | 38.2%–57.6% |
| Image shift | 2 | 33 | 54.0% | 42.5%–65.1% |
| Availability alone | 1 | 34 | 58.6% | 49.2%–66.5% |
| Shuffled training labels | 1 | 34 | 48.4% | 38.3%–58.2% |

Image shift measures the size of the change in a 737-feature cell image profile. It records no direction of benefit. The starting rule was the best of 64 random candidates in training. We kept 24 examples, trained for 1,200 updates per run and selected among 24 new proposals using training scores only. The main rule combines the two selected sets of weights. All 24 fits finished across two seeds, four groups and three sizes.

* **27 of the 35** compounds had low growth in both donors. The 20 checks picked by ParticleGAN missed all 27. Even widening the definition to a low reading below −1 in either donor gave zero in 20.
* A method that knew only **which measurements were available** got 58.6% of comparisons right, with a 95% interval of 49.2–66.5%. That was the highest point estimate. Gaps in the databases may themselves be informative. No method found more than two warnings in 20 checks.
* Removing the eight CellGemma inputs after selecting the weights left five of the same 20 choices and found one warning. Neither result supports skipping the assay.

**How much did training size matter?** With a quarter, half and all of the available training families, the combined score ordered 44.9%, 45.3% and 42.2% of pairs correctly, respectively. Giving each family equal weight within each class produced 43.3% with all the training families. Leaving the biggest family out of scoring gave 43.6%.

These are known historical outcomes. We compared 5,443 pairs, with many uses of each compound. Only 32 families had warnings. This cannot establish performance in a new lab. Late checks on [different definitions](warnings/sensitivity.csv) and [removing inputs after fitting](warnings/removed.csv) are exploratory. Here earlier target means higher growth in both donors, and later means growth on repurchase.

[All 33 methods and paired differences](warnings/summary.csv) · [Each held group](warnings/folds.csv) · [Predictions](warnings/predictions.csv.gz) · [Weights](warnings/weights.csv) · [All fits](warnings/fits) · [Alternative readings](warnings/alternate_calls.csv)

## Reproduce the comparison

[First plan](https://github.com/difflabai/copd-perturb-gan/commit/ca43167c362d18481c5860ebf7ba622cc63e4c33) · [Four-group amendment and inputs](https://github.com/difflabai/copd-perturb-gan/commit/34a51fca54886450442b40cdd708a2138d6d3eed) · [Predictions frozen before scoring](https://github.com/difflabai/copd-perturb-gan/commit/1571e2fef7f1445adb8f81b22ac8923abb247686) · [Complete plan](WARNING_PLAN.md)

The five-group split put 345 neuron compounds from one family in an otherwise empty group. We changed to four before fitting in any disease. Each training row gets its base predictions from other training groups. For a second stage, we convert these out-of-group scores to ranks using the training distribution. A missing score gets the midpoint. The model cannot use an outcome from a held family. The public source files and upstream normalization can share lab batches. Scores measure transfer across drug families in these experiments.

Use Python 3.11, the [treatment requirements](../requirements.txt) and the [COPD source tree](https://github.com/difflabai/copd-perturb-gan/tree/ebc8219e0aaecc598ec771888647b91d9ce4accb/research/treatment) for the common proposal and chemistry code. Set LUNG to the absolute path of that repository. Run in this directory with assertions enabled.

```sh
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
python -B warning_fit.py --check
python -B warning_eval.py --check
python -B warning_sensitivity.py --check
python -B warning_chart.py --check
python -B -m unittest test_warning_model test_warning_scores
```

For fresh optimization, use `python -B warning_fit.py --check --refit`. To re-extract the images, set IM to the [A549 archive directory](../image_counts/REPLAY.md) including the original archive and JUMP to the directory with the three [JUMP inputs](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/morphology/INPUTS.md). Run `python -B warning_sources.py "$JUMP" --check`. [JUMP Cell Painting](https://broadinstitute.github.io/jump_hub/howto/notebooks/11_retrieve_profiles.html) supplied the profiles. [LINCS Cell Painting](https://github.com/broadinstitute/lincs-cell-painting) supplied the counts. The committed derived data suffice for fitting and evaluation.
