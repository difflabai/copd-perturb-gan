# Does scheduled morphine improve severe chronic breathlessness?

Two later randomized comparisons give little support for selecting scheduled long-acting morphine on the basis of severe breathlessness alone. In MABEL the day-28 average difference on the 0–10 worst-breathlessness scale was **0.09 points worse** with morphine (95% CI 0.57 better to 0.75 worse). This interval excludes the prespecified one-point average improvement. MABEL enrolled people with advanced cardiorespiratory disease. In the separate COPD-only BEAMS trial, worst breathlessness at one week was 0.3 points better than placebo at both 8 and 16 mg/day, with both confidence intervals including no effect. These studies address scheduled therapy for chronic symptoms. [MABEL](https://pubmed.ncbi.nlm.nih.gov/41033333/) · [BEAMS](https://jamanetwork.com/journals/jama/fullarticle/2798741)

## Why did the earlier result look promising?

MORDYC compared sustained-release morphine with placebo in COPD after pulmonary rehabilitation, with 111 participants in the main analysis. The COPD Assessment Test favored morphine by 2.18 points (95% CI 0.22–4.14 better). The estimate for worst breathlessness that motivated this comparison came from the 49-person **post hoc** subgroup with mMRC grades 3–4. It favored morphine by 1.33 points at four weeks (95% CI 0.16–2.50). The full trial arms had median smoking histories of 40 pack-years. Seven people in each arm were current smokers. The subgroup does not establish a treatment interaction by severity or smoking history. [MORDYC methods and results](https://jamanetwork.com/journals/jamainternalmedicine/fullarticle/2769373)

MABEL randomized 143 people with severe chronic breathlessness. Its treated analysis included 73 assigned morphine and 67 assigned placebo. By day 56, 13 versus two had withdrawn from study drug while continuing outcome and safety reporting, a difference of 14.8 percentage points (95% CI 4.7–25.4). Serious adverse events numbered 15 versus three. These are counts of events. The separately reported 77 participants with COPD do not provide a COPD-specific randomized effect. There was no established gain in daily activity after the study’s multiple-comparison correction. [MABEL trial and participant flow](https://www.dyspneasociety.org/assets/Morphine_for_chronic_breathlessness__MABEL__in_the_UK_-_Lancet_Respir_Med_2025.pdf#page=6) · [Withdrawal calculation](count_results.csv)

## Did the severe-subgroup estimate transfer?

The frozen ParticleGAN model predicted 1.05 points of relief in MABEL. Its central 80% forecast interval was 0.50–2.38. The observed estimate was −0.09 when oriented toward relief. A zero-effect forecast performed better on both median error and distributional loss. The model had assigned 57.6% of its forecast distribution to a study estimate reaching one point of relief. The observed benefit was 1.42 points smaller than the MORDYC subgroup estimate (approximate 95% CI 0.08–2.76 points smaller). Differences in trial population, treatment and subgroup selection limit attribution. [Forecast scores](scores.csv) · [Threshold results](thresholds.csv)

## Reproduction

The disease-held-out ParticleGAN 0.16.2 models used the ALZ Unified v17 formulation, two variants and seeds 22 and 251. They learned the standardized difference between earlier and later treatment effects from eight trial pairs in the other two diseases. This experiment reuses those frozen distributions. It supplies only the earlier symptom contrast and the precision of each estimate to forecast the later study. Recruitment, severity and treatment are interpreted from the original reports. The model has no features that identify an individual responder. [Protocol](PROTOCOL.md) · [Training data, weights and distributions](../confirmation_drift/README.md) · [Formulation](../patient_outcomes/formulation.json)

All trials were published before this retrospective analysis. The forecast file was committed before the target estimate was entered into the analysis directory. The first three effect columns in the count results report the marginal event difference and its Newcombe interval among assessed participants. The remaining columns address the full randomized or treated arms and incorporate any specified exclusions. The sample bounds allow every feasible assignment of missing responses and, when applicable, unknown overlap with recorded exclusions. The conservative 95% envelope combines those bounds with simultaneous exact binomial intervals for the arms. Repeated endpoints from the same people are dependent.

From the repository root in the treatment research environment, run the following commands.

```sh
python -B research/symptom_relief/analyze.py freeze
python -B research/symptom_relief/analyze.py score
python -B research/symptom_relief/counts.py
python -B research/verify_formulation.py --check-pypi
python -B research/replay_treatment.py
```
