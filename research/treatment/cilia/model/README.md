# Can a cell-state score distinguish two exposures of the same drug?

This is a retrospective test with reported qualitative findings already known. The outcome is the reported fraction of multiciliated cells in primary nasal epithelium. A change in fraction can reflect other cells dying. Compare the measurements with the structural observations in the study before interpreting a choice. See the [design, patient risks and primary decision](../PROTOCOL.md) and [tie rule](ALLOCATION.md).

## What the model sees

The [eight exposures](panel.csv) enter the original COPD basal prompts in batches with two identical blank prompts. All four source gene lists include KRT5, TP63 and NCSTN, and three include NOTCH1. None includes FOXJ1, PSEN1 or PSEN2. The decoder has these three genes in the matched feature set. This permits a numerical comparison without establishing that the model sees enzyme expression. NOTCH2 is absent here. In [coverage.csv](coverage.csv), `in_v17` refers to the **earlier diagnosis** feature panel. The new paired directions are reconstructed over 23,623 symbols, including the FOXJ1 marker. The old and new directions are evaluated on the overlap with the decoder.

[Original input digests](inputs.csv) · [Prompt digests](prompts.csv) · [Concentration choices](ALLOCATION.md). Materially overlapping inputs include common participants and prior fits. The four profiles, three seeds and ten prompts per batch cannot substitute for the four drug comparisons.

## Replay

Use the [treatment packages](../../requirements.txt), the frozen Google snapshot specified by [the original generator](../../generate.py), and `NEURON` and `BONE` set to the roots of [the Alzheimer’s PR](https://github.com/difflabai/alz-perturb-gan/pull/166) and [the osteoporosis PR](https://github.com/difflabai/osteoporosis-perturb-gan/pull/120). The latter supplies the [shared decoding and direction checks](https://github.com/difflabai/osteoporosis-perturb-gan/blob/9ecd2ee/research/treatment/ffar4/model/run_probes.py). Use a local folder called `CACHE` outside the repository. From this directory run

```sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
for name in Semagacestat Nirogacestat RO-4929097 MK-0752
do
    curl -fsSL "https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/$name/property/Title,SMILES,InChIKey/JSON" -o "$CACHE/$name.json"
done
python -B cilia_inference.py "$NEURON" "$BONE" "$CACHE" --plan
python -B -m unittest test_choice
```

PubChem identifiers and full InChIKeys, including stereochemistry where specified, must agree with the SMILES parsed by RDKit. The plan verifies the four profile and three seed combinations before generation.
