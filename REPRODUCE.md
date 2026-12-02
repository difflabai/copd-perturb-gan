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
python scripts/train.py --pilot
python scripts/conditional_checks.py
python scripts/independent.py
for arm in legacy native_fixed native_all; do
    python scripts/duration.py --arm "$arm" --workers 6
    python scripts/holdout.py --arm "$arm" --cohort atlas
    python scripts/duration_summary.py --arm "$arm"
done
for arm in legacy native_fixed native_all; do
    python scripts/holdout.py --arm "$arm" --cohort GSE171541
done
python scripts/compare_arms.py
```

For a new fit after preparing the cohort, `python scripts/train.py --workers 6` prepares the folds and trains the corrected all-cell model with nested duration selection. The explicit pilot flag above reproduces the historical comparison.

The acquisition manifest pins 23 public inputs by URL, byte count and SHA-256. `fetch.py --verify-only` checks the local copies. GEO sometimes republishes series matrices with revised metadata and HGNC updates its orthology table. Drugs@FDA updates its archive regularly. A digest mismatch requires reviewing and versioning the new source before reusing these results. The five human cohorts and the mouse experiment retain their source terms. [Input manifest](data/sources.json)

The next commands reproduce the drug predictions and figures. The Google model downloads to the Hugging Face cache at revision `6212145e0131d3744171739ea5232afc6aaa7c76`. Select a GPU with enough free memory. For a fresh prediction run use a clean checkout or supply a separate output directory with `--out`. A rerun verifies each existing batch's prompt digest and inference settings before reusing it. GPU libraries and quantization can affect sampled genes across hardware. The committed raw prefixes support exact rescoring without GPU access. [Official CellGemma model card](https://huggingface.co/google/cellgemma-e4b)

```bash
python scripts/cellgemma.py --device cuda:0 --nf4 --batch-size 4
python scripts/score.py
python scripts/sensitivity.py
python scripts/mouse_check.py
python scripts/figure.py
python scripts/verify.py
```

`scripts/compounds.py` can refresh chemical structures from PubChem. Review changes against the committed panel before rerunning inference. The three original 300-update runs per fold are under `models/at2/` with the training-only gene panels, principal-component loadings and scaling factors. The original duration confirmation stores its selected and terminal weights under `models/duration/`. New fits and the sampling CLI default to explicit EMPF diagnosis conditioning and fresh donor-balanced cells (`native_all`). The comparison arm `native_fixed` uses the same diagnosis conditioning with the pilot minibatches. Both store selected and terminal weights under `models/conditional/`. Pass `--arm legacy` to replay the previous duration-selected model. Each sample is an eight-dimensional cell-expression summary in that fold's standardized principal-component coordinates. The model supports COPD and smoking-exposed control conditions.

```bash
python scripts/sample.py --fold 0 --seed 11 --condition copd --count 32
```

The lung-function models store feature names, preprocessing, target scaling and both layers' weights under `models/fev1/`. The replay checks reconstruct predictions from these arrays. They also reload each generator, reproduce held-out donor energy scores and rescore the drug panel from the retained CellGemma outputs.

## Inference-first marketed-drug screen

After preparing the disease signatures and GSE171541 cells above, run the following from the project root. The committed compact FDA extract preserves ingredient names, eligible product IDs, routes and available pharmacologic classes. The discovery rule uses exact ingredient names. To regenerate that extract from the pinned FDA archive, use `python scripts/discover.py --refresh-market`. The two signed L1000 gene-set libraries are pinned in the acquisition manifest.

```bash
python scripts/discover.py
python scripts/compounds.py --discovery
python scripts/cellgemma.py --panel data/discovery_compounds.csv --rotate-positions --nf4 --batch-size 6 --out results/discovery/cellgemma
python scripts/discovery_check.py
```

The committed structures and raw Google model outputs allow replay of both scoring stages without contacting PubChem or running the GPU. Run the first and last commands above. The six compounds occupied each of the six batch positions once. [Discovery protocol](protocols/discovery.md) · [Pinned structures](data/discovery_compounds.csv) · [Decisions](results/discovery/decisions.csv)

## Randomized budesonide airway check

Run `python scripts/disarm.py` after preparing the two AT2 references, the committed discovery predictions and the three pinned DISARM and GENCODE files through `scripts/fetch.py`. The program matches pretreatment and post-treatment samples by participant, maps versioned identifiers against GENCODE v31 on GRCh37, and resamples participants within treatment arm. It writes individual changes, group differences, intervals and mapping coverage. [Frozen comparison](protocols/budesonide_trial.md) · [Group estimates](results/disarm/effects.csv)
