# Reproduce the human target comparisons

Use Python 3.11 with [the analysis requirements](../requirements.txt). Set `LUNG`, `BONE` and `NEURON` to the roots of COPD PR 120, osteoporosis PR 120 and Alzheimer’s PR 166. Set `GEMMA` to the local [CellGemma E4B](https://huggingface.co/google/cellgemma-e4b) snapshot directory named `6212145e0131d3744171739ea5232afc6aaa7c76`. The checks require the archived model outputs, tokenizer and Tahoe decoder. Use the [model audit](../MODELS.md) for the ParticleGAN checkpoints. [Reconstruction](../current_v17/FULL_RNA.md) describes the upstream foldwise checks.

Use two distinct directories outside the repositories for `TARGETS` and `DECEMBER`. The downloader uses [Open Targets release 26.09](https://ftp.ebi.ac.uk/pub/databases/opentargets/platform/26.09/output/) and [26.12](https://ftp.ebi.ac.uk/pub/databases/opentargets/platform/26.12/output/) for a separate mapping audit. Files are hash checked. With the working directory here, run the following.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B resources.py --with-loci
python -B rank_targets.py
python -B genetics.py
python -B clinical.py
python -B provenance.py
python -B resources.py --december
python -B check_mapping.py
python -B vintages.py
python -B -m unittest test_targets test_vintages
```

The normal commands verify the tables and frozen selections. Use `--write` only to regenerate a comparison in a separate checkout. The [independent SQL queries](MAPPING.md) use DuckDB 1.4.4. They do not need Python packages or any of the model results.

- [Input definitions](resources.py) include exact disease identifiers, lead symbols and comparison rules. The extra labels cover related traits. [Open Targets](https://platform-docs.opentargets.org/evidence) supplies direct evidence and [ChEMBL](https://platform-docs.opentargets.org/target/drugs) supplies mechanisms through Open Targets. Keep their data attribution and terms when reusing extracts.
- [Ranking](rank_targets.py) checks the revision and prompt configuration and replays 180 short decodes across the three projects. It retains one common gene universe per disease and keeps signed contrasts alongside the magnitude scores. [Model files and checksums](model_inputs.csv) cover the local project. The [selection audit](eligibility.csv) includes genes outside the intersection.
- [Genetics](genetics.py) evaluates the original selection and locks the second ranking. [Clinical checks](clinical.py) use that fixed ranking. [Evaluation](benchmark.py) implements the chromosome resampling, tie handling, average precision and predeclared decision rule. A missing record counts as a retrieval miss.
- [Phenotype audit](provenance.py) adds a source-label check after the main comparisons. We used all eligible `studyLocusId` values to link to credible sets and then studies. This is an explanation of possible errors in a benchmark. We never retuned a model to this audit.
