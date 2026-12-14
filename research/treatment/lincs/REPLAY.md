# Reproducing the RNA comparison

Use the three treatment PRs together. The programs share the ranker in this directory. Put their local roots in `LUNG`, `BONE` and `NEURON`. Use Python 3.11 with [these versions](../requirements.txt). The fit uses CPU only. Limit BLAS to a single thread. Run the commands separately in fresh interpreters. All reported selections were saved before the comparison step. Run without `--write` to check the tables.

## Check the rankings from the summary profiles

After the result files are available on all three branches, the archived landmark vectors, summary features, and 230 simulated responses suffice. From the COPD repository, run

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
cd "$LUNG/research/treatment/lincs"
python -B -m unittest test_lincs test_response
python -B rank.py
python -B evaluate.py
python -B matching.py
```

In all scripts the names of the other projects refer to their repository roots. The exposure selection uses the same chemical split as [Cell Painting](../morphology/PROTOCOL.md) on the larger registry, with the family graph fixed before filtering by profile availability. Extra baseline measurements and previous growth outcomes are already public. The outcome comparison is retrospective.

## Audit the sources

For a full reconstruction use a separate writable cache with approximately 40 GB free. Set `LINCS` to its absolute path. The [public metadata](https://clue.io/data/CMap2020#LINCS2020) are verified against three SHA-256 digests in [catalogue.py](catalogue.py). [SigCom](https://doi.org/10.1093/nar/gkac328) supplies a second [public signature file](https://lincs-dcic.s3.amazonaws.com/LINCS-sigs-2021/gctx/cd-coefficient/cp_coeff_mat.gctx). It contains characteristic direction coefficients, including estimates for genes outside the landmark panel. The downloader supports resuming in the same cache. The reader checks the original multipart ETag over all 4,302 pieces, signature and gene keys, duplicates and dimensions.

```sh
mkdir -p "$LINCS"
base=https://s3.amazonaws.com/macchiato.clue.io/builds/LINCS2020
for item in compoundinfo_beta.txt geneinfo_beta.txt siginfo_beta.txt
do
  curl -fLS "$base/$item" -o "$LINCS/$item"
done
(cd "$LINCS" && python -B "$LUNG/research/treatment/lincs/fetch.py")
cd "$LUNG/research/treatment/lincs"
python -B catalogue.py
python -B extract.py
python -B signature.py
python -B generated.py
```

The last command needs the [pinned CellGemma checkpoint](https://huggingface.co/google/cellgemma-e4b/tree/6212145e0131d3744171739ea5232afc6aaa7c76) and Tahoe decoder available through the normal Hugging Face cache. It replays the saved blank and drug draws, checks the four unadjusted projections against the earlier results and centers within profile and repeat. Neither a decoder trained in Tahoe nor a characteristic direction in a LINCS cell line measures an actual response in a COPD donor. [The model card](https://huggingface.co/google/cellgemma-e4b) lists L1000 among the datasets. There is no guarantee that these RNA profiles were unseen in pretraining.

The comparison allows private recomputation from public data. No original expression matrix, cell image, patient row or checkpoint is redistributed in this folder.
