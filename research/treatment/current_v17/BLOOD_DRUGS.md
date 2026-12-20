# Did any drug pass in all three blood donors?

**No COPD lead.** Nine drugs cleared the RNA threshold in one person. None repeated in a second person. Even before checking cell counts, there was no winner for a model to find.

**What can we use?** Measurements from other cells helped us tell drugs apart. The same measurements were poor at predicting whether a drug opposed the COPD pattern. We’d require a result in damaged airway tissue that improves mucus clearance while preserving the protective barrier.

[All 141 results](blood/assay.csv) · [Our original ten choices and competitors](blood/picks.csv) · [What we know about exposure](BLOOD_LEVELS.md)

## What happened to the drugs?

In [one blood-cell experiment](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE279945), 121 drugs had enough cells to compare and 20 did not. **Zero of 121 passed.** We tested whether a drug pushed genes away from the pattern associated with disease. The donors provided cells. They were not patients in a treatment trial.

| Same test in all three people | Drugs |
| --- | ---: |
| At least 20 myeloid cells per drug and matched control | 121 |
| Opposed the blood pattern beyond control noise | 0 |
| Also moved in that direction vs all controls pooled | 0 |
| Also kept at least 80% of the matched control’s myeloid share | 0 |

None of the three people passed the first RNA threshold for prednisolone or GSK256066. The [amount in blood](BLOOD_LEVELS.md) briefly reached the test level in a prednisolone study. The inhaled drug’s blood levels were far lower. Blood alone can’t rule out a local airway effect. Raising the minimum to 50 cells, using the earlier cell labels or switching to T cells produced no passes.

**A noisy check.** Even comparing solvent with solvent, [52 of 112 comparisons](blood/second/control_summary.csv) missed the three-person cell-share bar. These comparisons reuse the same wells. Using all eight controls on each plate changed [24 of 121 cell-share decisions](blood/second/stability.csv), with 36 passing either way and only 24 passing both. Cell proportions can change through sampling, other cells changing or cell loss. They don’t measure survival.

We used 1 µM for 24 hours. Of the 121 compounds, 47 matched our original list by structure and 8 were within its lower estimate of free drug in blood. Across [all three medicine lists](blood/second/exposure.csv), eight were within that estimate, 40 exceeded the available estimates and 73 lacked one. A brief blood peak can’t establish active exposure in the cells.

## Can the models even tell the drugs apart?

![Matching drugs in pairs on 107 shared drugs. Chance 50%, ParticleGAN and CellGemma 50.7%, another lab 63.9%, the other two donors 72.5%.](../../../docs/blood-drugs.svg)

Given a measured response in one donor, we compared the forecast for that drug against each other drug. A correct match means the right one came closer. We counted ties as half, then averaged across drugs and donors. **50% is chance.** We used 524 genes measured in both studies. The last row needs two measurements of the same drug in the same lab.

| Source of the prediction | 107 drugs at similar amounts | 32 at the same amount |
| --- | ---: | ---: |
| ParticleGAN + CellGemma | 50.7% | 50.5% |
| Measured blood + CellGemma | 50.9% | 52.5% |
| Compressed blood + CellGemma | 51.2% | 52.0% |
| [Other lab, different cells](blood/second/levels.csv.gz) | 63.9% | 58.1% |
| Other two blood donors | 72.5% | 68.2% |

The other lab measured drugs at 0.8 to 1.25 µM for 24 hours. It helped identify drugs in all three donors (66.4%, 63.3%, 62.0%). But its average rank correlation with the **direction we wanted** was 0.009 on those genes. Zero means no consistent ordering. The 32-drug comparison also changes which drugs are included. It can’t isolate the effect of concentration.

Using [all 121 and the full blood panel](blood/recognition.csv), ParticleGAN with CellGemma got 51.5% and other donors got 71.4%. Drugs stayed in the same wells across donors. Restricting rivals to the same row or column still gave the other donors at least 68.5% in every comparison. Of the forecast methods, only CellGemma with the tissue profile stayed above chance on both tests. [Plate checks](blood/second/layout.csv) cannot rule out effects of a fixed position.

## Did ParticleGAN improve the choices?

**A zero-pass test can’t compare rankings.** Even a perfect selector would find zero in ten. The [clinical transfer test](BLOOD.md) also fell short. We retained all decisions and measured how well the scores ordered the continuous RNA response.

| Training study | ParticleGAN + CellGemma | Plus the other lab | Best starting weights | After ParticleGAN search | Simple local search |
| --- | ---: | ---: | ---: | ---: | ---: |
| GSE324136 | −0.131 | −0.104 | −0.007 | −0.007 | −0.011 |

These are rank correlations on the 107 shared drugs. Higher is better. In GSE324136, 0 of ten ParticleGAN runs improved the training score. Small random changes around the starting points improved 5 of ten. The final ten choices stayed the same. No method advanced.

<details>
<summary>How we kept the comparison fair</summary>

We used the [published release](https://github.com/HyperGAN/ParticleGAN/releases/tag/v0.19.0), Unified v21 and the [mixed training loop](LABELS.md). Every ranking faced the same measured disease direction. We subtracted a no-drug forecast from each [CellGemma](https://huggingface.co/google/cellgemma-e4b) prediction, using [full, uncached passes](BLOOD_INFERENCE.md). Its training includes LINCS. This is a retrospective comparison with some prior data overlap.

To search for combinations, we split [LINCS](https://doi.org/10.1093/nar/gkac328) cell lines for 100 compounds and tried to predict one half from the other. In each of five folds, whole chemical families stayed out. We kept the best 24 of 256 initial combinations. ParticleGAN proposed 24 new combinations after 1,200 steps per seed. Only a strict improvement on the training criterion could replace the starter. All rankings and exposure rules were saved before opening the expanded blood assay.

[First plan](BLOOD_PLAN.md) · [Initial choices](https://github.com/difflabai/copd-perturb-gan/commit/9d4260be636eff1fea0466649471bc2e00733ba4) · [Second plan](BLOOD_SECOND_PLAN.md) · [Locked lists](https://github.com/difflabai/copd-perturb-gan/commit/3946c95e0e1f33f55b5b50dff1bc184f34daeab1) · [Controls plan](BLOOD_LAYOUT_PLAN.md) · [Checks on people](BLOOD.md)

[Scoring rule](BLOOD_RULES.md) · [Each drug and donor](blood/measured.csv.gz) · [All methods](blood/second/totals.csv) · [All attempts](blood/second/search.csv) · [Family resampling](blood/second/paired.csv.gz) · [What was possible](blood/second/attainable.csv) · [Other cell labels and T cells](blood/filters.csv)

</details>

<details>
<summary>Reproduce the results</summary>

Start in this directory with the [blood study setup](BLOOD.md) and [pinned packages](../requirements.txt). Use all three checkouts, setting `LUNG`, `BONE` and `NEURON` to the COPD, osteoporosis and Alzheimer’s roots respectively. Use the same external `OP3`, `GEMMA` and `CACHE` directories as that study. Point `LINCS` at the [verified input files](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/lincs/REPLAY.md). Keep all source data and count matrices outside Git.

```sh
export PYTHONPATH=..:../trial_effects
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
python -B blood_drug_chart.py --check
python -B -m unittest test_blood_bridge test_blood_outcomes
python -B blood_vehicle.py "$OP3" "$CACHE"
python -B blood_choose.py "$CACHE" --check
python -B blood_second.py "$CACHE" --prepare --check
python -B blood_bridge.py "$CACHE" --check
python -B blood_register.py --check
python -B blood_levels.py --check
python -B blood_vehicle.py "$OP3" "$CACHE" --measure
python -B blood_lab.py "$CACHE" --check
python -B blood_evaluate.py "$CACHE" --check
python -B blood_second_eval.py "$CACHE" --check
python -B blood_layout.py "$CACHE" --check
python -B blood_register.py --outcomes --check
BLOOD_CACHE="$CACHE" python -B -m unittest test_blood_outcomes
```

To repeat the inference itself, run `python -B blood_first.py "$GEMMA" --check` before choosing drugs. Use the [recorded GPU and software](blood/forecast.json) for exact comparisons. To repeat training of the weight search, add `--refit` to the `blood_bridge.py` check. The standard checks use saved vectors and proposals. The final count check uses an independent calculation of the disease scores and drug ranks.

</details>
