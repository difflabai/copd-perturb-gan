# Can we skip the second airway measurement?

**A second airway measurement told us which drug was which in 91% of pairs.** CellGemma got 49% with a ParticleGAN lung profile and 49% with untreated airway cells. We wouldn’t use these predictions to replace a lab reading.

![A lab repeat identified the drug in 90.6% of pairs. CellGemma scored 49.3% with ParticleGAN, 48.5% with airway controls and 46.7% with both.](../../../docs/airway-controls.svg)

Imagine two drug samples, with the labels removed from their measurements. Given the drugs and the concentration, can we match each one to the right pattern of gene activity? Guessing gets half right. **Recognizing a drug is only the first step.** The effect might be stress, a change in cell number or a useful response.

## Did it pick better treatments?

No. In a [neuron experiment](https://github.com/difflabai/alz-perturb-gan/blob/main/research/treatment/current_v17/PREDICTIONS.md), starting from its own untreated cells helped identify drugs. That advantage didn’t carry over to airway cells. Here 29 of 72 combinations of drug, concentration and study series moved in the desired direction on both readings. Choosing ten at random would find four on average. With an airway control as input, CellGemma found five. With the generated lung profile it found four. With both it also found four.

**One result merits a caution.** Belinostat at 0.1 µM was the only one to pass the earlier stability and exposure checks on this panel. Its weaker score was just 0.0017 above zero. [It lacks another confirming amount, matching airway growth data and a functional result](BRONCHIAL.md). We need evidence of better mucus clearance, an intact airway barrier and preserved cell number at an exposure people could tolerate before considering a COPD study.

## What the model saw

We used [GSE306429](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE306429). For each drug, [CellGemma](https://huggingface.co/google/cellgemma-e4b) received its name, structure, concentration and a fixed starting cell profile. We changed only that profile, including the option to add our [ParticleGAN 0.19.0 Unified v21](CONTEXT.md) lung change to untreated cells from the experiment. We compared the predicted up and down probabilities for 6,934 genes at the start of the response. These are not measured RNA counts.

| Source of the prediction | First series | Second series | Average | 95% range |
| --- | ---: | ---: | ---: | ---: |
| ParticleGAN lung profile | 50% | 49% | 49% | 36–63% |
| Untreated airway cells | 53% | 44% | 49% | 35–63% |
| Both together | 52% | 42% | 47% | 32–63% |
| Untreated A549 cells | 39% | 60% | 50% | 36–63% |
| Airway controls from the other series | 42% | 34% | 38% | 26–52% |
| An actual repeat measurement | 92% | 90% | 91% | 82–97% |

There were 155 eligible pairs in the first series and 86 in the second. Seventy of 72 combinations had a partner from another chemical family at the same concentration. The groups share drugs, so we resampled whole families 10,000 times and gave each series equal weight. We observed 67 families. The advantage of control cells over the generated lung input ranged from −17.5 to +17.1 percentage points. Adding the generated profile to the controls changed accuracy by −1.8 points (−14.2 to +9.7).

* Removing the seven entries that overlapped the neuron study left 198 pairs. Airway controls still scored 48%. Giving all 13 concentration groups equal weight produced 63%, but two groups had just one pair. The original rule stays primary.
* Measuring direction alone gave 47% with airway controls. Removing the shared response estimated in the other series gave 49%. We got 47% and 50% against individual repeats. Permuting drug labels 1,000 times averaged about 50%. Matching every response to itself gave 100%.
* We found a [numerical discrepancy](CONTROL_NUMERICS.md) on the first blank and reran the full calculation for **every** input. Of 731 requests with 713 unique prompts, 23 exceeded the one percentage point tolerance on probability mass. All vector cosines exceeded 0.99. Reusing the prompt calculation changed some individual picks. Both versions failed the same three [decision checks](controls/decisions.json).

The two laboratory repeats come from the same study. They add no independent donors. We have seen the earlier assay results, and overlap with pretraining is possible. This is a test of one way to use the model. The [85% result](BRONCHIAL.md) used measurements from other treated cells with a different set of genes and pairs.

## Reproduce the test

20 December 2026 · [Plan](CONTROL_PLAN.md) · [Prompts and signed predictions](https://github.com/difflabai/copd-perturb-gan/tree/cdb7e7befd146dda642812f76d0ad5c3aadbf473/research/treatment/current_v17/controls) · [Locked lists](https://github.com/difflabai/copd-perturb-gan/blob/7b55b6882ffc7a1e8c4e7c5de46037828667a9fa/research/rounds/2026-12-20-control-cells/picks.json) · [Every model check](controls/summary.csv) · [All pairs](controls/pairs.csv.gz) · [Picks with exposure checks](controls/results.csv) · [Ten at a time](controls/ten.csv) · [Numerical checks](controls/calls.csv)

Use the [bronchial setup](BRONCHIAL.md) from this directory. Point NEURON to the [Alzheimer’s repository](https://github.com/difflabai/alz-perturb-gan/tree/becef8281aeb6b451bc3d5056203eec9e2a9ddb6) for the earlier compound list. The second command verifies the archived predictions without a GPU. To repeat inference on the same hardware add `--cache` and a fresh private directory to that command. Exact numeric replay requires the [recorded environment](controls/predictions.json).

```sh
export PYTHONPATH=..:../trial_effects
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
python -B control_inputs.py "$GEMMA" "$H" --check
python -B control_forward.py "$GEMMA" --check
python -B control_choices.py --check
python -B control_eval.py "$H" --check
python -B control_chart.py --check
python -B -m unittest test_control_cells
```
