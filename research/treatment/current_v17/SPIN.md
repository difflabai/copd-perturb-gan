# Can a second lab tell us which drugs to pursue?

**The COPD model performed close to chance in a second blood study.** In a test on 128 drugs, ParticleGAN’s search matched the right drug over a rival 51.6% of the time. A simpler rule got 54.3%. Real blood data from another lab helped on a smaller set. No drug passed the blood screen.

The useful finding is that **real blood measurements carry information across labs**. Guessing the right name is only the first step. We also asked whether the labs agreed on which drugs moved gene activity away from the pattern associated with COPD. We found little agreement. We have **no new treatment lead** from this test.

![On 128 drugs the search scored 51.6% and the best simpler rule 54.3%. On 14 drugs, using blood measurements from another study scored 70.9%. A guess scores 50%.](../../../docs/spin.svg)

## What did the search learn?

We trained on **86 drugs** measured in an earlier blood study, keeping every family related to the new study out. For each drug we compared 16 ways to predict its effect. We asked [ParticleGAN 0.19.0](https://github.com/HyperGAN/ParticleGAN/releases/tag/v0.19.0) for better combinations of those predictions. After fixing our choices, we opened the second lab’s measurements. For each sample, could we pick the right drug over one rival? We averaged across all possible rivals. Half right means guessing.

| Method | Training comparison | Second lab, same 128 drugs |
| --- | ---: | ---: |
| ParticleGAN search | 65.24% | 51.55% |
| Best starting choice | 65.24% | 51.55% |
| Generated choices only | 65.24% | 51.55% |
| Small random changes | 65.24% | 51.55% |
| Simple fitted weights | 64.98% | 52.91% |
| ParticleGAN blood profile with CellGemma, directly measured genes | 50.16% | 46.75% |
| Same pair with more genes | 50.05% | 48.92% |

Neither fit beat its starting point. The search kept the unmodified measurements from other cell types (LINCS), using the smaller gene panel. On new drugs, subtracting the training average on the broader panel did better.

* **Accuracy on new drugs** was 51.55% (95% interval 46.4% to 56.8%). Against all 127 alternatives at once the right drug came first 7 times out of 128. Guessing would give about one such match. The two accuracy questions have different baselines.
* **Compared with the strongest simpler rule**, the difference was −2.74 percentage points (paired 95% interval −10.52 to −0.76). The best rule here is the highest observed comparator on this set. It would need fresh data before use.
* **In the same batch**, 125 drugs had eligible rivals. We got 52.9% right over one rival. Shuffling drug labels within nine batches gave P = 0.148. The interval and this comparison both leave room for chance.
* With **more cells required**, the score was 50.1% on 119 drugs. Using resting cells gave 55.9% on 65. Each uses a different subset. All checks are in the [score table](spin/scores.csv).

## A test with real measurements at both ends

For 14 of those 128 drugs we could replace the predictions with measurements from three donors in the first lab. On those same 14 drugs the model search scored **62.6%**. The actual blood measurements scored **70.9%** (family interval 52.1% to 90.4%). 4 of 14 came first against all the other drugs. This subset is small and selected for coverage.

We checked this apparent strength **after seeing the result**. Removing any three drugs left at least 60.0% correct against a rival. Only 12 drugs had rivals from the same batch, in groups of nine and three. Comparing those separately gave 78.1%. Of 2,177,280 possible within-batch labelings, 4,303 scored as well or better. That narrows the explanation. It cannot make up for missing dose and donor information. See the [checks](spin/overlap_checks.csv) and [exact count](spin/overlap.json).

## Does the order we care about carry over?

We went back to the two blood studies. For this question we could add two drugs without the required LINCS data. We ordered all **16** by how strongly their RNA changes opposed the difference between groups in [GSE324136](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE324136). Positive correlation means the labs tend to put the same drugs first. Zero means little agreement. We repeated the calculation within batches on the 12 eligible drugs.

| Reference in the first lab | Rank correlation | Within batch | One-sided shuffle P |
| --- | ---: | ---: | ---: |
| Each donor’s own control, main test | 0.141 | −0.025 | 0.5467 |
| Control average for the plate | −0.218 | −0.012 | 0.5288 |
| ParticleGAN disease pattern, own control | 0.118 | −0.175 | 0.7096 |

Only lapatinib pointed the desired way for all three people with both controls. It pointed the other way in both checks in the second lab. No drug cleared even the sign check in both labs.

These are [sign checks](spin/direction_drugs.csv) using all shared genes. Each split of the second lab’s controls reuses the same drug wells. Only [the original screen](BLOOD_DRUGS.md) requires a change above noise and adequate cell share. A lung result would still need a change in airway or alveolar function with tolerable exposure. See the [exposure estimates](blood/second/exposure.csv).

We also checked each of the 16 individual forecasting methods across the **128** drugs, with each prediction and observation on the same genes. **None passed.** The strongest within-batch P with the primary disease pattern was 0.0552. We required 0.05 divided by 16 (0.003125), positive agreement after dropping any family and matching direction with each half of the controls. [All results](spin/direction.csv) · [Decision checks](spin/direction_checks.csv) · [Predictions](spin/direction_forecasts.csv.gz).

<details>
<summary>Study design, sources and replay</summary>

**One external dataset across all three projects.** Each project tests a different gene panel on the same drugs and wells. These are not independent replications. The clinical value of the underlying blood pattern is itself [uncertain](BLOOD.md). A drug could be easy to recognize because of stress or other changes that would be undesirable.

* Our [identity plan](SPIN_PLAN.md) was [committed](https://github.com/difflabai/copd-perturb-gan/commit/4af4a2ff10a955d54c6594381fda872e1edfe9ef) before looking at external RNA. We fixed the [weights](https://github.com/difflabai/copd-perturb-gan/commit/e8136f63564c20cb0067886e4fdd1e4840cf629d), [numerical rules](SPIN_SCORING.md) and [predictions](https://github.com/difflabai/copd-perturb-gan/commit/d4608ca21b6fe06b6b5d22a0cba6c2a0c2dc3bea) before scoring. We planned the exploratory [direction follow-up](https://github.com/difflabai/copd-perturb-gan/commit/30a75da6b39f3e7d2108c7a3fd93d40f8f1e1ca2) after the recognition result and before scoring disease direction. Prior studies are public. Model pretraining overlap is possible.
* During review we replaced a pattern for matching salt names with a list of suffixes. This changed the source fingerprints. We checked the 503 names, selected compounds, prompts and forecasts against the original lock. No predictions or scores changed.
* Source data from Jiang, Chen and Thomson, [drug profiling raw counts, CaltechDATA](https://data.caltech.edu/records/2cjss-wgh69), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We summed counts in myeloid cells and calculated comparisons by drug. [Study](https://pubmed.ncbi.nlm.nih.gov/42127893/) · [GEO](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE327727). Across ten batches we used the authors’ labels for 912 wells, including 130 controls. Of [503 names](spin/names.csv), 174 agreed on one structure in two catalogs, 166 had an eligible stimulated measurement, and 128 across 101 linked families had matching LINCS data. This is a name match. The raw counts don’t certify structures, individual concentrations or donor identities.
* [131 wells and 26,394 cells](spin/samples.csv) contributed to the primary result. We pooled controls by batch and stimulation, then weighted drug wells equally. We aligned 4,204 [genes](spin/panel.csv), including 524 measured directly in LINCS. The extended panel also contains inferred LINCS values. [OP3](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE279945) used 1 µM for 24 hours. We selected [2,928 LINCS profiles](spin/levels.csv.gz) at 0.8–1.25 µM and 24 hours. The second blood study also used 24 hours. Its concentration could differ. We can’t infer how many independent people it represents.
* For the [training selection](spin/weights.csv) we fit transforms on other compound families. With 28, 56 and 86 drugs the best retained search scores were 60.54%, 62.98% and 65.24%. Those scores selected the weights. Only the external scores test their transfer. We sent the top 24 of 256 starting combinations to two [Unified v21](LABELS.md) fits per size, 1,200 steps each. [Both seeds](spin/search.csv) and [raw proposals](spin/search) are retained. We also evaluated random and local proposals and nonnegative least squares. No weights changed after opening the external data.
* We ran 516 [CellGemma prompts](spin/forecast.json), including matched blanks, using [separate passes](BLOOD_INFERENCE.md). We give tied drug pairs half credit. Intervals use 5,000 resamples of drug families with predictions and alternatives fixed, choosing the strongest rival anew on each resample. Identity tests used 999 shuffles plus the observed assignment. Direction used 9,999. See [pairwise wins](spin/by_drug.csv.gz), [top credit](spin/top.csv.gz), [paired differences](spin/gains.csv) and the [identity decision](spin/decision.json).
* Start with the [blood drug setup](BLOOD_DRUGS.md), using its external cache as `BLOOD_CACHE`. Set `TARGETS` to Open Targets 26.09. Place `drug_profiling_raw_counts.h5ad` from CaltechDATA in a private directory `XTRA` outside the repository. Run the commands below from here. Add `--extract` on the first run of both `spin_extract.py` and `spin_observe.py`. For a fresh GPU replay use `--refit --check` with training and replace `--inspect` with `--check` in inference on matching hardware.

```sh
export PYTHONPATH=..:../trial_effects
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
python -Bu -m unittest test_spin
python -Bu spin_screen.py "$XTRA" --check
python -Bu spin_extract.py "$XTRA" --check
python -Bu spin_train.py "$BLOOD_CACHE" --check
python -Bu spin_infer.py "$GEMMA" --inspect
python -Bu spin_predict.py "$BLOOD_CACHE" "$XTRA" --check
python -Bu spin_observe.py "$XTRA" --check
python -Bu spin_score.py "$BLOOD_CACHE" "$XTRA" --check
python -Bu spin_stress.py "$BLOOD_CACHE" "$XTRA" --check
python -Bu spin_direction.py "$BLOOD_CACHE" "$XTRA" --check
python -B spin_chart.py --check
```

</details>
