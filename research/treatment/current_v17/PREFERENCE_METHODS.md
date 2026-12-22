# How we separated the proposals from the decision

[Result for COPD](PREFERENCES.md) · [Original comparison](RANK_TRANSFER_METHODS.md) · [Search plan](PREFERENCE_PLAN.md) · [Group plan](BATCH_PLAN.md)

We tested a change to the search on known public results. The code excluded this disease and every overlapping family from training. We knew the outcomes from earlier work. The repository records the [first plan](https://github.com/difflabai/copd-perturb-gan/commit/82b1709a60f33761d0b3de279b6dfa40f987ae7f), [correction before training](https://github.com/difflabai/copd-perturb-gan/commit/8330f5ce195298e58f21dc90e4bd297578cb7b09), [individual lists](https://github.com/difflabai/copd-perturb-gan/commit/887b7089d5a5ba415472887d60c53956f316911b), [follow-up plan](https://github.com/difflabai/copd-perturb-gan/commit/b644fb2575e571e8ab417418092a654a97410872) and [group lists](https://github.com/difflabai/copd-perturb-gan/commit/17221c8c3153d7d552f6202f6b49dd0041297b59). We saved each type of list before grading it. This is a diagnostic exercise on 25 drugs. Selecting a successful variant now would overstate its prospects.

## Can we get more than one answer?

We repeated the earlier ParticleGAN 0.19.1 search using 16 scores derived from drug targets, the [previous CellGemma inference](FULL_DECODER_PLAN.md) and three types of tissue profiles. We trained new models for choosing how to mix those scores. We kept the same training diseases, split by drug family, starting pool of 64 rules, best 24 examples, seeds 22 and 251 and 24 proposals per seed. Each rule combines the 16 inputs. We count distinct unordered sets of 4 picks per batch.

| Configuration at 1,200 updates | Distinct lists in each run |
|---|---|
| Standard [ALZ settings](../formulation.active.json) | 1 and 1 |
| ALZ with bounded output | 1 and 1 |
| Controller, bounded output | 20 and 21 |
| Controller, linear output | 20 and 22 |

The controller keeps the unified_v17 recipe. It uses 256 particles, 12 latent inputs, 128 training examples per batch and a 1,200-step schedule. The reference has 64, 16 and 64 respectively, with its usual 3,000-step schedule. Initialization, prior and gradient handling also differ. The [fit code](preference_fit.py) records these changes together. Switching the output alone did little. Average similarity between proposals in a batch fell from over 0.999 on completed ALZ runs to 0.118 and 0.188 with the controller, on a scale from −1 for opposite directions to 1 for identical directions.

**Why the starting choice survived.** The original training winner got 96.3% of the weighted training comparisons right, against 94.0% and 95.0% for the strongest new proposals. We checked the [new proposals](preferences/proposals.csv) against the [starting rules](preferences/starts.csv) and retained the starter in both runs. Choosing between proposals by training agreement can miss useful alternatives. Averaging ranks and voting each test a different way to combine them.

## Did we use more information?

The binary comparison uses drugs with a known statistical result in their largest eligible trial. The second version uses the size of an effect where we could keep its meaning. We recovered 21 usable study differences from 19 training drugs. We applied the [same size screens](EVERYDAY_PLAN.md), compressed the extremes and took a median per drug. We compared different families within each disease and weighted each disease equally. This produced **121 ordered pairs instead of 47**. Reusing drugs creates comparisons without adding participants. All three usable fracture differences exceeded the original cap. Keeping their order rescued just two comparisons from one family contrast. They still carry half the training weight.

The [record of eligible studies](preferences/observations.csv) preserves missing effects and units. We also used only the largest study, shuffled the treatment scores within training disease, and removed generated tissue. The main scoring rule still uses the [updated assessment](RANK_TRANSFER_EVIDENCE.md) on the largest eligible study for each held drug. Other evidence, including [repeat results](preferences/parents.csv), never supplied an additional place. See the [clinical notes](RANK_TRANSFER.md) for missing fields and study limitations.

## What would a win require?

Both individual runs must improve on the starter. We also require an extra favorable pick versus each of 24 controls and the untrained sampler, plus the paired ALZ result when available. We cancel shared unknowns and require a positive advantage even if remaining unknowns favor the comparison, without extra unknowns or warnings. We repeat with fractional shares for tied picks. Group rules add the best choice with and without the starter and the same summaries on the 24 examples, nearby changes and random draws. Each seed has equal weight. We reproduced all **3,096** saved proposal lists, including earlier steps and controls.

No completed rule cleared all comparisons on the updated reading. We kept 24 completed individual selection tests and 48 completed group tests at 1,200 steps, including sensitivity and software checks. We scored 792 group lists in total across seeds, budgets, steps and controls. Everything here reuses one held set. See [single choices](preferences/decisions.csv), [comparison details](preferences/comparisons.csv), [group choices](preferences/group_decisions.csv), [group comparisons](preferences/group_comparisons.csv) and [steps and seeds](preferences/diversity.csv).

## Checks against known answers and numerical failures

* **Known rule.** We generated one artificial problem for all three projects. On held pairs the original starter agreed with the answer 81.2% of the time, the controller 81.7%, nearby changes 82.8%, the separate ALZ precision check 85.0% and ridge regression 97.7%. On the individual signs the controller got 120 of 160 right, the starter 121 and ridge 146. [All results](preferences/synthetic.csv). A broader range of answers did not close this gap.
* **Completed runs.** Of 24 fits on real data, 19 finished on the release. 5 stopped on a matrix error. We kept all 6 reruns using the [separate precision change](RANK_TRANSFER_PRECISION.md) in their own rows. The artificial test has eight further release fits, two stops and four diagnostic reruns shared by all three projects. We checked matching steps before each stop. A stopped release pair stays incomplete. See the [training log](preferences/runs.csv) and [wheel check](RELEASE.md).

## Replay

Run from this directory with Python 3.11 and the [treatment dependencies](../requirements.txt). The first block checks the published models and replays the tables without patient records, network weights from Google or a GPU.

```sh
set -e
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
unset MKL_CBWR
export PYTHONPATH=..:../trial_effects
work=$(mktemp -d)
python -m pip download --no-deps --only-binary=:all: -d "$work" particlegan==0.19.1
wheel="$work/particlegan-0.19.1-py3-none-any.whl"
python -B preference_inputs.py --check
python -B preference_rank.py --wheel "$wheel"
python -B preference_eval.py --check
python -B preference_group.py --check
python -B preference_group_eval.py --check
python -B -m unittest test_preference_group test_preferences test_rank_transfer
```

To refit, continue in the same shell. This version repeats the shared artificial test locally. The diagnostic makes its own copy of the wheel. Numerical equality depends on the [original environment](RANK_TRANSFER_METHODS.md#reproduce-the-calculation).

```sh
python -B preference_inputs.py --check --remote
python -B preference_fit.py "$work/real" --wheel "$wheel"
python -B preference_precision.py --root "$work/precise" --wheel "$wheel" --prepare --parent "$work/real" --output "$work/checks"
python -B preference_rank.py --wheel "$wheel" --models "$work/real" "$work/checks"
```

[Training comparisons](preferences/training_pairs.csv) · [Ranks](preferences/predictions.csv) · [Proposals](preferences/opportunities.csv) · [Retained choices](preferences/batches.csv) · [Votes](preferences/groups.csv) · [Source checks](preferences/frozen.json)
