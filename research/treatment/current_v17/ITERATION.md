# Did ParticleGAN learn to make better picks from its own results?

[What happened when we allowed negative weights?](SIGNED.md)

**Extra training rounds added no airway passes.** ParticleGAN kept 18 of its first 20 choices. Thirteen passed both tests each time. A random forest got 16. No medicine on our lists made the final 20.

![Both airway tests passed for 13 of 20 after one or four rounds. Reusing the original examples gave 14, a random forest 16.](../../../docs/iteration.svg)

**Why did so little change?** With only positive weights, 46 of the 96 passes could never enter a top five. Other compounds beat them on every input. [What limited the search?](CHOICE.md)

**The latest release fixed the crash and kept all 20 picks.** With every training family available, 13 passed the two airway lab tests. A simpler rule found 16. [Check the ParticleGAN 0.19.1 replay](RIDGE.md)

## What passed?

**Sixteen of the 20** changed the [human bronchial cell signal](https://pubchem.ncbi.nlm.nih.gov/bioassay/743267). Thirteen of those also passed the [second test in rat thyroid cells](https://pubchem.ncbi.nlm.nih.gov/bioassay/743402). Eleven passed the first screen as well. These tests track a CFTR variant. They cannot show that someone with damage from smoking breathes or functions better.

The two swaps exchanged one pass and one failure for one of each. The new pass (PubChem substance 49667711) had an unclear first screen. The outgoing pass (24794776) had a clear one. Substances 17504829 and 57260040 both failed.

Of 25 matches to a prior list or phase 4 record, three passed both follow-ups. Quinestrol, vorinostat and semaxanib all lacked a required first reading. [Vorinostat also raised cell health concerns](THREE.md). Keep the focus on [breathing and daily activity](EVERYDAY.md).

## What the extra rounds bought us

We started with 1,099 compounds in 737 families. There were 96 passes and one unclear outcome. Splitting by chemical family gave us four separate groups to predict. With just five places per group, random picks would average 1.75 passes in 20. These are lab tests we already knew about when planning this retrospective comparison. The model could only use later outcomes from other families during training. We [saved the choices](https://github.com/difflabai/copd-perturb-gan/blob/9c86b7b08b3921f59beeb39ac9bac1221ad7ba4c/research/treatment/current_v17/iteration/choices.csv.gz) before grading them.

We gave ParticleGAN 24 good examples of how to weight 16 predictions. Each round, it proposed new weights and we kept the best 24 old or new examples on the training data. We repeated this four times. A separate run used the same number of proposals but always trained on the first 24 examples.

**12 of 32 training runs raised the score. Only 2 raised the number of passes selected in training.** Better ordering below the cutoff could raise a score without improving the first five. We averaged the two winning weight vectors before choosing five compounds for each held group. Of the 20 first-round picks, 18 remained after four rounds.

| Round | New examples retained across 8 runs | Runs with more training passes | Picks replaced since prior round | Held passes |
| --- | ---: | ---: | ---: | ---: |
| 1 | 86 / 192 | 0 / 8 | 0 | 13 / 20 |
| 2 | 84 / 192 | 2 / 8 | 1 | 12 / 20 |
| 3 | 89 / 192 | 0 / 8 | 1 | 13 / 20 |
| 4 | 85 / 192 | 0 / 8 | 0 | 13 / 20 |

Round one is compared with the best starting rule. The eight runs use two seeds for each of four held groups. Reusing data increases the number of computer runs only. Each family is held out once.

## Could we do as well more simply?

The four-round rule put a confirmed pass above a confirmed failure in 79.6% of the pairs we compared, versus 76.2% for the original random forest. Across family resamples, the difference ran from +0.1 to +7.1 percentage points. This was a secondary result among many checks. The forest picked three more passes when we could only take five per group.

| How we chose 20 | Passed | Unclear | Families with a pass | Correct order¹ |
| --- | ---: | ---: | ---: | ---: |
| Starting rule | 13 | 0 | 12 | 79.1% |
| Round 1 | 13 | 0 | 12 | 79.4% |
| Round 2 | 12 | 0 | 11 | 79.8% |
| Round 3 | 13 | 0 | 12 | 79.8% |
| Round 4 | 13 | 0 | 12 | 79.6% |
| Four rounds, no feedback | 14 | 0 | 12 | 79.6% |
| Random weights | 13 | 0 | 12 | 79.1% |
| Small steps | 13 | 0 | 12 | 78.5% |
| Matched spread | 13 | 0 | 11 | 79.0% |
| Original random forest | 16 | 0 | 15 | 76.2% |
| Forest for a complete pass | 16 | 0 | 15 | 75.9% |
| Forest by weakest test | 15 | 0 | 15 | 76.7% |
| Earlier search | 14 | 0 | 12 | 75.6% |
| Earlier 16-input search | 12 | 0 | 11 | 79.5% |
| Shuffled training | 5 | 0 | 5 | 55.5% |
| Seed 22 | 13 | 0 | 12 | 79.7% |
| Seed 251 | 12 | 0 | 11 | 79.4% |

¹ How often a confirmed pass outranked a confirmed failure in another family in the same group, giving half credit for ties. An unclear result earns no pass and stays separate from failures. A family can contribute more than one compound.

**Decision.** Do not promote feedback. It had to gain at least two passes without losing passing families, with a positive lower uncertainty limit and a positive gain even if all unresolved comparisons went against it. It met 1 of 15 [required comparisons](iteration/tests.csv) (only shuffled training). For the difference in passes between four rounds and one, the middle 95% of 10,000 paired family resamples ran from −2 to +2. Against the original random forest, the range was −5 to +2. These resamples reuse fixed rankings. They cannot tell us how much refitting new data would vary.

**Training size.** With one quarter, one half and all the available training families, the four rounds found 11 passes (0 unclear), 14 passes (0 unclear) and 13 passes (0 unclear), respectively. The same held groups are used each time. Excluding prior network matches left 13 passes. [All methods and subsets](iteration/orders.csv.gz) · [Every pick and outcome](iteration/chosen.csv.gz) · [All changes](iteration/changes.csv)

## Did a software failure explain the result?

**Every full-size run with the real training labels completed on [ParticleGAN 0.19.0](https://github.com/HyperGAN/ParticleGAN/releases/tag/v0.19.0).** One of 224 fits stopped at step 669 with half the training families. Repeating that step in higher precision let it finish. This replaced one pick at half size and the count fell from 14 to 13. All full-size choices stayed the same.

We kept the original results above. A [separate diagnostic](PRECISION_PLAN.md) retried a failed matrix calculation in double precision. [Failure details](numerics/README.md) · [All 224 fits](iteration/precision/fits.csv) · [Graded diagnostic](iteration/precision/tests.csv) · [Proposed change for upstream review](https://github.com/HyperGAN/ParticleGAN/pull/760)

**Check with a known answer.** On one shared artificial problem, the right weights picked five correct examples out of five. Both our starting rule and feedback found four. Reversing the true weights found zero. Feedback still found three with shuffled training labels. Of 10,000 random mixtures, 145 found at least four and 1,002 found at least three. Positive weights can capture part of this artificial pattern by chance. [Control results](iteration/control/random.csv)

<details><summary>Reproduce this comparison</summary>

[Plan](ITERATION_PLAN.md) · [Input predictions](components/inputs.json) · [Weights before grading](https://github.com/difflabai/copd-perturb-gan/blob/9c86b7b08b3921f59beeb39ac9bac1221ad7ba4c/research/treatment/current_v17/iteration/weights.csv.gz) · [Scoring code](iteration_eval.py) · [Training progress](iteration/progress.csv) · [Prior comparison](COMPONENT.md)

From this directory, set up [the three projects and the pinned environment](RECHECK_REPLAY.md). Use the released package for the main analysis. The checks use the saved generator draws with the recorded examples and seeds.

```sh
export PYTHONPATH=..:../trial_effects
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export CUDA_VISIBLE_DEVICES="" PYTHONHASHSEED=0
python -B iteration_fit.py --check
python -B iteration_control.py --check
python -B iteration_precision.py --check
python -B precision_probe.py --check
python -B iteration_eval.py --check
python -B iteration_chart.py --check
python -B -m unittest test_iteration test_iteration_chart
```

Use the [0.19.0 environment](../requirements-0.19.0.txt) for this archived experiment. Add `--refit` to the first two checks to retrain. For the diagnostic, add `--refit --wheel /path/to/particlegan-0.19.0-py3-none-any.whl` to the third check. It verifies the package, applies the [local patch](numerics/pg019-burg.diff) in a temporary copy and retrains only failed runs or those whose starting examples changed. There are 14 generator fits per training split because the feedback and fixed-example searches share the first round. Each fit uses 1,200 updates when it completes. The separate synthetic check uses no assay data.

</details>
