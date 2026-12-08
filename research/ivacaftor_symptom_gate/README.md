# Does sweat chloride identify who gets respiratory symptom relief on ivacaftor?

**Keep the symptom assessment even when sweat chloride barely changes.** In a randomized pilot involving people with COPD and chronic bronchitis, six of nine people in the paired figure reported at least a one-point improvement in breathlessness, cough and sputum at day 14. Only one of those six had a sweat-chloride drop of 10 mmol/L or more. The two measures were recorded at the same visit. Requiring that biomarker response for continued follow-up would discard five observed symptom improvements. [Published paired outcomes](paired_panel.csv) · [Decision rules and thresholds](biomarker_gates.csv) · [Original pilot](https://doi.org/10.1016/S2213-2600(16)30047-9)

![Paired day-14 sweat and symptom changes and independently reported two- and twelve-week arm means](sweat_and_symptoms.png)

## How much do the original figures support?

Solomon and colleagues randomized eight people to ivacaftor and four to placebo. Four were current smokers and eight were former smokers. The supplement's symptom panel contains seven active and four placebo records. Its joint symptom and sweat panel contains six active and three placebo symbols. The Breathlessness, Cough and Sputum Scale (BCSS) runs from 0 to 12, with lower scores indicating fewer symptoms. The one-point symptom cutoff and the illustrative ten-mmol/L sweat cutoff were frozen for this analysis. The latter has no validated COPD treatment-selection role. [Protocol and amendment](PROTOCOL.md) · [Peer-reviewed supplement](https://ars.els-cdn.com/content/image/1-s2.0-S2213260016300479-mmc1.pdf)

| Day-14 gate on the paired points | Retained symptom improvements / 6 | Missed improvements | Included without improvement |
| --- | ---: | ---: | ---: |
| Drop of ≥10 mmol/L | 1 / 6 | 5 | 0 |
| Drop of ≥5 mmol/L | 2 / 6 | 4 | 2 |
| Any drop | 4 / 6 | 2 | 3 |
| Keep everyone in symptom follow-up | 6 / 6 | 0 | 3 |

The strongest paired response was a 29 mmol/L sweat drop with a five-point symptom improvement. Another person improved three symptom points with zero measured sweat change. At a stricter two-point symptom cutoff, one of the two improved people would still be excluded by the ten-mmol/L gate. Excluding the large sweat responder and varying the symptom cutoff quantify how dependent the conclusion is on a single observation. [Threshold sensitivity](biomarker_gates.csv) · [Rank correlations and single-record omissions](influence.csv)

**Two symbols have conflicting treatment labels across figures.** The paired plot shows the (0, −3) sweat/symptom point on ivacaftor and the (−5.5, 0) point on placebo. A three-point improvement appears only under placebo in the symptom-only plot. The publisher's sweat-only plot places a near-zero change under placebo and the approximately −5.5 change under ivacaftor. Of 18 possible exchanges of one active and one placebo label, exactly one reconciles all paired sweat values within 0.3 mmol/L and makes the paired symptom counts a subset of each arm's symptom-only counts. Original patient records are needed to determine the true labels. The primary analysis uses the labels as printed. The sensitivity exchanges just those two labels. [All exchange tests](margin_checks.csv) · [Marginal sweat figure](https://ars.els-cdn.com/content/image/1-s2.0-S2213260016300479-gr1_lrg.jpg) · [Symptom-only values](symptom_panel.csv)

With the published labels the gate misses five of six active symptom improvers. With the possible exchange it misses four of five active improvers and the one placebo improver. Across all twelve randomized people, holding the nine pairs fixed permits five to eight missed improvements when the three missing joint outcomes vary freely. Even discarding the disputed links entirely, the separate marginals require at least three missed improvements in the active arm. The main sweat figure's three placebo values average approximately −2 mmol/L, while the trial text and registry report +2.0. We retained the plotted sign and the reported aggregate separately. [Missing-record bounds](missing_bounds.csv) · [Registered summaries](registered.csv)

## Did the held-out model rescue the biomarker?

**ParticleGAN gave no reliable advantage over the observed response rate in the assigned arm.** With the labels as printed, every active participant in the paired figure improved and every placebo participant had stable or worse symptoms. Using only the other participants in the same arm classified all nine held-out people correctly. ParticleGAN made the same nine decisions, with less accurate probabilities and larger errors in the size of the symptom change. With the possible two-label exchange, ParticleGAN missed five of six improvements. It predicted the size of the changes more closely than either baseline under that exchange, but those predictions did not produce a reliable inclusion rule. [Whole-person results](accuracy.csv) · [Prespecified criteria](criteria.csv)

| Arm labels | Held-out method | Brier score ↓ | Mean absolute error in BCSS points ↓ | Missed improvements / 6 | Correctly identified nonresponders / 3 |
| --- | --- | ---: | ---: | ---: | ---: |
| Published | Same-arm rate and mean | 0.000 | 2.29 | 0 | 3 |
| Published | Ridge with sweat and arm | 0.059 | 2.46 | 0 | 3 |
| Published | ParticleGAN | 0.026 | 2.68 | 0 | 3 |
| Possible exchange | Same-arm rate and mean | 0.300 | 2.82 | 1 | 0 |
| Possible exchange | Ridge with sweat and arm | 0.391 | 3.61 | 2 | 0 |
| Possible exchange | ParticleGAN | 0.753 | 2.51 | 5 | 1 |

Four of the six observed improvements lay exactly at the one-point threshold. Rounding the generated continuous symptom changes to the plotted integer scale before classification reduced missed improvements under the possible exchange from five to one. Perturbing each sweat reading by ±0.1 mmol/L left the ensemble decisions unchanged. For either labeling, dropping the largest sweat response reversed the active-arm Spearman correlation from +0.34 to −0.35. In the published arm assignment the two individual model seeds missed zero and one improvement, respectively. Under the possible exchange they missed five and six. The primary and challenger settings produced identical stored model states and samples at each matched seed and holdout. [Threshold, seed and measurement sensitivities](accuracy.csv) · [Rank statistics](influence.csv)

We fitted one network for the assigned arm using the other people in each whole-person holdout. This left five active or two placebo people per treatment-specific fit. The inputs were the concurrent changes in sweat and BCSS. Training-fold scaling pooled both groups. We selected the nearest quarter of 4,096 generated draws to each held-out sweat change. Both arm-label versions used the same ALZ Unified v17 settings, seeds 22 and 251, 3,000 updates, and the current PyPI ParticleGAN 0.16.2 wheel. Model samples do not add to the nine participants. The study is retrospective, and the figures were already public when the diagnostic was designed. [Training](fit.py) · [ALZ settings](../replication_priorities/inputs/formulation.json) · [Frozen predictions](forecasts.csv) · [Individual errors](decisions.csv)

## Does the clinical signal transfer?

**The pilot predicted a symptom advantage that did not recur at 12 weeks.** The whole pilot symptom panel favored ivacaftor by 4.14 BCSS points. The model trained on the nine paired records forecast advantages of 4.87 points with the published labels and 3.82 with the possible exchange. In the independent trial of 40 randomized people, the registry reported mean changes of −0.6 with ivacaftor (n=29) and −1.2 with placebo (n=10). The active-minus-placebo difference was +0.60 points, with an approximate 95% Welch interval of −0.75 to +1.95 using the registered arm standard deviations. A forecast of zero treatment difference missed by 0.60 points, compared with 5.47 and 4.42 points for the two model forecasts. This is a retrospective comparison of arm means across different treatment durations. The later outcomes were public during study design. [Archived arm forecasts](external_forecasts.csv) · [External comparison](external_scores.csv) · [Independent trial registry](https://clinicaltrials.gov/study/NCT03085485?tab=results)

Ivacaftor increased measured mucus transport from 0.27 to 2.7 µm/s in smoke-exposed primary airway cultures in an earlier experiment. The independent COPD trial did not demonstrate faster whole-lung mucociliary clearance after 12 weeks. Its publication reported 18 participants with paired scans and 60-minute whole-lung values of 86% before and 88% after ivacaftor. The registry reports separate arm summaries and denominators at screening and day 84. Individual sweat and symptom pairs are unavailable for checking the rule in this trial. A cellular transport response therefore provides a functional comparator, while durable patient benefit from this selection rule remains unverified. [Airway experiment](https://doi.org/10.1371/journal.pone.0039809) · [12-week randomized trial](https://doi.org/10.1164/rccm.202407-1302OC) · [Registered measures and denominators](registered.csv)

Both trials used oral ivacaftor 150 mg twice daily. In the pilot, one participant discontinued after an exacerbation and the authors attributed no serious event to the drug. In the longer trial, seven active and three placebo participants temporarily interrupted treatment. Mean total plasma exposure over 12 hours was about 72% of the historical CF value. Baseline sweat chloride averaged 36.4 mmol/L in the later study versus 21.9 in the earlier ivacaftor cohort according to the later investigators. The difference in cohorts, exposure and duration limits interpretation of a cross-trial comparison. [Pilot report](https://doi.org/10.1016/S2213-2600(16)30047-9) · [Later clinical and exposure data](https://doi.org/10.1164/rccm.202407-1302OC)

## Replay

Run from this directory in the pinned COPD treatment environment with Poppler, Pillow, SciPy, pandas, scikit-learn and Matplotlib. The source commands download missing inputs, check hashes and compare the extracted values with the checked-in tables. The plotting and vector extraction use publicly available original figures. The numeric tables and model states are sufficient for an offline replay after the source check.

```bash
python -B source.py /tmp/ivacaftor-appendix.pdf
python -B margins.py /tmp/ivacaftor-publisher-figure.jpg
for record in 1 2 3 4 5 6 7 8 9; do
  for setting in primary challenger; do
    for seed in 22 251; do
      python -B fit.py "$record" "$setting" "$seed"
      python -B fit.py "$record" "$setting" "$seed" --swap
    done
  done
done
python -B forecast.py
python -B forecast.py --swap
python -B score.py
python -B transfer.py
python -B transfer.py --registry-dir /tmp
python -B figure.py
```
