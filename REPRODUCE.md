# Reproduce the COPD alveolar models

The current training and sampling CLIs default to the same Unified v17 formulation as ALZ. Use Python 3.11 and [current requirements](requirements.txt), run `python scripts/fetch.py` and `python scripts/primary.py` from the repository root, then run `python scripts/train.py --workers 6`. The repository supplies the original fold projections. Use `--verify` to reproduce every archived v17 array. Sample with `python scripts/sample.py --condition copd --seed 22 --count 4`. The [donor transfer study](research/alveolar_donor_transfer/README.md) gives the full evaluation commands.

## Historical smoking-related COPD pilot

Run from the repository root with Python 3.11. The local environment is available at `.venv/bin/python`. A clean installation needs a CUDA-enabled PyTorch build for CellGemma. The CPU analyses and saved-checkpoint replay use the same environment. The original run used PyTorch 2.14.1+cu130 and an RTX A6000 for the Google model. The frozen local ParticleGAN wheel and the PyPI 0.10.0 wheel contained identical Python source in all 93 modules. The drug panel contains the PubChem identifiers and exact molecular structures. [Requirements](requirements-reproduce-0.10.0.txt) · [Chemical structures](data/compounds.csv)

```bash
python3.11 -m venv .venv
.venv/bin/python -m pip install -r requirements-reproduce-0.10.0.txt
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

With the historical 0.10.0 requirements, `python scripts/train.py --arm native_all --workers 6` prepares the folds and fits the corrected all-cell EMPF model with nested duration selection. The pilot flag above reproduces the original 300-update comparison.

The acquisition manifest pins 28 public inputs by URL, byte count and SHA-256. `fetch.py --verify-only` checks the local copies. GEO sometimes republishes series matrices with revised metadata and HGNC updates its orthology table. Drugs@FDA updates its archive regularly. A digest mismatch requires reviewing and versioning the new source before reusing these results. The five human cohorts and the mouse experiment retain their source terms. [Input manifest](data/sources.json)

The next commands reproduce the drug predictions and figures. The Google model downloads to the Hugging Face cache at revision `6212145e0131d3744171739ea5232afc6aaa7c76`. Select a GPU with enough free memory. For a fresh prediction run use a clean checkout or supply a separate output directory with `--out`. A rerun verifies each existing batch's prompt digest and inference settings before reusing it. GPU libraries and quantization can affect sampled genes across hardware. The committed raw prefixes support exact rescoring without GPU access. [Official CellGemma model card](https://huggingface.co/google/cellgemma-e4b)

```bash
python scripts/cellgemma.py --device cuda:0 --nf4 --batch-size 4
python scripts/score.py
python scripts/sensitivity.py
python scripts/mouse_check.py
python scripts/figure.py
python scripts/verify.py
```

`scripts/compounds.py` can refresh chemical structures from PubChem. Review changes against the committed panel before rerunning inference. The three original 300-update runs per fold are under `models/at2/` with the training-only gene panels, principal-component loadings and scaling factors. The original duration confirmation stores its selected and terminal weights under `models/duration/`. The historical `native_all` arm uses explicit EMPF diagnosis conditioning and fresh donor-balanced cells. The comparison arm `native_fixed` uses the same diagnosis conditioning with the pilot minibatches. Both store selected and terminal weights under `models/conditional/`. Pass `--arm legacy` to replay the previous duration-selected model. Each sample is an eight-dimensional cell-expression summary in that fold's standardized principal-component coordinates. The model supports COPD and smoking-exposed control conditions.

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

## Expanded screen with OTC and peptide drugs

The frozen input catalog contains 355 distinct PubChem structures. Its source table records an NDC example and route, a separate exact-name Drugs@FDA OTC check, and the PubChem identifier and retrieval URL. To rebuild it from the dated sources, run `python scripts/expanded_catalog.py`. The structure table itself suffices for replay if PubChem or the FDA directory have changed. The two peptide CIDs resolved by FDA substance identity are tirzepatide (OYN3CCI6QE, CID 156588324) and vasopressin (Y4907O6MFD, CID 644077). The primary target check uses GtoPdb 2026.4 and records other human interactions separately when a primary target is unavailable. [Catalog](data/expanded_compounds.csv) · [Protocol](protocols/expanded.md)

```bash
python scripts/expanded_generate.py --device cuda:0
python scripts/expanded_score.py --stage screen
python scripts/expanded_null.py
python scripts/expanded_disarm.py
python scripts/expanded_generate.py --stage repeat --device cuda:0
python scripts/expanded_score.py --stage repeat
python scripts/expanded_generate.py --stage gate_repeat --device cuda:0
python scripts/expanded_score.py --stage gate_repeat
python scripts/expanded_calibration.py
python scripts/peptide_targets.py
python scripts/expanded_verify.py
```

The broad run used the same frozen CellGemma checkpoint and NF4 linear layers as the pilot. To share GPU memory with other workloads, the inference script reads the pretrained per-layer embedding rows from host memory and performs the original scaling in bfloat16. Batches and seed schedules are recorded with the prompt hashes. For the published run, base batches of six ran on two GPUs using `--shards 2 --shard 0` and `--shards 2 --shard 1`. The six supplemental structures ran with `--only-additions --batch-limit 3`. Smaller batches or different GPU libraries can change stochastic outputs. All three scoring stages, the permutation diagnostic and input verification replay the committed raw outputs without regenerating model responses. The ParticleGAN comparison samples 2,048 profiles per diagnosis for each selected network. The FEV1 sensitivity applies a signed change of one tenth of a training standard deviation per overlapping gene to each held-out COPD profile. It reports local model sensitivity in a cross-sectional predictor.

## Build the public research report

Build the treatment overview and replay its leaderboard with `python3 -B research/build.py`. The full 355-drug report is written in Markdown. The published HTML and figure are in `docs/`. From the repository root, run the following with Pandoc installed.

```bash
cp results/expanded/replication.png docs/replication.png
pandoc --from=gfm --to=html5 --standalone --metadata lang=en --metadata pagetitle='Screening 355 marketed drugs for smoking-related COPD' --css=report.css docs/REPORT.md -o docs/screen.html
```
