# Does better airflow mean easier daily life?

**Airflow alone didn’t tell us how much relief people felt.** We paired airflow and breathing-related quality of life in **47 of 81 studies**, covering **20 drugs**. With aclidinium, the group on treatment could blow out more air in all three studies below. Our improved ParticleGAN model predicted about two points of relief each time. The reported difference ranged from 0.71 points worse to 4.22 better.

**What we would do.** Keep the breathing questionnaire in a follow-up trial. For a candidate such as [empagliflozin](METABOLIC.md), measure flare-ups requiring treatment as well. We cannot tell from an airflow change alone whether people will feel better or avoid hospital. This check found no new treatment.

![Three aclidinium comparisons at 24 weeks. Airflow improved each time. Against placebo, daily health scores improved by 4.22 points in AUGMENT and 2.90 in AVANT, but were 0.71 worse in ACLIFORM.](../../../docs/linked.svg)

## One drug, three answers

All three trials enrolled people with moderate to severe COPD and at least 10 pack-years of smoking. We compared aclidinium alone with placebo at 24 weeks using the 400 microgram study arms. Airflow is the difference in the volume blown out in the first second. We reversed the questionnaire score so positive numbers favor treatment. The chart uses the model trained with a little added variation. These examples were selected after review.

| Trial at 24 weeks | Airflow | Our forecast | Reported daily health | People with a serious event, drug vs placebo |
| --- | ---: | ---: | ---: | ---: |
| [AUGMENT](https://pmc.ncbi.nlm.nih.gov/articles/PMC4213545/) | +101 mL | +2.02 | +4.22 points | 17/337 vs 12/332 |
| [ACLIFORM](https://pmc.ncbi.nlm.nih.gov/articles/PMC4273456/) | +117 mL | +2.18 | −0.71 | 16/385 vs 12/194 |
| [AVANT](https://clinicaltrials.gov/study/NCT03022097?tab=results) | +134 mL | +2.37 | +2.90 | 21/266 vs 21/269 |

The placebo group improved by 6.51 points in ACLIFORM and by 2.22 in AUGMENT. The groups taking aclidinium improved by 5.80 and 6.44 points. That difference in the placebo groups helps explain why the comparisons diverged. The ACLIFORM interval allows harm or benefit (−3.15 to +1.73). AUGMENT reported P < .001. AVANT reported +0.3 to +5.5 with nominal P = .031. The four-point threshold for an individual response answers a different question. These trials cannot determine an individual's response, the effect of quitting smoking or long-term safety.

[Matched arms and visits](linked/pairs.csv) · [Original tests](everyday/results.csv) · [Smoking and disease severity](everyday/population.csv) · [Harms](everyday/harms.csv)

## Why the model struggled

The two measurements pointed the same way in 41 of 47 studies. That is a weak test because **all 47 airflow differences favored treatment**. Simply predicting some benefit every time also gets 41 directions right. We asked the harder question of how much relief people reported.

A large apparent airflow difference in [one astegolimab study](https://clinicaltrials.gov/study/NCT03615040?tab=results) compared end values from just 8 versus 5 people. The groups already differed by 490 mL at baseline. The [published analysis](https://pubmed.ncbi.nlm.nih.gov/35339234/) gives 40 mL after adjustment. We kept the original extraction and repeated training without that trial. Error fell from **1.68 to 1.56** points. A straight line through zero scored **1.27** on the same reduced test. Limiting scoring to 42 studies with larger, similarly sized groups also left a simple rule ahead, 1.42 versus 1.58 points.

[How we chose the 47 studies](LINKED_REVIEW.md) · [All exclusions](linked/review.csv) · [Refit without the small trial](linked/refitted.csv)

## Did ParticleGAN improve the forecast?

Error is the average miss in St George’s Respiratory Questionnaire points. Adding a little variation reduced error by **15%**. It also cut the average disagreement between the two runs from 0.38 to 0.10 points. Against the closest real studies the smoothed model still missed by an extra 0.020 points (95% interval +0.006 to +0.036). **Keep the simpler estimate.**

| Approach | Average error, lower is better |
| --- | ---: |
| Similar real trials | 1.408 |
| Straight line through zero | 1.957 |
| Straight line with an intercept | 1.866 |
| No difference | 2.384 |
| Average of training drugs | 1.812 |
| ParticleGAN v17, half the training drugs | 1.724 |
| **ParticleGAN v17, original test** | **1.677** |
| ParticleGAN v21, same budget | 1.660 |
| Straight line through v17 generated pairs | 3.548 |
| v17 with the training data choosing when to stop | 1.669 |
| v17 with a different hidden layer activation | 1.858 |
| v17 with direct distances throughout the prototype update | 1.539 |
| v17 with only the first distance fixed | 1.556 |
| v21 with only the first distance fixed | 1.537 |
| **Released v17 with smoothing** | **1.428** |
| Original v17 with the measurements unpaired | 1.956 |
| Smoothed v17 with the measurements unpaired | 1.792 |

### How we tested it

We kept every trial of a drug together and took turns leaving out one of four groups. The model learned two related measurements from the other drugs. Given the first measurement for a drug left out, we averaged the second measurement among similar generated examples. We used the same rule on real training examples. The [original test](LINKED_PLAN.md) gives each drug equal weight and asks for at least 10% less error than the strongest simple method, with both runs ahead, a paired interval excluding zero and worse results after breaking the link. No version established that advantage. Uncertainty comes from 10,000 resamples of fixed drug errors. Training sets overlap and these intervals do not include retraining or the uncertainty within each trial.

* The model learned a [known relationship](linked/synthetic.csv) in a test with artificial data. With the real trials, **4 of eight** original v17 fits retained less than a tenth of the usual variation in at least one measurement at the end. We tested [when to stop](LINKED_REPAIR.md) and [why repeated observations matter](LINKED_DISTANCES.md). Adding noise of one tenth of a training standard deviation on each axis avoided this loss in **all eight** fits. That is a training choice. It adds no new patients.
* We traced a separate rounding problem to the first calculation of distances between examples the model uses as reference points. Exact duplicates can appear slightly different. The [proposed fix](https://github.com/HyperGAN/ParticleGAN/pull/766) at least doubled the starting variance in 3 of eight regular v17 fits. The [one-call comparison](LINKED_INITIAL.md) used a local change to the 0.19.1 release. Other than the explicitly marked distance tests we used the published package. The [paired results](linked/initial_paired.csv) show both versions.
* We already knew the trial reports. The original split preceded fitting. The additional methods came after inspecting problems with the first results. This new test uses clinical trial summaries only. Our separate CellGemma work uses gene predictions. Neither method estimates individual benefit from these data.

[Every original forecast](linked/trials.csv) · [All methods](linked/errors.csv) · [Learning curves](linked/learning.csv) · [Timing](linked/repair_errors.csv) · [Smoothing](linked/dist_errors.csv) · [First distance](linked/initial_errors.csv)

## Reproduce the comparison

[Inputs](https://github.com/difflabai/copd-perturb-gan/commit/ca55546b3ffdf9cd00f03c5bc601bcfd11b9b846) · [First forecasts](https://github.com/difflabai/copd-perturb-gan/commit/a85fbb27021c5cb2e3ad77a66a56a1e7481a6e4c) · [Timing forecasts](https://github.com/difflabai/copd-perturb-gan/commit/7b35ffbc82146440596449dfd0f6a50f6a249693) · [Distance and smoothing forecasts](https://github.com/difflabai/copd-perturb-gan/commit/5896f297c4749f8f86474c102160c6b6e1fc81ff) · [One-call forecasts](https://github.com/difflabai/copd-perturb-gan/commit/c5301743ed4d05f2a963b7eec9d6341b9f441750)

Use the [active environment](RELEASE.md) with Python 3.11 in this directory. We used the [Alzheimer’s settings](../formulation.active.json), two seeds, 3,000 updates per run and 4,096 generated examples at each saved step. The 112 training runs include controls and exact replays. There are still only **47 trial comparisons for 20 drugs** in the main test. To check from the committed files, run

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
for script in linked_fit linked_exclude linked_eval linked_repair linked_repair_eval linked_distance linked_distance_eval linked_initial linked_initial_eval
do
    python -B "$script.py" --check || exit 1
done
python -B linked_distance.py --check --replay
python -B -m unittest test_linked test_linked_repair test_linked_distance test_linked_initial
```

For the technical control set `W` to the verified 0.19.1 wheel and run `python -B linked_control.py "$W" --check`. With the matching [trial snapshot](EVERYDAY.md) in `DATA`, run `python -B linked_data.py "$DATA" --check`. To reproduce training from the saved pairs, give each script a separate empty cache directory, then verify the outputs. The model draws are deterministic in our recorded environment. Different libraries and hardware may affect the last digits.

```bash
set -e
cache=$(mktemp -d)
for spec in fit:32 exclude:8 repair:32 distance:24 initial:16
do
    part=${spec%:*}
    count=${spec#*:}
    python -B "linked_$part.py" "$cache/$part" --wheel "$W" --index $(seq 0 "$((count - 1))")
    python -B "linked_$part.py" "$cache/$part" --check
done
```
