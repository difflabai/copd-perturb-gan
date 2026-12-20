# Did the new lung model pick better drugs for an airway test?

**No. The first ten choices missed all seven growth signals.** Our highest-ranked signal was metolazone at 36. It failed a fresh test. We would set it aside.

![We needed 36 choices to reach the first growth signal. Changing the rule found one at rank three that failed a fresh test.](../../../docs/cell-context.svg)

We asked which drugs increased four-day growth in airway cells from **both** people in the [earlier experiment](../wider_tests/README.md). Both scores had to exceed 1.96 at 5 µM. A reading below −1.96 in either donor was a separate warning. Increased growth does not show improved airway function or less breathlessness.

**Our first five** were pyridoxine, procyclidine, ethopropazine, iodipamide and oxybenzone. [Check individual results, identity and exposure](context/choices.csv).

**Metolazone came third under a different rule.** We changed the tissue comparison too, asking whether each drug opposed the new whole-lung pattern. Its two growth scores were 2.12 and 3.73. [The signal did not repeat with a fresh supply](../second_donor/all_signals.csv). The screening amount was about 472 times our earlier estimate of the free peak in blood. We tested this alternative alongside 25 other rankings. The original rule still counts.

For a drug such as losartan, we still need an independent study of the [serious flare-up signal](../follow_up_groups/README.md). A separate repair claim would require recovery from a measured deficit, such as improved mucus clearance together with preserved barrier function at a tolerable exposure.

## Could we have picked better tests?

We ranked **588 compounds from 324 chemical families** that also had drug RNA data near the test level. Of these, 7 met the target, 0 were unresolved and 27 had a separate warning. The alternate rule also replaces the fixed tissue score. These results were already public. We recorded [the rule](https://github.com/difflabai/copd-perturb-gan/blob/51bcb385718aa384414294ca46050c8eeb5126e1/research/treatment/current_v17/CONTEXT_PLAN.md) and then [the predictions](https://github.com/difflabai/copd-perturb-gan/tree/2dffb60a472a30ed6718b9ee64c91fe00c239fc2/research/treatment/current_v17/context) before scoring this new run.

| Ranking | Target in 5 | Unknown in 5 | Warnings in 5 | Target in 10 | Average precision |
|---|---:|---:|---:|---:|---:|
| ParticleGAN → CellGemma | 0 | 0 | 0 | 0 | 0.0134 |
| Direct average → CellGemma | 0 | 0 | 0 | 0 | 0.0118 |
| Average in eight dimensions → CellGemma | 0 | 0 | 0 | 0 | 0.0129 |
| Earlier ParticleGAN combination | 0 | 0 | 0 | 0 | 0.0148 |
| Earlier measured combination | 0 | 0 | 1 | 0 | 0.0139 |
| Chemistry | 0 | 0 | 1 | 0 | 0.0119 |
| Three similar compounds | 0 | 0 | 0 | 0 | 0.0178 |

Average precision gives more credit to targets found early in the whole list, omitting unknown outcomes. Our model and the simpler eight-dimensional average shared **5 of five picks**. The direct average shared 3. The improvement in average precision over the simpler eight-dimensional average was 0.0005 (95% interval -0.0012 to 0.0086). 9,993 of 10,000 paired resamples of chemical families could be scored. Predictions stayed fixed. [The rule to justify another test](context/decision.csv) did not pass.

- **More training data.** At a quarter, half and all available families, average precision was 0.0185, 0.0139, 0.0134. Full training started with 691 compounds in 365 families. Each prediction excluded its own family, leaving at least 607 compounds. This holds out chemical families within the same study. It cannot establish performance in a new laboratory.
- **Stricter identity checks.** 0 targets and 0 unknown in five from 584 compounds.
- **Drop the RNA requirement.** The new CellGemma and chemistry ranking alone found 0 targets and 0 unknown in five from 691 compounds. There were 8 targets and 0 unresolved in that larger set.

[All 26 comparisons and training sizes](context/results.csv) · [Paired differences](context/intervals.csv) · [How far the rankings moved](context/changes.csv)

## Did the new model actually change CellGemma's input?

The input now comes from [whole-lung samples](LUNG.md) from 151 former smokers. It replaces the earlier input from cells lining the airway. The model could learn changes in the mix of cell types. In the primary comparison we kept the six smoking-matched airway contrasts fixed and changed the information sent to CellGemma.

We used [ParticleGAN 0.19.0](https://github.com/HyperGAN/ParticleGAN/releases/tag/v0.19.0) with Unified v21, both labels in each update, three training folds and two seeds. We took the difference between the two groups after 3,000 updates. We also computed the difference without ParticleGAN, both directly and after compressing cells to the same eight coordinates. Each difference was added to a shared reference. The same conversion turned each profile into a ranked gene list for Google CellGemma.

- Of 1,000 genes, 998 were in both the generated list and the compressed average. 197 were in exactly the same position. The direct average shared 978 genes, 32 in the same position.
- We ran [2,768 inputs](context/inference.json) through CellGemma E4B, including blanks. The drug-only portion was unchanged in 692 of 692 comparisons across the four inputs. After subtracting the matching blanks and reference response, median cosine similarity to the generated features was 0.940 for the compressed average and 0.623 for the direct average.
- We gave chemistry and CellGemma equal weight when predicting each laboratory reading. For the primary ranking, we averaged the percentile rank of that prediction with the existing tissue rank. The extra check changing the tissue score used 803 matching genes. [What we specified](CONTEXT_PLAN.md) · [What changed](context/input_genes.csv)

## Reproduce the comparison

Use the [screen environment](../wider_tests/REPLAY.md) and [release setup](RELEASE.md). Run here with one CPU thread per numerical library. The saved outputs support the ranking and outcome checks without a GPU.

```bash
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
unset MKL_CBWR
python -B context_rank.py --check
python -B context_score.py --check
python -B context_chart.py --check
python -B -m unittest test_context
```

Use the [whole-lung inputs](LUNG.md). Set `CACHE` to the private projection directory created by `lung_data.py`. The first argument can be the same directory. For the model check use the pinned [Google CellGemma snapshot](https://huggingface.co/google/cellgemma-e4b/tree/6212145e0131d3744171739ea5232afc6aaa7c76) as `GEMMA`. The second command checks the prompts and saved features. For a fresh inference run append `--cache "$EMPTY_DIR"` with the recorded GPU environment and a fresh working directory for the cache.

```bash
python -B context_data.py "$DATA" "$CACHE" --check
python -B context_forward.py "$GEMMA" --check
```
