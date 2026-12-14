# What would a first-attack model miss?

**Count repeat attacks when assessing acetylcysteine.** In PANTHEON, our reading of the published curves suggests 23.2 fewer attacks per 100 people by day 360 on acetylcysteine than on placebo, counting up to three per person. Of that estimated gap, **18.1 per 100, or 78%, came from the second and third attacks**. It remains unclear how much of this would carry over to treated episodes on current maintenance therapy.

![The first-event gap is about 5 per 100 at day 360. The second and third together account for about 18 per 100.](recurrence.png)

[Investigator note](share.md) · [Plan before extraction](https://github.com/difflabai/copd-perturb-gan/commit/51e0c07) · [Data and replay](REPLAY.md) · [Published curves](https://pulmoclear.in/studies/5.pdf#page=5)

## What was measured?

[Zheng et al.](https://doi.org/10.1016/S2213-2600(13)70286-8) compared oral N-acetylcysteine (NAC) with placebo over one year in China. Participants had moderate or severe COPD and at least two exacerbations over the previous two years. Enrollment included people who had never smoked. Of 1,006 people randomized, 482 per arm received at least one dose and had follow-up for the efficacy analysis. The main result was a lower annual rate of symptom-defined attacks with NAC. The authors already reported longer times to second and third attacks, with no clear overall first-event difference. We calculated how the three events contributed to the gap.

At each time, one person with three attacks contributes once to each of the three cumulative event probabilities. A person with four or more also contributes three. Summing these probabilities gives the mean number through the third event. We used one minus each Kaplan–Meier curve in Figure 3. All six curves start at randomization with 482 people. The plotted risk counts are nested as expected for time to each ordered event.

| By day 360, per 100 analyzed | NAC | Placebo | Placebo minus NAC | Reading range for gap |
|---|---:|---:|---:|---:|
| First | 59.5 | 64.6 | 5.1 | 4.4 to 5.9 |
| Second | 26.0 | 36.4 | 10.4 | 9.1 to 11.2 |
| Third | 13.3 | 21.0 | 7.7 | 6.9 to 8.7 |
| Second and third | 39.3 | 57.4 | 18.1 | 16.0 to 19.9 |
| Total through third | 98.8 | 122.0 | 23.2 | 20.4 to 25.7 |

The [reading range](burden.csv) allows one day horizontally either way and a full stroke width vertically on each line. Rounding follows the calculation. **These are graphical limits only.** They contain no information on uncertainty due to sampling. At 90 days the first and later gaps were similar. The difference between later and first remained positive across the [91 daily checks](sensitivity.csv) from days 270 to 360 under these limits. The checks reuse the same lines. The [independent raster reading](raster.csv) recovered 29 of 30 milestone values within the reading limits, including all six day-360 values within 0.05 percentage points of the vector extraction.

## What the curves cannot tell us

* This estimate assumes independent censoring for each event time and a common calendar origin. Death, withdrawal and differences in observation can affect it. Of 504 and 502 randomized, 124 and 119 discontinued study treatment respectively. The safety analysis reported 48 versus 46 participants with serious adverse events among 495 exposed per group and four versus one deaths during the study. The report counted 33 versus 36 people admitted to hospital for exacerbations, with wide uncertainty. There is no reliable evidence here of fewer admissions.
* **The 78% does not apply to the raw difference of 144 attacks.** The trial counted 497 versus 641 attacks of all orders. The [additional check](COUNTS.md) asks how many of these could come after a first event. Assuming ordinary Kaplan–Meier curves cover the full counting period, the [conservative lower limit](counts.csv) on the later gap is 64 of 144 (44%). With twice the line width it falls to 46. If first events can occur beyond the plotted curves, this calculation cannot ensure even a positive later gap. The printed data alone do not establish a majority of the observed difference. We have no individual event histories.
* The groups include people who never had a first attack. Conditioning on having one would select people partly on events occurring after randomization. We cannot identify individual responders, rank patients or estimate a causal effect of starting NAC after a first attack. The three curves are correlated. Without the covariance or person-level records we cannot give a valid confidence interval for the fraction.

## Why it matters for inference

Our [ParticleGAN 0.18.0 analysis](../README.md) of a different two-year trial estimated time to a first **treated** event in mild to moderate COPD. Standard survival curves performed better. Even a perfect prediction of the first event cannot determine the number that follow. In that study later attacks accounted for 72% of the crude gap in treated episodes per person over observed follow-up. Both primary outcomes missed. The PANTHEON estimates concern attacks **of any severity** through the third event in a different population. No treatment effects or fractions were pooled.

The useful next outcome is the cumulative number of treated attacks from randomization over a fixed interval, with hospitalizations, symptoms, activity, adverse events and deaths tracked separately. To judge current relevance we need prior exacerbation history, smoking status and cessation, severity and maintenance treatment. The calculation supports that question only.
