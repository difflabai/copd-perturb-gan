# Reproduce the smoking-related COPD pilot

Run from the repository root with Python 3.11. The local environment is available at `.venv/bin/python`. A clean installation needs a CUDA-enabled PyTorch build for CellGemma. The CPU analyses and saved-checkpoint replay use the same environment. The original run used PyTorch 2.14.1+cu130 and an RTX A6000 for the Google model. The frozen local ParticleGAN wheel and the PyPI 0.10.0 wheel contained identical Python source in all 93 modules. The drug panel contains the PubChem identifiers and exact molecular structures. [Requirements](requirements.txt) · [Chemical structures](data/compounds.csv)

```bash
python3.11 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
source .venv/bin/activate
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python scripts/fetch.py
python scripts/primary.py
python scripts/atlas.py
python scripts/adams.py
python scripts/bulk.py
python scripts/train.py
python scripts/duration.py --workers 6
python scripts/holdout.py
python scripts/duration_summary.py
```

The acquisition manifest pins 13 public inputs by URL, byte count and SHA-256. `fetch.py --verify-only` checks the local copies. GEO sometimes republishes series matrices with revised metadata and HGNC updates its orthology table. A digest mismatch requires reviewing and versioning the new source before reusing these results. The four human cohorts and the mouse experiment retain their source terms. [Input manifest](data/sources.json)

The next commands reproduce the drug predictions and figures. The Google model downloads to the Hugging Face cache at revision `6212145e0131d3744171739ea5232afc6aaa7c76`. Select a GPU with enough free memory. For a fresh prediction run use a clean checkout or supply a separate output directory with `--out`. A rerun verifies each existing batch's prompt digest and inference settings before reusing it. GPU libraries and quantization can affect sampled genes across hardware. The committed raw prefixes support exact rescoring without GPU access. [Official CellGemma model card](https://huggingface.co/google/cellgemma-e4b)

```bash
python scripts/cellgemma.py --device cuda:0 --nf4 --batch-size 4
python scripts/score.py
python scripts/sensitivity.py
python scripts/mouse_check.py
python scripts/figure.py
python scripts/verify.py
```

`scripts/compounds.py` can refresh chemical structures from PubChem. Review changes against the committed panel before rerunning inference. The three original 300-update runs per fold are under `models/at2/` with the training-only gene panels, principal-component loadings and scaling factors. The duration confirmation stores the selected and terminal weights under `models/duration/`. Each sample is an eight-dimensional cell-expression summary in that fold's standardized principal-component coordinates. The model supports COPD and smoking-exposed control conditions.

```bash
python scripts/sample.py --fold 0 --seed 11 --condition copd --count 32
```

The lung-function models store feature names, preprocessing, target scaling and both layers' weights under `models/fev1/`. The replay checks reconstruct predictions from these arrays. They also reload each generator, reproduce held-out donor energy scores and rescore the drug panel from the retained CellGemma outputs.
