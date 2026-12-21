# Did rounding change the lung shortlist?

**The dose format mattered far more than rounding.** At 1 nM, writing the amount as `0.001 uM` led us to fluticasone propionate. Writing `1e-3 uM` led us to budesonide. The same switch survived all three runs. Keep using [what happened to people](INHALER_BONE.md) to judge the treatment question.

We kept the ParticleGAN tissue profile, CellGemma weights, drug, concentration and units fixed. We isolated the first gene predicted after a plus sign. This step happens before we ask about any later genes. It gives us a way to tell where the ranking starts to change. It cannot tell us whether a treatment works.

## How large was the change?

The distance is the amount of probability that would have to move between genes to make two predictions agree. Zero means identical distributions. One means no overlap.

| What changed? | Lung |
|---|---:|
| Run the same text alone, with original precision | 0.032 |
| Keep it alone, increase precision | 0.031 |
| Rewrite the same amount, original calculation | 0.811 |
| Rewrite the amount, original precision run alone | 0.809 |
| Rewrite the amount, higher precision | 0.807 |
| Use different drugs, higher precision | 0.709 |

We tested **90 inputs per tissue** and a blank. The first two rows cover identical prompts for all drug inputs. The last four use only the main forms at [reported peak blood concentrations](INHALER_PLASMA.md), with two strengths of fluticasone propionate. These amounts do not tell us how much active drug reached the airway. For the separate 1 nM comparison the higher-precision median distance was 0.634 across three pairs.

* **Same length.** Seven of 28 pairs at blood peaks used the same number of tokens. With higher precision the median was 0.776. The other 21 pairs differed by up to three tokens and gave 0.810. In the 14 additional pairs split between the 22R and 22S forms of budesonide the medians were 0.707 and 0.711.
* **Who came first?** We compared every combination of seven equivalent chemical descriptions for each of three drugs. At each strength there were 343 combinations. The number format alone changed which inhaler we picked for a closer look in **181 and 173** of those comparisons in the original calculation, **149 and 162** when processed alone and **173 and 171** at higher precision. The two counts refer to 250 and 500 micrograms of fluticasone propionate respectively. Those are first-gene diagnostics. Our [previous test](INHALER_PLASMA.md) used both signs and a second position.

We set a [minimum improvement](https://github.com/difflabai/copd-perturb-gan/commit/df61047296bc4abea9e36ab63c77a6c897f23564) before these runs. The median change within the same drug had to fall by at least half, the ratio to the difference between drugs had to fall, and fewer selections had to change. **The first requirement failed.** This rules out extra calculation precision as a sufficient fix. It leaves open the effects of how the checkpoint was trained, the prompt and our scoring method.

## What we verified

* We replayed all 91 inputs, including the blank at the original precision (BF16). The original four paths were plus and minus signs with and without a preceding space. The positive path matched the archived probabilities exactly. We compared it with the same path alone, then compared that single pass with 32-bit calculation and TF32 disabled. We cast the same learned parameters. This cannot restore information lost before the checkpoint was released. Each 32-bit calculation gave exactly the same answer twice.
* We preserved the original uncached one-position computation. To fit the model we kept one embedding table on the CPU, gathered only the selected rows and copied those back. We checked the original precision before and after this change for the blank and first drug in each tissue. We also recorded how much probability fell on the tissue panel before normalizing it. The panel does not cover every possible token.
* Distance is half the sum of absolute differences. The within-drug numbers are medians. Between drugs, we averaged over descriptions using the same format, then over distinct drug pairs so each drug contributed equally. These summaries describe sensitivity, not an estimate of clinical accuracy. We also subtracted the matched blank, compared the change with the disease profile by cosine similarity and used the original scoring direction. A shared blank has no effect on the distances in the table. Changing the blank can change the scores.

[Prompt record](precision/vectors.csv) · [Batch replay](precision/batch.csv) · [Controls](precision/controls.csv) · [Summary](precision/summary.csv) · [Each pair](precision/distances.csv) · [Scores](precision/scores.csv) · [Picks](precision/choices.csv)

## Reproduction

Use the Python 3.11 [release environment](RELEASE.md) and the settings from [the original test](INHALER_PLASMA.md). These commands use the saved probability vectors and require no fresh model download.

```bash
export PYTHONPATH=..:../trial_effects
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
python -B precision_infer.py --check
python -B precision_batch.py --check
python -B precision_eval.py --check
python -B -m unittest test_precision
```

To repeat inference, use the same [checkpoint](https://huggingface.co/google/cellgemma-e4b/tree/6212145e0131d3744171739ea5232afc6aaa7c76) at `MODEL`, the 0.19.1 wheel at `WHEEL` and the [recorded runtime](precision/precision.json) on an RTX A6000. Exact checks can depend on the hardware.

```bash
python -B precision_infer.py "$MODEL" --wheel "$WHEEL" --check
python -B precision_batch.py "$MODEL" --wheel "$WHEEL" --check
```

[First predictions](https://github.com/difflabai/copd-perturb-gan/commit/6125bde0c0ba6fbe321340db3e95d6912fdc44d4) · [Paired analysis](https://github.com/difflabai/copd-perturb-gan/commit/caf009fb779dbe5984a46c8c091e687c01ca8560)
