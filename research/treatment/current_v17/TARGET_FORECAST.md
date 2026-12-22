# Did we predict how much dupilumab helped?

**We predicted some relief with dupilumab and underestimated it in both trials.** The clearest reason to look closely at this existing treatment is the flare-up result. Across [two trials](https://pubmed.ncbi.nlm.nih.gov/39900091/), **36 in 100** people on dupilumab had at least one moderate or severe attack in a year, compared with **42 in 100** on placebo (338/938 vs 394/936). Both groups continued their inhalers.

## Who was studied?

Current or former smokers with at least 10 pack-years of exposure, reduced airflow, chronic productive cough and high blood eosinophils (at least 300 per microliter). They had at least two moderate attacks or one severe attack in the previous year despite treatment. [Trial details](RESPONDERS.md)

**Harms matter.** The [pooled safety tables](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=595f437d-2729-40bb-9c62-c8ece1f82780) recorded local reactions in 26 of 938 people on dupilumab and 6 of 934 on placebo. The trials disagreed on which group had more [exits for adverse events](COMPLETION.md). Neither trial established that damaged lungs grew back.

## How close was our forecast?

We gave the model each trial’s one-year change in airflow relative to placebo, **83 mL** or **61 mL**, along with a measure of how much the target gene’s RNA differed between lung tissue groups. We kept the breathing survey results for that family of drugs out of training. We reversed the survey sign so a positive number means better health.

![Breathing scores. Predicted 1.78 and 1.30 points, revised to 1.60 and 1.18. Observed 3.36 and 3.37. Second result uncertain.](../../../docs/target-forecast.svg)

The trial bars use the [BOREAS](https://clinicaltrials.gov/study/NCT03930732?tab=results) and [NOTUS](https://clinicaltrials.gov/study/NCT04456673?tab=results) group averages. **How many people felt a meaningful improvement?** About 8 more per 100 in BOREAS and 5 more in NOTUS crossed the four-point threshold. The second estimate allows no difference. In NOTUS, an earlier test in the [planned sequence](RESPONDERS.md) failed, so the average survey difference remains uncertain too. Fewer flare-ups is the more dependable finding.

## What the extra data bought us

Drug targets took us from 40 to **45 of 47** comparisons, adding dupilumab, astegolimab, itepekimab and tozorakimab. Compared with averaging similar studies, our model was closer for **13 of 18 medicines**. Its five misses were large enough to make it less accurate overall. One study had only **eight versus five** airflow measurements at the final visit. Generating more examples from those measurements cannot fix that mismatch.

**What changed after retraining?** We kept studies with enough people in both measurements and more similar group sizes. The two dupilumab forecasts moved closer to the reported numbers, to **2.87 and 2.11 points**. On all 16 medicines we could still score, airflow alone was more accurate on average.

**What to check next.** In a separate group with the same smoking history, prior attacks, inhalers and eosinophil range, pair airflow and survey changes from the same people. Check who has fewer treated attacks and who can do more in everyday life. Keep pneumonia, other serious events and study exits separate. The broader [inhaler comparison](MATCHED_EVIDENCE.md) asks a different question.

---

**What we tested.** We revisited published trials whose outcomes were already known. ParticleGAN learned from measured studies and generated examples for the first forecast. After seeing the errors we tried giving both sources equal weight in the final calculation. Neither approach cleared our threshold for a fresh validation study.

[Methods, controls and retest](TARGET_FORECAST_METHODS.md) · [Every forecast](target_forecast/mix/comparisons.csv) · [Earlier CellGemma structure test](MOLECULE_FORECAST.md) · [Back to the illustrated report](https://difflabai.github.io/copd-perturb-gan/#target-forecast)
