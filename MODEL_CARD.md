# Smoking-related COPD research models

The [current AT2 fit and donor comparisons](research/alveolar_donor_transfer/README.md) use ParticleGAN 0.16.2 and the shared ALZ Unified v17 settings. The release below documents the archived EMPF checkpoints.

**Release v0.1.0 · Differential AI Lab · 3 December 2026**

The release contains two sets of locally trained networks. The ParticleGAN models sample gene-expression profiles from alveolar type II (AT2) cells conditional on COPD or smoking-control status. The FEV1 networks estimate lung function from a whole-lung expression sample and clinical covariates. The drug screen used Google's frozen CellGemma-E4B to predict each drug's RNA response. Its original weights are available from Google. [Research report](https://difflabai.github.io/copd-perturb-gan/) · [Google model and license](https://huggingface.co/google/cellgemma-e4b/tree/6212145e0131d3744171739ea5232afc6aaa7c76)

| Included in the checkpoint download | Inputs and outputs | Training and validation |
| --- | --- | --- |
| 9 diagnosis-conditioned ParticleGAN checkpoints and 3 fitted projections | COPD or smoking-control label and random seed → an 8-dimensional AT2 profile in fold-specific standardized principal-component coordinates | 1,627 cells from 12 former smokers, 3 donor-held-out folds, 3 training seeds per fold |
| 15 lung-function networks with their preprocessing arrays | Whole-lung gene expression, age, sex and pack-years → FEV1 percent predicted | 151 former smokers, 5 donor-held-out folds, 3 training seeds per fold |

## Sample a profile on CPU

From a checkout of this release, using Python 3.11 and the pinned dependencies, the following generates four COPD profiles with a fixed draw seed. Each output row contains PC1 through PC8. Keep samples in their own fold's coordinate system. The checkout includes the weights. The smaller release archive contains the same selected files with their repository paths. [Download the release](https://github.com/difflabai/copd-perturb-gan/releases/tag/v0.1.0)

```bash
git clone --branch v0.1.0 --depth 1 https://github.com/difflabai/copd-perturb-gan.git
cd copd-perturb-gan
python3.11 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python scripts/sample.py --fold 0 --seed 11 --condition copd --draw-seed 2026 --count 4
```

Use `--condition control` for a smoking-control profile. Model folds are numbered from 0, and training seeds are 11, 23 and 37. Each FEV1 NPZ file includes gene names, preprocessing, coefficients and outcome scaling. The replay script reconstructs held-out predictions after the public datasets have been prepared. [Reproduction instructions](https://github.com/difflabai/copd-perturb-gan/blob/v0.1.0/REPRODUCE.md)

## Training and performance

We supplied the diagnosis to the ParticleGAN conditional penalty and drew cells with equal weight per training donor. Training ran to 20,000 optimizer updates in each fold and to 40,000 in the fold whose validation curves showed late improvement. The validation-selected durations were 300, 16,000 and 1,000 updates for folds 0, 1 and 2 respectively. The selected models improved on the earlier implementation in both external cohorts. Resampling the measured cells with equal donor weights performed better on every external COPD donor. [Checkpoint selection](https://github.com/difflabai/copd-perturb-gan/blob/v0.1.0/results/conditional/native_all/selection.json) · [Generator evaluation](https://github.com/difflabai/copd-perturb-gan/blob/v0.1.0/results/conditional/comparison.csv)

The FEV1 networks converged in 67–206 L-BFGS iterations. A higher iteration limit and tighter tolerance changed mean absolute error from 20.894 to 20.896 percentage points. The held-out ensemble error was 20.89 points across 111 severe COPD cases and 40 controls, compared with 23.79 using clinical covariates alone. These are cross-sectional estimates. A treatment-induced change in FEV1, continued loss after smoking cessation, and recovery of alveolar tissue require longitudinal observations. [Held-out predictions](https://github.com/difflabai/copd-perturb-gan/blob/v0.1.0/results/fev1_predictions.csv) · [Convergence checks](https://github.com/difflabai/copd-perturb-gan/blob/v0.1.0/results/fev1_convergence.csv)

## Attribution

Cite *Smoking-related COPD research models*, Differential AI Lab, v0.1.0 (2026), and link to the tagged release. Original project code uses the MIT license. The locally trained model weights use Creative Commons Attribution 4.0 International. Source datasets, Google CellGemma and third-party software retain their respective terms. The data manifest identifies the original inputs. [Code license](https://github.com/difflabai/copd-perturb-gan/blob/v0.1.0/LICENSE) · [Weights license](https://github.com/difflabai/copd-perturb-gan/blob/v0.1.0/models/LICENSE-weights.txt) · [Source manifest](https://github.com/difflabai/copd-perturb-gan/blob/v0.1.0/data/sources.json) · [AT2 cohort](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE173896) · [Whole-lung cohort](https://pubmed.ncbi.nlm.nih.gov/28287180/)
