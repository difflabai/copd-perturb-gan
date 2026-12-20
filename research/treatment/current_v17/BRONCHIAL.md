# Can we predict how airway cells will react to a medicine?

**We could recognize which drug a sample received. We still can’t choose a COPD treatment from that signal.** The whole RNA pattern matched drugs to their airway readings 85% of the time. Keeping just one ParticleGAN score dropped that to 57%. A second test showed we sometimes throw away useful proposals even when the model can generate them.

![Ten picks each. Full RNA found eight repeated positive readings, structure seven, our corrected first search four, the new search five and always taking a proposal eight.](../../../docs/bronchial.svg)

## Is any medicine ready for the next treatment study?

**None passed at two plausible amounts.** We could check 81 combinations of drug, concentration and screening series twice in human bronchial epithelial cells at 24 hours. There were 76 different names. These are lab repeats. They give no additional people with COPD.

| What had to hold in both readings | Combinations left |
|---|---:|
| RNA moved toward the comparison group in the measured airway data | 34 |
| ParticleGAN’s airway comparison agreed | 22 |
| Changing how we processed the data preserved the result | 18 |
| The result also held using current and former smokers separately | 10 |
| Within our estimate of a plausible free blood peak | 1 |
| Also held at a second concentration at least twice as far up or down | 0 |

Only five of 81 fell within the exposure screen before we considered response. Of the ten stable readings, eight had no peak estimate in this check. A missing exposure cannot exclude a medicine. The lung could also see a different concentration from blood. [Inspect each combination](bronchial/checks.csv)

* **Belinostat** at 0.1 µM was the one survivor. The weaker measured score barely crossed zero (+0.0017, ParticleGAN +0.0297). We have no second confirming amount or matching check of airway growth. This [intravenous lymphoma treatment](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=2e8ef36b-71fa-4492-a16f-577d5f7d111d) has serious blood cell risks. Its short plasma half-life further limits what we can infer from a day in culture. Set it aside.
* **Ibudilast**, a [medicine used in Japan](https://www.kegg.jp/medicus-bin/japic_med?japic_code=00006152), missed on both measures at 3 µM (−0.033 and −0.028). That concentration exceeds eleven times a [reported mean total plasma peak](https://pubmed.ncbi.nlm.nih.gov/19032723/) after conversion by [molecular weight](https://pubchem.ncbi.nlm.nih.gov/compound/3671), before allowing for [protein binding](https://pubmed.ncbi.nlm.nih.gov/19925385/). See [the earlier airway check](../clinical_overlap/AIRWAY.md). We can’t infer a clinical effect at a lower exposure.

We would want an independent test at measured airway exposure showing better mucus clearance with an intact barrier and preserved cell number. Moving RNA alone cannot demonstrate easier breathing or repair of lung damage.

## Where did we lose the signal?

**First we changed how much information we kept.** In [GSE306429](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE306429), we compared other cell types with bronchial cells. Imagine two drugs tested at the same concentration. Can we tell whether someone swapped the airway results? We compared the opposite replicate, matched series and concentration, and held on to all 285 comparisons between 72 names. A guess gets half right.

| What we kept from the other cells | Correct matches | 95% range |
|---|---:|---:|
| All 9,302 shared genes | 85% | 75–94% |
| Six directions using ParticleGAN | 69% | 55–82% |
| Six using simple compression | 66% | 52–79% |
| Six using measured data | 63% | 50–75% |
| One ParticleGAN disease direction | 57% | 44–68% |
| One measured disease direction | 56% | 44–67% |

Repeated layouts and shared procedures could help recognition. We then asked a different question. Among 80 combinations with all three source panels, 33 gave two positive measured airway readings. ParticleGAN and the direct comparison each found seven in ten picks. A recognizable drug can still move RNA the wrong way. [Design](BRONCHIAL_PLAN.md) · [Swaps](bronchial/identification.csv) · [All rankings](bronchial/summary.csv)

**Then we asked whether a search could carry the useful information across experiments.** We could link 72 combinations to structures. For each of the two series we learned only from the other, excluding overlapping chemical families. That left 20 or 45 examples to learn from. Each method could pick five in each series. By chance we expected about four hits in ten. All of these outcomes were already known when we started this diagnostic.

* We ran [Google’s CellGemma](CONTEXT.md) on four versions of the same question, including a ParticleGAN airway pattern. We combined those outputs with chemistry and measured gene responses. The [first search](BRONCHIAL_LEARNING.md) found four in ten, after [correcting three mixed-up feature names](CORRECTION.md) and rerunning all 72 fits. [Corrected results](prediction/evaluation.csv)
* **We fixed a misleading training comparison.** Leaving one drug out at a time changes the training average. Even with completely uninformative inputs, the resulting predictions can rank the labels backwards. We removed both families being compared from the same fit. We also tested weights that can combine a signal without reversing it. [Plan and controls](VOTE_PLAN.md)
* ParticleGAN 0.19.0 Unified v21 learned from the best 24 of 64 starting combinations of 16 weights. After 1,200 steps, none of the four main searches beat the starting score on training examples. Keeping the starting winner found **five** hits in ten. Always taking the best generated proposal found **eight**, including five that survived the stricter processing and smoking checks. Full RNA alone also got eight. Chemistry got seven.
* **Why we won’t switch on the strength of eight.** The proposals ordered a hit ahead of a miss 59% of the time (95% range 45–75%). Using one RNA repeat at a time, they got six hits each time. The retained rule got four and seven. Training on half the families changed the retained result to eight. These are small, related tests. We did not establish that the search, the generated inputs or CellGemma added value. [Full scores](voting/evaluation.csv) · [By series](voting/scores_by_series.csv) · [Paired differences](voting/contrasts.csv)

The ranges come from 10,000 resamples of whole drug names in the first test and chemical families in the later tests. They describe uncertainty with fixed predictions and cannot account for other labs or people. The next useful comparison would keep the whole response, test a new series and measure airway function alongside RNA.

## Reproduce the checks

Use the [treatment environment](../README.md) with ParticleGAN 0.19.0. From this directory set H to [the pinned aggregate](../clinical_overlap/PLAN.md), SRC to the local [source directory](../README.md) and GEMMA to the [pinned snapshot](CONTEXT.md). The committed scores and drug lookups support offline replay. The archive labels and source names don’t establish product identity.

```sh
export PYTHONPATH=..:../trial_effects
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B bronchial_predict.py "$H" --check
python -B bronchial_eval.py "$H" "$SRC" --check
python -B response_inputs.py --check
python -B response_forward.py "$GEMMA" --check
python -B response_fit.py "$H" --check
python -B response_eval.py --check
python -B vote_fit.py "$H" --check
python -B vote_eval.py --check
python -B bronchial_chart.py --check
python -B -m unittest test_response_identity test_mixtures
```

Add `--refit` to each fit command to repeat the optimization. The [original ranking lock](bronchial/lock.json), [corrected learning lock](prediction/lock.json) and [vote lock](voting/lock.json) identify the exact data behind these results. The [original treatment decisions](../../../README.md) stay unchanged.
