# Reproduce the comparison

Set LUNG, BONE and NEURON to the roots of the [COPD](https://github.com/difflabai/copd-perturb-gan), [osteoporosis](https://github.com/difflabai/osteoporosis-perturb-gan) and [Alzheimer’s](https://github.com/difflabai/alz-perturb-gan) checkouts. The shared chemistry kernels and matrix loader live in the lung project. Use Python 3.11 and the [analysis environment](../repurpose/requirements.txt). Run in this directory, with the archived vectors and no GPU.

```sh
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
python -B roster.py --check
python -B inputs.py --check
python -B fit.py --check
python -B evaluate.py --check
python -B -m unittest test_fit test_wider
sha256sum -c SHA256SUMS
python -B ../../build.py --check
```

## Inputs

* [Coverage](coverage.csv) follows the full source list through exact structural match, assay conditions, profile availability and line-specific dose limits. The [identity audit](identity.csv) is separate. A laboratory structure can be usable while its product mapping is disputed. No disputed identity inherits a human exposure. A numeric zero for the free blood estimate cannot establish a positive achievable level.
* The [RNA source](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/lincs/REPLAY.md) gives metadata and a processed matrix. Set LINCS to its cache and WIDE to a private scratch directory with 5 GB free for the subset. Run `python -B recover.py --cache "$WIDE/source" --extract --check` from COPD for the joint extraction. Run without `--extract` to recheck each project after extraction. The [accepted profiles](selected.csv.gz) keep each line’s nearest level, before removing distant lines. [Counts](amounts.csv) retain actual levels and sample sizes. RNA data come from other cell models. Measuring a response there need not tell us the direction of change in disease tissue.
* Google [CellGemma E4B](https://huggingface.co/google/cellgemma-e4b/tree/6212145e0131d3744171739ea5232afc6aaa7c76) is used for internal vectors, with [identical cell inputs](../cell_state/README.md) and the verified ParticleGAN fits. [Inference metadata](inference.json) records reused and new prompts. The blank is subtracted within state. Subtract the reference from each case. Use the prefix before either gene list as a control. The archived comparison uses unpadded single examples with no sampling. To rebuild them, use the original licensed model snapshot, a compatible GPU and `python -B vectors.py --cache "$WIDE/new-vectors" --device cuda:0 --check`. The inference code verifies an archived blank before saving new states. Hardware and software can change raw bfloat16 bits.

## Reading the results

The main pool is `near`. It includes only lines within a factor of two. `same drugs` keeps the same keys while adding more distant lines back to the profiles. `all` uses the unrestricted nearest profiles on the complete matched pool. `tight` allows a factor of 1.25. `exact` allows only the target. Any pool with fewer than ten test compounds shows coverage only. The identity sensitivity is `strict near`. Additional subsets rerank the stored predictions. The no-RNA lists can test many more compounds. They cannot be directly compared to lists with a smaller pool.

Use [training sizes](training.csv) and [results](results.csv) to compare matched budgets within a pool. Fraction denotes the share of eligible families used before holding out the query family. The fast block solution for kernel ridge excludes the entire held family from the product with the outcomes. The tests compare it to explicit refits and change held labels by large amounts. No training mean or fitted scale includes a held outcome.

[Average precision](intervals.csv) rewards earlier confirmed outcomes and omits unresolved measurements. Bootstrap intervals resample whole families and hold the learned scores fixed. [Top-five overlap](overlap.csv) counts identical structures. [Decisions](decision.json) apply only to the preselected combination. An adverse flag is a separate observation. The models do not estimate a person’s chance of benefit.
