# Can source calibration predict 30-day failure under eosinophil-guided steroid use?

In the low-eosinophil subgroup of STARR2, 4/24 COPD exacerbations failed treatment under the eosinophil-guided strategy versus 11/26 under routine prednisolone, a difference of −25.6 percentage points. Both strategies included antibiotics. The guided group received placebo for these low-count exacerbations. The primary model predicted −0.01 points. Changing to the source-calibrated readout moved that to −0.96 points. Using the earlier trial’s observed subgroup risks gave −13.0 points and remained closer. Event risk in both arms was higher in STARR2. The subgroup is small and some patients contributed more than one exacerbation. [STARR2 primary report](https://doi.org/10.1016/S2213-2600(23)00298-9) · [Source trial, Figure 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC3400995/) · [Subgroup estimates](trial_effects.csv)

The finding concerns the steroid decision during an acute exacerbation. Both high-eosinophil arms received prednisolone. Separate arm risks in that subgroup were unavailable in the later trial. The earlier study included eosinophils of exactly 2% in its low category and STARR2 included them in its high category. The overall randomized strategy results and the trial’s noninferiority analysis are the relevant clinical evidence. [STARR2 primary report](https://doi.org/10.1016/S2213-2600(23)00298-9)

## Accuracy in the later randomized trial

Errors are in percentage points. Each disjoint subgroup and each arm receives equal weight. Neither setting met the protocol’s criterion for further validation. [Design recorded before computing the new forecasts](PROTOCOL.md) · [Trial scores](trial_scores.csv)

| Method | Mean error in treatment difference | Mean error in arm risks |
| --- | ---: | ---: |
| Source subgroup | 12.64 | 20.60 |
| Zero difference | 25.64 | 20.85 |
| Primary hard | 25.63 | 26.25 |
| Primary continuous | 25.20 | 25.80 |
| Primary calibrated | 24.69 | 21.07 |
| Challenger hard | 25.64 | 28.02 |
| Challenger continuous | 25.17 | 27.33 |
| Challenger calibrated | 23.81 | 20.50 |

## Reproduce the fits and scores

From the repository root, use Python 3.11 on CPU. The treatment requirements pin the released ParticleGAN wheel version, PyTorch and NumPy. Both settings use 3,000 updates and seeds 22 and 251. The training command verifies the ALZ formulation’s SHA-256 and each seed’s original hard event fractions. Training and calibration use only the earlier trial. The evaluation command reads outcomes from the other population. All three commands check the saved results by default. [Shared ALZ settings](../inputs/formulation.json) · [Original individual training records](https://github.com/difflabai/copd-perturb-gan/tree/002b193c9adbe0af17b5c3583fe09e03e373687a/research/subgroup_transfer/fits) · [Source-trial counts](development.csv) · [Evaluation data](evaluation.csv)

```sh
python3.11 -m venv .venv-treatment
.venv-treatment/bin/python -m pip install -r research/replication_priorities/risk_readout/requirements.txt
.venv-treatment/bin/python research/replication_priorities/risk_readout/train.py --check-pypi
.venv-treatment/bin/python research/replication_priorities/risk_readout/train.py
python3 research/replication_priorities/risk_readout/calibrate.py
python3 research/replication_priorities/risk_readout/evaluate.py
```
