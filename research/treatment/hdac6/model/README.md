# The model missed the large step in airway transport

**Keep the measured transport comparison. Do not choose a concentration for compound 21 from RNA.** In [primary airway cultures](../functional/README.md), most of the increase in ACY-1083 transport came between 1 and 10 µM. The prespecified ParticleGAN direction on the CellGemma responses favored 1 µM. The measured basal-cell direction and a simple increasing-concentration rule both recovered the observed ordering. All three concentrations came from one compound in one study. We knew those outcomes before inference.

[Pre-run protocol](PROTOCOL.md) · [Sensitivity plan](WHOLE.md) · [All scores](priorities.csv) · [Checks](checks.csv) · [Decision](decision.csv)

| Nominal ACY-1083 | Observed bead speed, % of unchallenged control | Conditional v17 score | Measured direction score | Exact level identified in held generations |
| --- | ---: | ---: | ---: | ---: |
| 0.1 µM | 14.9 | −0.03910 | +0.00186 | 12/12 |
| 1 µM | 24.5 | +0.00294 | +0.00797 | 5/12 |
| 10 µM | 72.7 | −0.02250 | +0.01007 | 8/12 |

The scores are cosines toward a healthier basal-cell profile. Their magnitude has no speed or exposure units. The challenged vehicle mean was about 8.7%. The functional evidence supports protection during challenge. It cannot establish recovery of prior damage. The [original study](https://doi.org/10.1371/journal.pone.0266310) included four people with COPD and smoking histories. The analysis of [plotted points](../functional/measurements.csv) preserves the available count for each endpoint.

## Where the prediction broke down

* In [eight checks](checks.csv), using all runs then leaving out each of three seeds or four input profiles, v17 recovered all three ACY-1083 orders only once. The direct contrast did this seven times. The full run got two and three pairwise orders right respectively. Only the direct comparison matched the ordering of quercetin and triciribine in that run. Reconstructing the full transcriptome still put 1 µM first for conditional v17. The separate fits ranked ACY-1083 correctly in the full run but missed some omissions. The top-100 decline score recovered the ordering throughout. A single known series gives that rule no superiority over the increasing-exposure baseline.
* The [generation test](retrieval.csv) identified 74 of 96 exposures when all eight were possible. Within each molecule, both 0.1 µM levels were recovered in every run. Only **26 of 48** assignments at 1 or 10 µM were correct across both molecules (13 of 24 per drug). The remaining assignments usually confused these two levels. Strong recovery of the low level conceals uncertainty right where the transport difference was largest. This test checks model repeatability only.
* All [120 sequences](decoding.csv), including 24 blanks, reached the 8,192-token cap. Only 46 of 96 drug draws moved farther from the blank average than the gap between blanks. HDAC6 itself is [absent](coverage.csv) from all four top-thousand inputs and fitted marker sets. No projection here measures target engagement.

For compound 21 the two references favored different levels and neither supplied a stable increasing order. There is **no corresponding transport measurement**. Its [separate chemical evidence](../README.md) still justifies testing whether similar target engagement yields similar function with preserved epithelial integrity. The practical discriminators are the free exposure in airway tissue, a functional response in comparable differentiated donor cultures and harms. An RNA prediction cannot supply any of these.

## Replay

Use the shared [bone driver](https://github.com/difflabai/osteoporosis-perturb-gan/tree/research/treatment-focus/research/treatment/ffar4/model), the [treatment dependencies](../../requirements.txt) and the [frozen model inputs](inputs.csv). From the bone driver directory, set `NEURON` to the Alzheimer’s checkout, `AIRWAY` to the COPD checkout and run the following commands. The driver uses the same ParticleGAN 0.18.0 Unified v17 profiles and checks the [CellGemma revision and prompt hashes](prompts.csv).

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B run_probes.py "$NEURON" "$AIRWAY" basal --plan
python -B run_probes.py "$NEURON" "$AIRWAY" basal
python -B -m unittest test_probes test_whole
```

Use `--generate --device cuda:1 --write` on the second command in a fresh output directory to produce missing draws and derive new tables. The replay uses the archived draws. It never uses another seed or profile as an additional person.
