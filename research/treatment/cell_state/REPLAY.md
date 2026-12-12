# Replay the cell-state comparison

Set `LUNG`, `BONE` and `NEURON` to the roots of the three treatment PRs. Use [the COPD versions](../requirements.txt) in Python 3.11, with [ParticleGAN 0.18.0 and ALZ Unified v17](../MODELS.md). The models are described in the [shared protocol](PROTOCOL.md). Use separate Python processes for each command. The main numerical replay uses the archived profiles and vectors. It needs no GPU, clinical registry access or new screening data.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
cd "$LUNG/research/treatment/cell_state"
python -B -m unittest test_state test_ranks test_choices
python -B encode.py --check
python -B features.py
python -B score_state.py
python -B decision.py
```

The first check reconstructs prompts and verifies the archived representations, recorded as raw bfloat16 bits. It checks the digest, prefix behavior and prompt order. The prediction script refits from the archived vectors and checks every choice. The comparison checks the chosen lists against the same assay labels used for [the RNA comparison](../lincs/REPLAY.md). The last step also checks the PNG, which depends on local Matplotlib and font versions. The study lock precedes these evaluations. Run without `--write` to check the files.

For the upstream calculation, [replay each project's models](../current_v17/README.md) with the full RNA data. From this same directory, run the first two commands below once per project with its own repository root and reconstruction data directory. The remaining commands use Google's [CellGemma E4B revision](https://huggingface.co/google/cellgemma-e4b/tree/6212145e0131d3744171739ea5232afc6aaa7c76) through the Hugging Face cache. Use an empty directory outside all repositories for the GPU cache. The archived run used an RTX A6000, one prompt at a time. Reproducing the bfloat16 vectors byte for byte may depend on the GPU and software.

```sh
python -B states.py "$PROJECT_ROOT" "$DATA_ROOT"
python -B ranks.py "$PROJECT_ROOT" "$DATA_ROOT"
python -B study.py
python -B encode.py --device cuda:0 --smoke
python -B encode.py --device cuda:0 --cache "$VECTOR_CACHE"
```

## What is being predicted?

For each of 609 drug and concentration combinations including blanks across projects, we stored two 2,560-element vectors under four profiles. Across all **2,436 forward passes**, changing the expression list never changed the vector just before the source genes. Each comparison here uses the vector at the end of the prompt, or the pre-source control. The vector after reading the entire prompt can change with a different ordering of the same genes. These are internal representations, separate from the expression profiles obtained by generating tokens and decoding them.

For each drug subtract the corresponding blank, then subtract the reference state under the same drug and blank correction. Compare cosine similarity between drugs in these difference vectors. The primary rule uses half this similarity and half chemical similarity. Refit on whole chemical families, excluding every relative of the query, and check the family graph before the RNA intersection. No model gets assay outcomes for a held family as an input feature. The observed first-run controls require screening every compound.

The [learning curves](learning.csv) average 20 common training subsets below full size. [Intervals](intervals.csv) resample whole chemical families in pairs across methods 10,000 times, conditional on the fitted rankings. Omit draws without positives only when calculating average precision. The location of each data file is the same in each PR. [Slot identities](slots.csv), [profile lengths](norms.csv), [per-readout errors](errors.csv), [nearest compound omissions](performance.csv), [family deletions](omitted.csv) and [matched RNA controls](matched.csv) allow separate checks. `chance.csv` gives post hoc uniform sampling without replacement. The predeclared rankings and advancement tests are unchanged.
