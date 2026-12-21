# Could ParticleGAN ever have found the lab hits we missed?

**Only one of three familiar hits could reach our top five.** We missed vorinostat even though it could reach fourth. No mix of the 16 scores could get quinestrol or semaxanib in. These tests don’t establish a benefit for breathing.

**What to change** · Give compounds with prior human experience their own shortlist before choosing what to measure. Hold their chemical relatives out of training. Repeating this search with the same scoring rules would leave 56 of 96 known lab passes out of reach.

![Of 96 lab passes, 40 could reach the first five in their group. Starting lists included 31 passes. Extra ParticleGAN proposals added none. The final list kept 13.](../../../docs/attainable.svg)

## What blocked the familiar hits?

We looked separately at the [25 exact matches](attainable/familiar.csv) to a phase 4 record or an earlier list. “Familiar” means one of those matches. It says nothing about current supply. Quinestrol had 34 rivals ahead on all 16 scores. Semaxanib had 49. Three rivals always outranked vorinostat. We found weights that put it fourth, so that is its best possible position. The combination gave 58% to one logistic model and spread the rest over three other scores. We worked that out with the answers in hand. A fresh random rule also reached it once. The original ParticleGAN proposals did not.

The tests measured the activity of a CFTR variant. Each of the three passes lacked a required repeat of the first reading. For vorinostat, the [additional results](RECHECK.md) were mixed. They do not show that people with smoking-related COPD breathe more easily. We would need evidence of improved airway function at a tolerable exposure.

## How we separated a problem with the inputs from a problem with learning

We reserved four groups of chemical families. We gave each compound 16 scores predicting the [follow-up tests](COMPONENT.md) and compared it only with the others in its held group. Our original search picked five per group. We asked if **even one** combination of weights could bring each candidate into the first five. The weights could favor any score but could never turn a low value into a high one. Each compound got its own best chance, with hindsight.

| What the test counts | Lab passes |
| --- | ---: |
| Confirmed across all 1,099 compounds | 96 |
| Still possible after counting individually better rivals and ties | 49 |
| Proven possible under some mix of scores | 40 |
| On any of the 256 initial lists | 31 |
| On an initial list or one of 768 original ParticleGAN proposals | 31 |
| Chosen for the final 20 with ParticleGAN 0.19.1 | 13 |

**9 passes were possible but absent from every starting list and original ParticleGAN proposal.** The other gap is selection. Being in a proposal does not guarantee a place on the final list. An individual proof does not mean one shared rule could recover every pass. One unresolved compound was also out of reach.

We proved the result for all 1,099 compounds, including those with missing lab results. [108 could make the cut](attainable/summary.csv). The stronger check excluded 65 additional compounds that the old test could not rule out. For 3 successful weight vectors, the cutoff depended on our usual tie order. Other weights might avoid that tie.

## Could four inputs help the generator?

**No new compound reached the first five.** We retrained [ParticleGAN 0.19.1](https://pypi.org/project/particlegan/0.19.1/) using the four ways of changing weights that moved the training scores most. These captured 94.5% of the variation on average. Across 768 full-data proposals, all 43 compounds were already on a starting list. No previously identified compound with a pass appeared among those proposals.

The new search kept 19 of the old 20 choices. It lost one pass. Both a random forest and a generator that had never been trained found more. The paired 95% interval for the change in hits was -2 to +1 over 10,000 resamples of chemical families. None of this establishes treatment benefit.

Each cell below shows **passes / unclear results** in 20 choices. We kept the same four held groups throughout.

| Training families | Old search | Four inputs |
| --- | ---: | ---: |
| Quarter | 11 / 0 | 11 / 0 |
| Half | 13 / 0 | 14 / 0 |
| All | 13 / 0 | 12 / 0 |
| All, shuffled | 5 / 0 | 5 / 0 |

| Full training comparison | Passes / unclear |
| --- | ---: |
| One round | 12 / 0 |
| Seed 22 | 13 / 0 |
| Seed 251 | 12 / 0 |
| **Four rounds, both seeds** | 12 / 0 |
| Same networks before training | 13 / 0 |
| Resample and add noise | 13 / 0 |
| Fitted normal distribution | 14 / 0 |
| Random forest for a complete pass | 16 / 0 |
| Random forest for the weakest test | 15 / 0 |

We trained for 1,200 updates in each of four rounds with two seeds, keeping 24 examples each time. All 128 trained runs completed across four groups, including the smaller sets and shuffled controls. In the full comparison the optimizer used the alternate matrix calculation on 61 of 38,400 updates. The [22 comparisons](directions/tests.csv) did not satisfy the [rule for proceeding](DIRECTIONS_PLAN.md).

## What is a proof here?

* **Possible.** We saved a set of integer weights, each zero or positive. We check every competitor with exact integer sums. At most four can be ahead. Exact ties favor the earlier chemical key. The recorded position is one example and need not be the best position.
* **Excluded.** Sometimes no single rival is better on every score, but a weighted average of several rivals is. At least one must then finish ahead. We also allow a tie only if an earlier rival has positive weight. The verifier tries every way four rivals could cover the certified groups. If four cannot cover them, the top five is impossible.
* **Scope.** The proof covers unrounded training ranks for the 16 original inputs under nonnegative weights. It does not apply to [negative weights](SIGNED.md), new inputs or a different roster. We compared the result with all [4,096 previous lists](attainable/audit.csv) using these inputs and the actual unshuffled choices. Every selection had a feasible certificate. We knew earlier outcomes, so this is retrospective development.

[Proof plan](ATTAINABLE_PLAN.md) · [Proofs before joining outcomes](https://github.com/difflabai/copd-perturb-gan/commit/5a88723e420098ea2e378a6f8b9a012633f3583f) · [Familiar compound details](attainable/evidence.csv) · [New search lists before grading](https://github.com/difflabai/copd-perturb-gan/commit/41fe39f608598034d0d969b9a1a17848cc3a9c0f) · [Full results](directions/orders.csv.gz)

## Reproduce

In this directory, use the [treatment environment](../requirements.txt). The first command checks the certificates without calling a solver. The third rebuilds them with SciPy. Keep the [cross-project roots and single-thread settings](RIDGE.md) for the four-input replay.

```bash
python -B attainable_verify.py
python -B attainable_eval.py --check
python -B attainable_search.py --check
python -B -m unittest test_attainable
python -B directions_rank.py --check
python -B directions_eval.py --check
python -B -m unittest test_directions
```

For a fresh training check use the released wheel in `WHEEL`. From here, run the following before repeating the last three checks.

```bash
for fold in 0 1 2 3
do
    python -B directions_fit.py "$WHEEL" directions/draws "$fold" --check
done
```
