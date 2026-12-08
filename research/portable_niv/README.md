# Can one cycling test identify who gains endurance with portable ventilation?

**A pursed-lip breathing test did not identify who should get a supervised device trial.** In 11 held-out people with smoking-related COPD, ParticleGAN assigned everyone a 100% probability of gaining at least eight minutes when a handheld ventilator was used during cycling breaks. Five trajectories in the published figure reached that mark. Four trial slots assigned by the model would capture 1.82 of those five on average over ties, exactly the result of drawing four names at random. Giving the slots to the four shortest control tests captured two. For a research decision about an individual, the informative observation is how endurance and breathlessness change when that person actually tries both methods. [Frozen forecasts](https://github.com/difflabai/copd-perturb-gan/commit/f1979c97dec640bb3f55ab0f6402c47bb758ec47) · [Paired cycling study](https://doi.org/10.3390/jcm8010094)

![Observed and predicted extra endurance for each of 11 people, and the number of eight-minute gains captured by each four-slot rule](endurance.png)

## What the patients did

The study enrolled 24 people with stable GOLD II–IV COPD, at least 10 pack-years of smoking and exercise-induced hyperinflation. It excluded recent exacerbations, unstable comorbidities and people unable to tolerate the device. The investigators randomly assigned exercise intensity. Within each group, participants completed two cycle tests in alternating, balanced order. Recovery consisted of pursed-lip breathing or handheld non-invasive ventilation. The high-intensity group (13 people) did two minutes of work followed by two minutes of recovery. The moderate-intensity group (11 different people) did six minutes of work followed by two minutes of recovery. The clock included the breaks. Eight extra elapsed minutes correspond to one moderate-intensity cycle and provided our operational threshold. The study did not establish how large a gain patients would consider worthwhile. Individual smoking status, medication changes over longer follow-up, and repeat-test variability are unavailable from the figure. [Study design, eligibility and Figure 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC6352193/)

## What inference added

We fitted the joint distribution of control endurance and paired endurance gain in the 13 high-intensity people. For each possible control time we estimated gains among the nearest generated control values. We committed the full lookup table before extracting any individual moderate-intensity trajectories. Published group means and the direction of benefit had been visible. This tests transfer between two exercise protocols at the same site. The control measurement also enters the difference being predicted, so day-to-day variation in that measurement can affect both predictor and outcome. One eight-minute gain on one crossover does not establish a repeatable individual response. [Frozen protocol](https://github.com/difflabai/copd-perturb-gan/commit/fbf16974a3b92c09c37c71327c4b19f0b436780f) · [Individual results](held_predictions.csv)

| Four-slot rule | People gaining ≥8 min in four slots | Possible across cutoff ties | Mean absolute gain error, all 11 |
| --- | ---: | ---: | ---: |
| ParticleGAN, final | 1.82 | 0–4 | 5.85 min |
| Shortest control test first | 2 | 2 | 5.47 min |
| Training mean, uniform allocation | 1.82 | 0–4 | 5.47 min |
| Ridge regression | 1.82 | 0–4 | 5.44 min |
| Three nearest training people | 1.60 | 1–2 | 5.64 min |

Six plotted participants gained at least four minutes. Of those, five gained eight or more. The other five showed equal endurance under both conditions. Two control times of 44 minutes exceeded the training range of 16–36 minutes. The model's failure extended into the training range. Its final generators drew controls spanning only 22.8–24.1 minutes and gains spanning 7.8–9.7 minutes. All generated gains exceeded the frozen 7.5-minute boundary for an eight-minute result rounded to whole minutes. The estimated probability was one across the entire lookup table, and the Brier score was 0.545 versus 0.248 for the training mean (lower is better). Average predictions still varied a little, from 8.05 to 8.79 minutes across the held people. [Archived models](weights/) · [Training pairs](training_pairs.csv) · [All frozen probabilities](forecasts.csv)

The same allocation resulted at 750, 1,500 and 3,000 updates, with gain errors of 5.63, 5.62 and 5.85 minutes. Fresh draws gave the same final allocation and 5.85-minute error. Both reference settings yielded the same estimates. On removing one held person at a time, the final model captured 1.6–2.0 qualifying people in four slots and never exceeded the best simple rule. Its gain error was 0.14–0.76 minutes higher than the best baseline in each deletion. It missed both thresholds for advancement. [Scores](scores.csv) · [Leave-one-out sensitivity](leave_one_out.csv)

## How closely does the figure match the text?

We recovered 13 and 11 thin paths from the PDF forms underlying Figure 3b and 3c. Multiple paths overlap exactly. Each was counted once in its panel, excluding the thicker mean line. Axes run from 10 to 60 minutes, and we retained the unrounded coordinates alongside the nearest-minute values. We checked the trajectories against the publisher's raster panels. The counts match the sample sizes, but several reconstructed means and standard deviations differ from the printed summaries. These figure-derived pairs are less certain than original participant records. [Training pairs](training_pairs.csv) · [Held pairs](moderate_pairs.csv) · [Complete comparison](source_comparison.csv)

| Group and source | Control, mean ± SD | Device, mean ± SD | Paired gain, mean ± SD |
| --- | ---: | ---: | ---: |
| High intensity, figure | 25.5 ± 6.6 | 31.4 ± 8.3 | 5.8 ± 5.1 |
| High intensity, text | 26.2 ± 6.9 | 31.4 ± 8.3 | 5.2 ± 6.0 |
| Moderate intensity, figure | 28.8 ± 10.7 | 34.8 ± 11.3 | 6.0 ± 6.4 |
| Moderate intensity, text | 30.3 ± 11.3 | 36.1 ± 11.0 | 5.8 ± 6.7 |

As a post hoc sensitivity check, we enumerated every one-pair integer substitution compatible with the published means, then checked all three SDs. No such substitution reconciled the high-intensity figure. In the moderate group one hypothetical substitution (26→26 becoming 42→40) matched all six printed statistics to their reported precision. The source records would be needed to determine what happened. Under this scenario the eight-minute count remained five, the model still tied every person, and its absolute error rose to 6.03 minutes versus 5.61 for the best simple forecast. The primary analysis retained the plotted values throughout. [Reconciliation and sensitivity](hypothetical_pairs.csv)

## How far does this travel to everyday activity?

The cycling study reported mean gains of 5.2 and 5.8 elapsed minutes in the two groups. Its 12-week home follow-up was uncontrolled. Seventeen of 24 participants reported faster recovery from breathlessness than before receiving the device. On the separate question about ability to do activities for longer, ratings improved between weeks 2 and 12 for seven people, worsened for six and stayed the same for nine. This leaves sustained effects on everyday activity unresolved. Six participants had greater physiological relief of hyperinflation with pursed-lip breathing during the lab study. [Cycling study and supplementary Table S1](https://pmc.ncbi.nlm.nih.gov/articles/PMC6352193/)

Two separate randomized crossover walking trials give a reason to measure the activity that matters. When 38 people who had not been using long-term ventilation could use the handheld device during a six-minute walk, mean distance rose from 311.8 to 326.3 m (+14.5 m). Among 23 people already on long-term ventilation it fell from 291.5 to 258.4 m (−33.1 m). The walking cohorts differed clinically, so these comparisons cannot establish that prior ventilation caused the difference. For a study targeting mobility at home, a repeatable improvement on the person's walking or activity task, together with acceptable breathlessness and device burden, would be more informative than a cycling prediction. [Independent walking crossover trials](https://doi.org/10.1186/s12931-021-01710-2)

## Reproduce the result

The fitter checks the current PyPI wheel, the source of the installed ParticleGAN package and the ALZ formulation hash. The experiment used ParticleGAN 0.16.2, both Unified v17 settings and seeds 22 and 251. The shared specification is byte-identical to the ALZ reference. The generator, critic, training settings, RNG context and conditional trainer match the ALZ harness definitions. Four fits and independent synthetic draws add no participants. The commands below download the checksum-pinned paper, refit and compare every archived array, regenerate the lookup table and replay the held scores. [Released package](https://pypi.org/project/particlegan/0.16.2/) · [ALZ specification](https://github.com/difflabai/alz-perturb-gan/blob/1e27b66141a57f1066933716941b6e9d51f8bae8/research/replication_priorities/inputs/formulation.json) · [ALZ training harness](https://github.com/difflabai/alz-perturb-gan/blob/1e27b66141a57f1066933716941b6e9d51f8bae8/paper_watch/alztest/harness.py)

```sh
python -m pip install -r research/portable_niv/requirements.txt
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B research/portable_niv/fit.py /tmp/portable-niv --jobs 4
python -B research/portable_niv/predict.py /tmp/portable-niv
python -B research/portable_niv/score.py /tmp/portable-niv --plot /tmp/endurance.png
python -B research/portable_niv/reconcile.py
```
