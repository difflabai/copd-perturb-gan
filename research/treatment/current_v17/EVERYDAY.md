# Did the picks make breathing less of a burden?

**No new use emerged.** On our earlier [airflow test](TRIALS.md) four of four picks beat placebo. We asked a different question this time. Did treatment make breathing less of a burden in daily life? We ran new rankings for that question. They have different drugs and trials. We can’t carry the four earlier successes across.

**None of our picks passed twice.** Only one of 18 drugs with a second trial passed both tests. That result depended on which analysis we used. [Compare the 18 pairs](RECOVERY.md)

**No. Revefenacin fell from second to fifth of 25.** The new list missed the one favorable breathing result. Two other picks lacked a usable statistical comparison. [Compare both directions](SECOND_GENE.md)

![One possible benefit in four picks with either method. The two lists share revefenacin and the same two missing tests.](../../../docs/everyday.svg)

### A result that changes when we ask how sure we are

We found one lead in four picks either way. **Revefenacin** is already used in COPD. Our fixed comparison was the 88 microgram arm of two [12-week trials](https://pubmed.ncbi.nlm.nih.gov/30974049/). The [US product](https://www.dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=6dfebf04-7c90-436a-9b16-750d3c1ee0a6) is 175 micrograms. A response means an improvement of at least four points on the St George’s Respiratory Questionnaire.

| Trial | Responded on drug | On placebo | Extra responders per 100 assessed, crude 95% interval | Adjusted odds ratio, nominal 95% interval |
| --- | ---: | ---: | ---: | ---: |
| [First, ranked](https://clinicaltrials.gov/study/NCT02459080?tab=results) | 70/148 | 46/136 | +13.5 (+2.0 to +24.4) | 2.1 (1.1 to 3.8) |
| [Second](https://clinicaltrials.gov/study/NCT02512510?tab=results) | 67/145 | 54/140 | +7.6 (−3.8 to +18.8) | 1.4 (0.8 to 2.5) |

The first [reported interval, Table 3](https://www.accessdata.fda.gov/drugsatfda_docs/nda/2018/210598Orig1s000SumR.pdf#page=18) cleared our screen. **Neither passed the trials’ formal test** after accounting for the other outcomes (adjusted P = 0.8045 and 0.7346 in [Table 8](https://www.accessdata.fda.gov/drugsatfda_docs/nda/2018/210598Orig1s000StatR.pdf#page=28)). Taking this nominal result off both lists leaves each with zero. We keep the original score visible.

About a third of starters lacked a reported response. We checked this [after ranking](everyday/missing_responses.csv). Counting every missing response as no improvement gives +11.0 and +6.8 per 100 starters. Assigning all unknown outcomes against the drug or all in its favor gives ranges of −23.9 to +41.2 and −26.2 to +36.1. Those are limits on what missing data allow, separate from sampling uncertainty. We use registry flow counts of 209 placebo starters in the second trial. The review table header lists 208. Both use 140 assessments.

The trials required a history of at least ten pack-years. They don’t establish a specific benefit after quitting. Serious events were reported for 10/212 vs 14/209 and 11/205 vs 7/209. A [separate 175 microgram trial](https://clinicaltrials.gov/study/NCT05046795?tab=results) favored the drug by 4.9 points on the mean score. Serious events affected 14/129 vs 11/128. The dose and measure differ. This can’t replicate the 88 microgram response test.

### What about the other picks?

* **Umeclidinium** replaced **ensifentrine**. Both comparisons left room for no effect. The [umeclidinium difference](https://clinicaltrials.gov/study/NCT02184611?tab=results) was −3.03 points (−6.15 to +0.10). [Ensifentrine](https://clinicaltrials.gov/study/NCT04542057?tab=results) also had a small difference.
* **Tadalafil** and **indacaterol** appear on both lists. We couldn’t score the exact comparisons. The [veterans study](https://pmc.ncbi.nlm.nih.gov/articles/PMC9053004/) was restricted to people with pulmonary hypertension. Only 16 and 10 contributed to the [12-month medians](https://clinicaltrials.gov/study/NCT01862536?tab=results). Three deaths preceded drug exposure. For [indacaterol](https://clinicaltrials.gov/study/NCT01727141?tab=results) we found arm means, but no matching statistical test even in the [European results](https://www.clinicaltrialsregister.eu/ctr-search/trial/2012-003346-32/results). The combination inhaler answers a different question.

A useful follow-up would be the **same symptom measure, dose and background care** in people who have quit, with outcomes after withdrawal. Keep [serious flare-ups with losartan](../direct_trials/README.md) as a separate question. These results do not show repair of damaged lungs.

## Did ParticleGAN improve the choices?

**It didn’t find an extra positive trial.** We kept Google’s [CellGemma](https://huggingface.co/google/cellgemma-e4b/tree/6212145e0131d3744171739ea5232afc6aaa7c76) fixed. One list used measured tissue. For the other we used [ParticleGAN 0.19.0 with mixed labels](LABELS.md) to model the tissue. We ranked how far each predicted drug response pointed away from the disease pattern. The fixed prompt level lets us compare predictions. It tells us nothing about a useful or safe dose.

| Rule for choosing 4 drugs from 25 | Possible benefit | Did not clear the test | Couldn’t score |
| --- | ---: | ---: | ---: |
| ParticleGAN with CellGemma | 1 | 1 | 2 |
| Measured tissue with CellGemma | 1 | 1 | 2 |
| Largest trials | 0 | 1 | 3 |

Three of four drugs overlapped. Both unresolved drugs appear on both lists. The only exchange was one unsuccessful test for another. **Even if we knew every missing answer**, ParticleGAN would still tie this comparator. We let each shared drug have only one outcome in [these bounds](everyday/paired.csv). The result applies to these fixed lists. More data on different drugs could change which method works best.

* Across the 25 small molecules, 1 passed the stated test and 16 were unresolved. Picking 4 at random would retrieve at least one known positive 16% of the time. We gave no credit for unknowns and kept their count visible.
* Removing trials in either earlier review leaves seven drugs and zero positives in four picks. None of the four picks had the questionnaire as its primary outcome. See the [secondary outcome checks](everyday/sensitivity.csv).
* A second ranking used protein targets. Of 27 mapped drugs, 21 had a target measured in tissue. This method got **0/4**, with 3 unresolved. The best comparison got 0/4. The pools overlap. Don’t add these counts to the structure comparison.

## How much evidence did we recover?

We searched 493 [protocols](everyday/screen.csv) and kept **81 trials**. The registry supplied 21 aligned statistical tests. Matching reports filled 21 gaps. We could score 42 comparisons. 23 passed and 19 did not. **39 remain unresolved.** We retained 12 unadjusted intervals as checks only. Subtracting two reported group averages cannot supply a missing adjusted test.

To give each drug one chance we took its largest eligible trial, leaving **34** drug records, 2 positive, 12 below the threshold and 20 unresolved. Other trials let us look for repeats. 59 of the 81 trials appeared in earlier reviews. We didn’t train on outcomes, but we know parts of the literature and some studies could be in model training data. This is a retrospective test.

The patient question is whether breathing interferes less with life in people with COPD. Use the St George’s Respiratory Questionnaire (SGRQ or SGRQ-C) total, after at least 12 weeks, favoring lower. If only responders are available, require an improvement of at least four points and favor more responders. A mean difference of four points or an extra five responders per hundred is our larger-effect screen. This is a research choice. The [individual change threshold](https://pubmed.ncbi.nlm.nih.gov/17136966/) and a between-group mean are different quantities. Report smoking requirements, eligibility for flares, background treatment and marker selection where available. Don’t extrapolate to former smokers without evidence.

A positive means a favorable prespecified comparison with a nominal two-sided P below 0.05 or a 95% interval excluding no effect when a test wasn’t available. The [plan](EVERYDAY_PLAN.md) allowed secondary measures. Multiple tests, selective reporting, missing outcomes, harm or a small effect can all change the interpretation. We didn’t combine scales, impute trial success or count model repeats as people. We found **no new treatment** that met our conditions for follow-up. Don’t use these rankings to change care.

<details>
<summary>Review the records, comparisons and replay steps</summary>

* We saved the [rules](https://github.com/difflabai/copd-perturb-gan/commit/9039d93cfb8a1f03909826b0004fd607bda30f3b), [trial set](https://github.com/difflabai/copd-perturb-gan/commit/fc97f608ad9eceb90b48c8b9da838a616c071491) and [ranks](https://github.com/difflabai/copd-perturb-gan/commit/fe61f6e11be0850b556173de2c2e4ab50e66bf6b) before extracting this outcome set. Each [trial](everyday/protocols.csv) has a [review](everyday_review.csv), [group description](everyday/population.csv), [result selection](everyday_choices.csv), [test and source](everyday/results.csv) and [serious events](everyday/harms.csv). Review numbers start at one within protocol or results separately. Zero means unmatched. Read the notes before using pooled or incomplete safety data.
* [All ranks](everyday/ranks.csv) · [Scores](everyday/scores.csv) · [Methods](everyday/methods.csv) · [Shared targets](everyday/dependence.csv) · [Molecule choices](../../rounds/2026-12-20-everyday-structure/picks.json) · [Target choices](../../rounds/2026-12-20-everyday-target/picks.json). CellGemma made 234 [drug and blank predictions](everyday/forecast.json), including tissue and blood.
* [Every comparison](everyday/comparison.csv) · [Paired estimates](everyday/paired.csv) · [Decision](everyday/decision.csv). We kept lists fixed in 5,000 resamples of related drugs, linking shared targets including complexes. An interval describes variability in credited hits against the best comparator in each resample. Repeated families can contribute more than one copy of a pick. This is separate from refitting a model or reranking slots. [Ties and omissions](everyday_compare.py) are reported even when they hurt the result.
* Use the [model environment](README.md) with the [COPD repository](https://github.com/difflabai/copd-perturb-gan) as `LUNG`, the [Open Targets](../human_targets/README.md) 26.09 directory as `TARGETS` and the pinned CellGemma snapshot as `GEMMA`. Set `PROTOCOLS` to the parent of the `copd` directory of [15 December protocol records](everyday/source.json) and `CACHE` to the directory containing the results cache and registry version. The [18 December snapshot](everyday/reports.csv) includes hashes. The [downloader](everyday_collect.py) accepts `--download` for a separate working cache. Live changes require a new version. Run from this folder. To regenerate the predictions use `--check` instead of `--inspect` with matching hardware and model files.

```sh
export PYTHONPATH=..:../trial_effects
python -Bu everyday_screen.py "$PROTOCOLS" --check
python -Bu everyday_infer.py "$GEMMA" --inspect
python -Bu everyday_rank.py --check
python -Bu everyday_population.py "$PROTOCOLS" "$CACHE" --check
python -Bu everyday_read.py "$CACHE" --check
python -Bu everyday_compare.py --links --check
python -Bu -m unittest test_everyday_rank test_everyday_results test_everyday_report
python -Bu everyday_sensitivity.py "$CACHE" --check
python3 everyday_chart.py --check
```

</details>
