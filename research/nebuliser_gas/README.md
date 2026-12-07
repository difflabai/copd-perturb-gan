# Can a six-minute CO₂ reading rule out a later rise during COPD nebulisation?

**An early negative reading missed later CO₂ rises during oxygen-driven treatment.** In a blinded ward trial, 18/45 people receiving oxygen-driven bronchodilators had a transcutaneous CO₂ rise of at least 4 mmHg during treatment. Six were positive six minutes into the first treatment and ten six minutes into the second. Even if those two groups overlapped as little as possible, their readings would have missed at least **2 of the 18**. Depending on the overlap, they could have missed **8 of 18**. Choosing air to drive the nebuliser allows clinicians to titrate supplemental oxygen separately when it is needed. NICE recommends compressed air for nebulised therapy in people with COPD who are hypercapnic or acidotic. [Ward trial and supplement](https://doi.org/10.1186/s12890-018-0720-7) · [NICE recommendations 1.3.11–12](https://www.nice.org.uk/guidance/ng115/chapter/Recommendations)

## What the early readings missed

The trial randomized 90 people admitted for a COPD exacerbation. Mean smoking exposure was 39 pack-years in the oxygen arm and 51 in the air arm. Mean FEV₁ was about 35% predicted among those with spirometry. People requiring noninvasive ventilation, those with baseline transcutaneous CO₂ above 60 mmHg and those needing at least 4 L/min of supplemental oxygen to maintain the target saturation were excluded. Participants received two 15-minute nebulisations separated by five minutes. The threshold below is a rise from the original study baseline, including during the second treatment. [Eligibility, treatment and baseline characteristics](https://pmc.ncbi.nlm.nih.gov/articles/PMC6171193/)

| Oxygen arm, same 45 people | First treatment, minutes 6 and 15 | Second treatment, minutes 26 and 35 |
| --- | ---: | ---: |
| Positive at early reading | 6/45 | 10/45 |
| Positive at end reading | 13/45 | 14/45 |
| End-positive after early negative, using counts and 18 ever positive | 7–12 of 39 | 4–8 of 35 |
| End-positive after early negative, inferred from paired summaries | 8/39 (20.5%) | 6/35 (17.1%) |
| End-positive after early positive, inferred from paired summaries | 5/6 | 8/10 |

The article supplies paired differences and confidence intervals but does not release individual histories. Five people positive at both first-treatment readings reproduce its first interval and p-value. Eight positive at both second-treatment readings give −3.15 to 20.93 percentage points and p=0.148, compared with the printed −3.3 to 20.9 and p=0.15. These are reconstructions under a paired Wald calculation. The bounds above use the measured counts alone. Across all reported times, 8–12 of 39 people negative at minute six had a subsequent positive reading on oxygen. Both end readings together could have missed 0–4 of the 18. These schedule comparisons are post hoc. Neither stopping oxygen-driven treatment at six minutes nor changing monitoring frequency was randomized. [Possible paired tables](results.json) · [Bounds across measurement schedules](coverage.json)

![Threshold frequencies during two nebulisations and the arterial-to-transcutaneous comparison across trials](timecourse.png)

Shading marks the two nebulisations. The first panel shows the fraction positive at each measurement, and the second compares oxygen-minus-air mean changes. Each trial repeatedly measured the same participants. [2018 study](https://doi.org/10.1186/s12890-018-0720-7) · [1984 study, Table II](https://pmc.ncbi.nlm.nih.gov/articles/PMC1444033/)

## Did the model add anything?

ParticleGAN learned the first-treatment probability of a rise at minute 15 given the six-minute status. Across the two seeds, its primary estimates were 19.4% after an early negative and 83.2% after an early positive. Applying those probabilities to the second treatment gave a Brier score of 0.1466 on the paired-summary reconstruction. Lower is better. The first-treatment conditional proportions scored 0.1472, smoothed proportions 0.1474, carrying forward the early status 0.1778 and the overall first-treatment rate 0.2148. Different joint tables consistent with the measured counts favor smoothing or carrying the early status forward. The small advantage disappears under that uncertainty. These are repeated treatments in the same people. The model failed the prespecified advancement rule for selecting people who can forgo later assessment. [Protocol](PROTOCOL.md) · [Source-only forecasts](forecasts.json) · [Full scores and sensitivity](results.json)

## What replicated across trials?

In the earlier crossover study, seven people with chronic bronchitis/emphysema without CO₂ retention and nine with retention received both driving gases after stabilizing in hospital. At 15 minutes, the difference between changes in **arterial** CO₂ was 2.55 and 8.63 mmHg in those strata. Weighting by the 7:9 mix predicted 5.97 mmHg. The later ward trial observed 2.97 mmHg in its **transcutaneous** comparison (95% CI 2.36–3.59). The earlier mixture overpredicted all four comparable time points. Its mean absolute error was 2.14 mmHg versus 2.17 for predicting no difference. A separate 18-person stable severe COPD crossover trial found a 3.1 mmHg transcutaneous difference after two treatments (95% CI 1.6–4.5), close to 3.31 mmHg (2.70–3.93) in the ward trial. These checks support the direction of the group response. Baseline severity, technique and setting affect its magnitude. [1984 crossover](https://doi.org/10.1136/bmj.288.6413.272) · [Stable COPD crossover](https://pubmed.ncbi.nlm.nih.gov/22158529/) · [Ward trial, Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC6171193/)

## Blood gases and outcomes that matter to patients

The ward trial observed no transcutaneous threshold crossings on air. The abstract reports 0/44 with complete follow-up, while Supplement Table S1 counts 0/45 observed at any time. One participant withdrew at 18 minutes. At minute 35, **3/39 on air** and **13/41 on oxygen** had a capillary CO₂ rise of at least 4 mmHg. All 80 had paired transcutaneous measurements. A transcutaneous threshold of the same size therefore missed at least 3 of the 16 capillary rises, even though the two methods had nearly equal average changes. One oxygen recipient’s pH fell from 7.38 to 7.32. Another safety observation was termination of oxygen-driven treatment at minute 27 for a CO₂ rise above 10 mmHg, with follow-up measurements continued. The investigators reported no clinical adverse events during the interventions. [Clinical results, Table 3 and supplement](https://pmc.ncbi.nlm.nih.gov/articles/PMC6171193/)

In a separate Australian trial that randomized paramedics, **2/97** patients with confirmed COPD died in the titrated-oxygen group versus **11/117** with high-flow oxygen. The published cluster-adjusted risk ratio was 0.22 (95% CI 0.05–0.91). The intervention combined air-driven nebulisation with separately titrated oxygen via nasal prongs. The comparison group received both high-flow oxygen and oxygen-driven nebulisation. The survival result applies to the whole delivery strategy. [Austin trial, methods and Table 3](https://doi.org/10.1136/bmj.c5462)

## Reproduction

Run from this directory with the [reference CPU requirements](../replication_priorities/risk_readout/requirements.txt). The four fits check the installed ParticleGAN source against the latest published wheel and the exact ALZ Unified v17 specification. Each uses 3,000 updates and 4,096 draws per early-status group. Source extraction requires antiword, bounds and verification use SciPy, and figure generation uses matplotlib. The original BMJ scan was transcribed from [page 273](https://cdn.ncbi.nlm.nih.gov/pmc/blobs/8ffb/1444033/998b07d26beb/bmjcred00485-0021.png). Its SHA-256 is `1ac2d06cea63ce8351c8bfa731b9bfa9e746481155bf26f4d710751d7677821c`. [Table II transcription](legacy.json) · [Pinned ALZ formulation](../replication_priorities/inputs/formulation.json)

```sh
python -B source.py
for variant in primary challenger; do
  for seed in 22 251; do
    python -B fit.py "$variant" "$seed" || exit 1
  done
done
python -B forecast.py
python -B score.py
python -B coverage.py
python -B verify.py
python -B figure.py
```
