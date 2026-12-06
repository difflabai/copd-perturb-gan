# Can baseline activity limitations identify who benefits more from diaphragmatic stimulation?

In 24 people assigned to active or sham stimulation, baseline activity limitations did not yield a reproducible selection rule. ParticleGAN estimated the between-arm differences more accurately than the simple forecasts in one held-out half and less accurately in the other.

Both arms received myofascial release. The added intervention was transcutaneous diaphragmatic stimulation. Positive change means fewer limitations on the London Chest Activity of Daily Living scale (LCADL). The comparison includes 12 people per arm. The source lacks smoking exposure, longer-term activity and reported harms. [Source data and allocation method](https://doi.org/10.17632/dd887vgs6j.1)

## What baseline function added

The training medians were LCADL 32.5 and 32. Greater limitations defined the lower-function group. Its added treatment gain was 0.35 points smaller than the higher-function group in one test fold and 1.00 point larger in the other. One arm-by-group cell contained a single participant in each test fold, precluding a within-fold interaction interval. ParticleGAN forecast an added gain below three points in every group. At an illustrative three-point treatment burden it therefore selected nobody. The policy of selecting everyone had net gains of −0.55 and +0.75 points in the two folds. [Group counts](support.csv) · [Held-out effects and uncertainty](contrasts.csv) · [Exploratory interaction](interactions.csv) · [Results at each burden](policies.csv)

The earlier baseline-adjusted estimate was +3.03 LCADL points (95% CI 1.68 to 4.37) for stimulation over sham. All participants in both groups improved by at least four points. The study offers a signal about the size of short-term improvement and provides no group that can reliably be selected for stimulation. Replication against an active rehabilitation alternative, with activity follow-up and tolerability, would change that decision. [Functional event counts](functional_events.csv) · [Parent clinical analysis](../baseline_prognosis/README.md)

## Held-out predictions

The model learned observed change in each treatment arm. The baseline cutoff and group means were calculated on training participants. Each participant was held out once. The first error measures agreement with held-out group differences. The second compares predicted and actual change under the treatment each participant received. Both are mean absolute errors in LCADL points, weighted by the number of held-out participants. Lower values indicate closer agreement. [Results by fold](scores.csv)

| Prediction | Error in group treatment difference | Error in observed change |
| --- | ---: | ---: |
| Arm mean | 1.48 | 1.67 |
| Arm-by-group mean | 1.50 | 1.74 |
| Equal-weight average of both means | 1.49 | 1.70 |
| ParticleGAN primary | 1.41 | 1.76 |
| ParticleGAN challenger | 1.42 | 1.77 |

At the middle trade-off of three LCADL points, the primary model did not beat both uniform choices in both folds. The two folds come from one cohort. Independent data would be needed to validate a choice of treatment. [Decision rule](PROTOCOL.md) · [Checks by fold](decision.json)

## Why the two ParticleGAN settings previously produced identical weights

The shared ALZ configuration uses ParticleGAN 0.16.2, Unified v17, and positive prior noise. In the prior prognosis study the generator produced three values together. On the checksum-matched training inputs the released trainer took its vector pullback update on all four traced steps of each fold. This bypassed the generator operation where the two configurations use different transport constants. The prior 3,000-step fits yielded bit-identical generator, critic and prior tensors at each matched seed.

Here the generator predicts one change score with treatment arm included as a condition. In the traced treatment batches, the generator called the transport loss. All four new matched-seed checkpoint pairs differed at 3,000 steps. In a controlled probe, varying the number of conditions from one to four preserved the route. Changing a variable scalar to a constant scalar or a two- or three-coordinate input selected the pullback route. The change in route explains the earlier duplicate fits for these inputs. It supplies no additional patients or independent confirmation. [Recorded calls](route_probe.csv) · [Checkpoint comparisons](paired_fits.csv) · [Released dispatch predicate](https://github.com/HyperGAN/ParticleGAN/blob/v0.16.2/particlegan/_unified_v17/prior.py#L1540-L1575) · [Released training loop](https://github.com/HyperGAN/ParticleGAN/blob/v0.16.2/particlegan/training.py#L1048-L1116)

## Reproduction

The parent study reader verifies the source workbook by SHA-256. The original participant folds and the shared two configurations, seeds 22 and 251, and 3,000 updates per fit are recorded in the repository. The subgroup analysis is retrospective. Welch intervals describe individual held-out group contrasts where both arms have at least two observations. There is no multiplicity adjustment. [Clinical design](design.json) · [Training formulation](../patient_outcomes/formulation.json) · [Package release](https://pypi.org/project/particlegan/0.16.2/)

```sh
python -m pip install -r research/baseline_prognosis/requirements.txt
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B research/conditioned_benefit/evaluate.py
python -B research/conditioned_benefit/routing.py
python -B research/conditioned_benefit/interactions.py
python -B research/verify_formulation.py --check-pypi
```

To retrain a single checkpoint in an isolated checkout, run `python -B research/conditioned_benefit/learn.py fit 0 primary 22`.
