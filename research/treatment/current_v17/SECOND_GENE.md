# Did a second gene improve the COPD picks?

**No. Revefenacin fell from second to fifth of 25.** The new list missed the one favorable breathing result. Two other picks lacked a usable statistical comparison.

![Revefenacin fell from second to fifth of 25 on the ParticleGAN list. Measured tissue ranked it third. No other drug in the chart passed the trial test.](../../../docs/second-gene.svg)

[Every drug and its trial](second_gene/display.csv) · [Original test](EVERYDAY.md) · [Can we see it twice?](RECOVERY.md)

## What changed

We asked whether a drug could move gene activity back toward the pattern seen in reference tissue. Our first reading of Google’s [CellGemma](https://huggingface.co/google/cellgemma-e4b/blob/6212145e0131d3744171739ea5232afc6aaa7c76/README.md) mostly picked up increases. We changed the calculation to give equal weight to predicted increases and decreases relative to the model’s usual response. We left the drugs, people, trials and number of picks alone. The chart shows ranks. Lower numbers are better. **Measured** uses the same new calculation with real tissue profiles in place of those learned by [ParticleGAN 0.19.0](LABELS.md). Both lists predict how tissue might respond to each drug.

**Tiotropium rose from 11th to first.** We could not verify the test for its [preselected comparison](https://clinicaltrials.gov/study/NCT00528996?tab=results). We won’t swap in a different study. Tadalafil also lacked a usable comparison. The [unadjusted safety counts](https://clinicaltrials.gov/study/NCT01862536?tab=results) flagged tadalafil for review. They do not establish a cause. Umeclidinium and aclidinium missed our chosen tests.

**Revefenacin** moved to fifth. Measured tissue ranked it third. Its result in the [two inhaler trials](https://www.accessdata.fda.gov/drugsatfda_docs/nda/2018/210598Orig1s000SumR.pdf#page=18) was fragile. Our first nominal pass did not survive adjustment for multiple comparisons and the other trial missed. Neither reading finds a new use.

**The fourth choice is unstable.** When we split the eight starting points into two groups, one put revefenacin fourth and the other seventh. With the ParticleGAN input, for aclidinium only 4.1% of the second-step probability covered the negative gene paths we read. On that drug the model often predicted another positive gene instead. Forcing equal weight on the negative part can distort a comparison.

## Did ParticleGAN earn another test?

**No.** In 25 drugs we could verify 1 pass, 8 misses and 16 unknowns. We needed at least five passes and five misses to judge a better way of choosing drugs. We also required two more passes than each competing list even if missing results went against us, better ordering of the known results and a gain that persisted when we resampled groups of similar targets.

| Breathing scores | Signals among picks |
| --- | ---: |
| ParticleGAN, first gene | 1 / 4 |
| ParticleGAN, both directions | 0 / 4 |
| Measured tissue, both directions | 1 / 4 |

A signal means a favorable result in the [one selected trial test](EVERYDAY_PLAN.md). A miss applies to that test alone. Missing means the available record did not let us make that comparison. **None of the new ParticleGAN picks cleared our effect size check.** One safety flag and one missing death comparison. These safety flags come from raw counts. The [safety and population checks](EVERYDAY.md) still apply. A high rank cannot establish a usable dose, tolerable harms, clinical benefit or repair.

The new ParticleGAN list replaced two of four drugs. It scored one fewer pass than measured tissue. Both lists shared the two unknowns, so neither missing result can close this one-pass gap. The paired resampling interval for the difference ran from −3 to 0. The compressed input picked the same four as ParticleGAN. The original and new ParticleGAN rankings each went four for four on a **separate panel** of 17 drugs with different primary outcomes. Measured tissue also went four for four with the new rule. Those results cannot answer the daily-life question.

This is a retrospective check. We knew the earlier outcomes when we [set the rules](https://github.com/difflabai/copd-perturb-gan/commit/e5140f38a5fc77ca35fef95b882aa0bb8cf3e309). We [saved the rankings](https://github.com/difflabai/copd-perturb-gan/commit/073a343d33db49e0a014c156a6b31f0889881c53) before grading the new lists. The repeated analysis adds no people or independent trials.

## How much of the model did we read?

We evaluated **112 different prompts**, including comparisons with no drug. We read the entire first-gene probability distribution on the covered single-token genes. We then chose eight starting genes spaced by probability, keeping repeats. After each one we read the probability of a minus sign and each covered gene that could follow. We averaged those joint probabilities before normalizing each direction. We subtracted the blank and compared this response with the reverse of the tissue difference. [Exact calculation and limits](SECOND_GENE_PLAN.md)

* The median probability captured on the first positive path was **68.6%**. The probability of a minus sign at the next step exceeded half in **645 of 896** paths.
* The median probability captured on the second, negative path was **65.4%** and the lowest was **4.1%** across prompts. Two averages fell below 10%. We kept the same rule throughout. Low coverage makes that half of the ranking particularly uncertain.
* All eight repeat runs matched exactly. The first-gene outputs from the earlier daily study also matched exactly. On the older primary panel, the minimum cosine similarity to the previous cached calculation was 0.9951, where one means the same direction. The new calculation changed no choices on the older primary panel when we compared only the first position. It moved some drugs by up to two places.

The two positions only approximate the response. The [full prompt checks](second_gene/diagnostics.csv) include every probability retained and the sensitivity to splitting the eight paths. Repeating a path adds no patients.

## Check the results

[All methods](second_gene/summary.csv) · [Paired comparisons and missing results](second_gene/paired.csv) · [Rank changes](second_gene/changes.csv) · [Coverage](second_gene/mass.csv) · [Shortlists](second_gene/picks.csv) · [Locked scores](second_gene/ranks.csv) · [All graded rows](second_gene/graded.csv.gz)

From this directory with the [project environment](README.md), the saved outputs can be checked without a GPU.

```sh
python second_gene.py --check
python second_gene_rank.py --check
python second_gene_checks.py --check
python second_gene_eval.py --check
python second_gene_chart.py --check
python -m unittest test_second_gene test_second_grade
```

For fresh inference use `python second_gene.py "$GEMMA"` with the local model revision in the [run receipts](second_gene/receipts.json). Add `--inspect` to check prompt identities without running the model. The common model prompt cannot tell us which dose to use.
