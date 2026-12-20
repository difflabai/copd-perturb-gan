# Can we use reversal of smoke effects to choose a COPD treatment?

**We wouldn’t use this score on its own.** ParticleGAN learned a smoke response that repeated in cells from all three donors left out of training. But smoke exposure and established COPD generated different patterns. The same inhaler comparison even pointed in opposite directions depending on which pattern we used.

![ParticleGAN learned a smoke response. The COPD model switched from weakly negative on 839 genes to weakly positive on 11,980.](../../../docs/smoke.svg)

## What did the medicines do?

We took paired measurements from [earlier treatment studies](AIRWAY.md) and checked the same genes for the two models. A positive number means a shift toward the unexposed or non-COPD pattern. This measures the direction of gene activity. It is neither a percentage nor a clinical effect.

| Treatment and comparator | People | Toward unexposed | Toward no COPD |
|---|---:|---:|---:|
| [Budesonide added to formoterol vs formoterol](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE162120), 12 weeks | 16 vs 20 | **−0.125** (−0.160 to −0.025) | **+0.407** (+0.136 to +0.484) |
| [Fluticasone vs placebo](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE36221), six months | 37 vs 16 | +0.222 (+0.129 to +0.255) | +0.281 (+0.053 to +0.366) |
| [Azithromycin vs placebo](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE119314), sputum | 11 vs 13 | +0.012 (−0.087 to +0.102) | −0.052 (−0.216 to +0.147) |
| Same azithromycin study, blood | 11 vs 11 | +0.051 (−0.004 to +0.090) | +0.057 (−0.035 to +0.109) |

The table uses 839 common genes for the inhaler studies and 830 available in the azithromycin study. The 95% ranges resample people within each treatment group and the same strata as the [earlier comparison](AIRWAY_PLAN.md). The two azithromycin sample types overlap in participants. These are known comparisons and the ranges do not include uncertainty from training.

**How much did the genes matter?** For budesonide the smoke score moved to +0.013 (−0.067 to +0.089) with all 11,979 shared genes. The COPD score stayed positive at +0.299. A simple mean smoke response changed from −0.133 to +0.018 too. Fluticasone remained positive on 11,476 genes, at +0.236 for smoke and +0.435 for COPD. This check gives no basis to favor one inhaler over another. The two trials used different comparisons, tissue samples and times.

**What about quercetin?** In [eight donors](../basal/README.md) the RNA shift opposed smoke in all eight on both panels, averaging +0.098 and +0.080. The COPD score averaged −0.017 and −0.020. All treated samples shared a plate column, with all controls in another. Reprocessing seven identical untreated samples gave mean smoke scores near zero (+0.000 and +0.007) but cannot isolate the [column effect](../basal/checks/README.md). We would use the [separately measured barrier change](../basal/function/README.md) as a reference and ask for direct mucus transport and barrier measurements in independent smoking-injured airways. RNA alone cannot establish repair or improved breathing.

## Did training work?

We tested changes in [airway cultures](https://doi.org/10.1371/journal.pone.0287809) from **three healthy nonsmokers**, two adults and one child. No one in this experiment had COPD. There were 54 measurements including three repeats, three days and two conditions. We retained donor identity and held out an entire donor at a time. Here is agreement with that person’s change at day 21. Both directions in this check run from exposed to control.

| Trained on | Genes | Adult 1 | Child | Adult 2 | Mean |
|---|---:|---:|---:|---:|---:|
| Smoke, days 7 and 14 | 839 | +0.388 | +0.463 | +0.470 | +0.440 |
| Smoke, all three days | 839 | +0.398 | +0.585 | +0.529 | +0.504 |
| Smoke, all three days | 11,980 | +0.519 | +0.592 | +0.517 | +0.543 |
| COPD training samples | 839 | −0.130 | −0.037 | −0.002 | −0.056 |
| COPD training samples | 11,980 | +0.055 | +0.057 | +0.038 | +0.050 |

On 839 genes, **the direct mean scored +0.512 and the compressed data +0.513** for the smoke task. The two ParticleGAN seeds averaged +0.501 and +0.507. On the full set, the simpler methods scored +0.546 and +0.547. Training worked, but generating cells did not improve on those references. On the primary panel, an exact two-sided test over all eight donor sign changes gave 0.25, the smallest possible value with three people. We saw the same change of sign for the COPD task using the direct mean (−0.046 to +0.056). Neither model cleared the [rule for using it to rank drugs](SMOKE_PLAN.md).

## How to verify

We used [ParticleGAN 0.19.0](https://github.com/HyperGAN/ParticleGAN/releases/tag/v0.19.0), Unified v21, [both labels in each update](LABELS.md), equal donor weighting, 12 fits and two seeds. Within each fold, the other two donors determined the 256 variable genes, eight components and projection. We verified that changing the held person’s readings did not change training inputs. The 14,097 symbols came from [GSE220900](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE220900). No treatment arm was used in the exposure fit.

[Locked model directions](https://github.com/difflabai/copd-perturb-gan/blob/4bb961c0530ad58bd21b757ffa194a14eb78a122/research/treatment/current_v17/smoke/lock.json) · [Individual donors](smoke/donors.csv) · [Time and training checks](smoke/comparisons.csv) · [All drug comparisons](smoke/trials.csv.gz) · [Processing controls](smoke/control.csv)

Use the pinned environment and DATA, AZ and DISARM inputs in the [airway replay](AIRWAY.md#reproduce), the [basal cell matrices](../basal/README.md#replay) under DATA and the [worksheet](https://ftp.ncbi.nlm.nih.gov/geo/series/GSE220nnn/GSE220900/suppl/GSE220900_Project469_DESEQ.xlsx) as WORKBOOK. Set LUNG, BONE and NEURON to the absolute checkout paths as in [the shared study](THREE.md). From this directory run

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=""
export PYTHONPATH=..:../trial_effects
python smoke_data.py "$WORKBOOK" --check
python smoke_fit.py --check
python smoke_eval.py "$DATA" "$AZ" "$DISARM" --check
python smoke_chart.py --check
python -m unittest test_smoke test_airway
```

Use smoke_fit.py with --refit --check to retrain and compare the weights.
