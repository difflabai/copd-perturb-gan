# Which choices could we check?

22 December 2026 · [Read the findings](BLOOD_PRESSURE.md) · [Six medicines and their comparisons](blood_pressure/background_comparison.csv)

**This is an exploratory reanalysis of public data.** A better match between records can make a difference estimable. It cannot randomize what people took. The household survey and exams measure different outcomes. Participants can contribute to several pairs. No one counts twice within the same comparison.

## How we chose

We [set the question](https://github.com/difflabai/copd-perturb-gan/blob/bcd2810ac6c273880bb2945ca5d2ff4dcc8d2843/research/treatment/current_v17/BLOOD_PRESSURE_PLAN.md), added [exam and registry checks](https://github.com/difflabai/copd-perturb-gan/blob/252f8f995bc40ddcef54300a9a045b3c8fcfa7c8/research/treatment/current_v17/BLOOD_PRESSURE_CHECKS.md) and [saved the predictions](https://github.com/difflabai/copd-perturb-gan/blob/e06bd3528d3438b4b03c3cc6c6a39678b63e239e/research/treatment/current_v17/blood_pressure/calls.csv) before calculating these survey results. Related survey analyses, clinical studies and earlier model choices were known. The [shared medicine comparison](https://github.com/difflabai/copd-perturb-gan/blob/7679235bf3ebbc820f07c2f7b8cfaa03f9318c6e/research/treatment/current_v17/BLOOD_PRESSURE_BACKGROUND.md) followed a shortfall in COPD. The sensitivity audit followed the first COPD results. Keep these analyses separate from the original test.

For 12 named forms we asked Google’s [CellGemma](https://huggingface.co/google/cellgemma-e4b) for a response against a lung profile. We used measured tissue, the same data compressed into fewer dimensions and generated tissue. We also asked without the disease profile. These are the [original models replayed](RELEASE.md) with [ParticleGAN 0.19.1](https://pypi.org/project/particlegan/0.19.1/) and Unified v21 conditioning. The release and formulation numbers are separate. We kept the existing profiles fixed to isolate differences between drug inputs. We scored how strongly the prediction opposed the disease pattern. We subtracted the blank prediction and balanced upward and downward changes at two [prediction positions](SECOND_GENE.md). An adaptive response to disease could make reversal harmful.

We kept the structure constant and replaced the name with “Compound”. We repeated both versions at three nominal input levels (1, 0.1 and 0.01 µM). These are sensitivity checks on model prompts. They do not establish exposure in a person or a usable dose. Each of [292 prompts](blood_pressure/diagnostics.csv) had two matching predictions, including 8 already checked earlier. We kept all [predicted choices](blood_pressure/calls.csv), [top picks](blood_pressure/selections.csv) and [changes in rank](blood_pressure/changes.csv). The primary comparison used the named 1 µM input. The [stability check](blood_pressure/stability.csv) required the same choice in all six versions.

**Six of 15 pair choices stayed the same** through all six versions of the question with generated tissue. Four stayed the same with measured tissue, five after compressing it. For the main pair the generated and compressed profiles picked lisinopril, the measured data picked losartan, and picking the larger group gave lisinopril. Over the whole drug list, first place switched between chlorthalidone, amlodipine and enalapril. We have very little human evidence on chlorthalidone in this sample.

The only evaluable hospital comparison after adding common backgrounds was amlodipine against hydrochlorothiazide. All three tissue sources favored hydrochlorothiazide for the main prompt. Only one of the six generated versions favored it. The direction matched the small adjusted hospital difference and two of four exam comparisons. None met the evidence rule. People in these comparisons overlap, and a small change in the input could change our choice.

## How sensitive was the choice?

The household survey included people aged 40 and older reporting emphysema or chronic bronchitis and high blood pressure. The first comparison included 338 lisinopril and 113 losartan users with follow-up. Of these, 106 and 18 reported current smoking. Smoking status was missing for 75 and 35. A report of no current smoking cannot establish previous smoking. We lack a consistent testing history to verify severity. A lung condition linked to a hospital record does not establish that an attack caused the stay.

* **Lung admissions.** With matching on companion drugs, 454 lisinopril and 189 losartan users had follow-up. At least one group had too few people with an event or without an event. An [earlier comparison](../follow_up_groups/results.csv) used wider eligibility and allowed different other medicines. We reproduced 11 of 181 on losartan versus 27 of 500 on lisinopril, adjusted difference −2.5 per 100 (95% interval −7.6 to +2.5) for losartan minus lisinopril. We changed neither analysis to rescue a favorable answer.
* **Stairs.** The original adjusted gap was −12.37 per 100 for lisinopril minus losartan. It was −2.08 before adjustment, −1.75 with survey weights alone, −9.31 with balance weights alone and −8.57 after capping extreme weights. With both weights, 35 and 14 reports contributed about as much information as 10.1 and 6.7 equally weighted reports. The effective sample sizes for all outcomes in that comparison were 55.4 and 36.8. The latter is below the threshold for the main comparison. Dropping one panel at a time gave −17.9 to −4.3 per 100. Two of the 16 intervals crossed zero. The unadjusted test probability of 0.0065 became 0.071 over the 11 estimable extra checks and 0.78 across the full set of 120. None of these extra checks cleared either correction.
* **Airflow.** The separate exam sample included current and former smokers aged 40–79 in 2007–12. Most lacked confirmation of obstruction after a bronchodilator. We required a reliable measurement of the air exhaled in one second. In the original sample, only 37 losartan users qualified and 26 had a usable exam. In the wider comparison, we had 215 lisinopril and 36 losartan exams, short of 40 per drug. An earlier-period check with lower thresholds found a 212 mL difference (95% interval 80 to 343) favoring lisinopril. Only 23 losartan users contributed. There were too few to check the later period. The four eligible main comparisons each had an interval spanning zero. A single exam cannot tell us about the rate of lung damage or prevention of attacks.
* **Trial records.** No retained trial compared these two drugs directly. One [small study](https://pmc.ncbi.nlm.nih.gov/articles/PMC3871420/) in children concerned cardiomyopathy. [VA NEPHRON-D](https://clinicaltrials.gov/study/NCT00555217) added lisinopril to losartan. The [ACCOMPLISH](https://clinicaltrials.gov/study/NCT00170950?tab=results) difference for the serious COPD term was −1.2 per 1,000 (−4.5 to +2.1) for amlodipine minus hydrochlorothiazide. The separate [diuretic trial](https://clinicaltrials.gov/study/NCT02185417?tab=results) lacked that exact term.
* **Clinical interpretation.** A Taiwanese [observational comparison](https://pubmed.ncbi.nlm.nih.gov/29563786/) associated ACE inhibitors with more severe attacks than angiotensin receptor blockers. In a [rehabilitation study](https://pubmed.ncbi.nlm.nih.gov/27248440/), enalapril reduced the exercise improvement with training. These studies used other drugs or other groups. Neither supports using lisinopril for stair climbing.

## Which evidence counted?

* [MEPS](../daily_function/REPLAY.md) covered 16 US survey panels beginning in 2008–23. We used a reported first-round purchase and self-reported high blood pressure. We selected adults aged 40 and over with reported emphysema or chronic bronchitis. A purchase can represent ongoing treatment and does not prove adherence. [Counts](blood_pressure/coverage.csv) · [Primary estimates](blood_pressure/results.csv) · [Additional checks](blood_pressure/checks.csv) · [Weight sensitivity](blood_pressure/reweight.csv) · [Dropping one panel at a time](blood_pressure/refit.csv) · [Multiple tests](blood_pressure/audit.csv)
* [NHANES](../survey_exams/REPLAY.md) is a separate survey. We required reported use for at least 180 days. [Complete exams](blood_pressure/exam_coverage.csv) · [Results](blood_pressure/exams.csv) · [Sensitivity](blood_pressure/exam_checks.csv) · [Agreement](blood_pressure/exam_agreement.csv)
* In the original comparison, we excluded other drugs in four listed groups. Then we [matched on background medicines](BLOOD_PRESSURE_BACKGROUND.md) using 63 ingredient names in five groups. We allowed other identified ingredients outside both target classes if the same set was present in at least five assessed people on each side. We included combination products with identified components and repeated the analysis using separate products. We checked each person only once per pair. Some participants from the narrower analysis were lost. The target groups can change. [New estimates](blood_pressure/background.csv) · [All additional checks](blood_pressure/background_checks.csv)
* We used the survey design, weighted logistic regression for overlap in measured characteristics and cluster-based intervals. The [published thresholds](BLOOD_PRESSURE_PLAN.md) limited the influence of small samples and imbalance. We suppressed small counts. Main decisions required Holm correction over all 15 pairs, a 95% interval excluding zero and consistent supporting checks. A missing estimate counted as p = 1 only inside that correction. Directional agreement on an uncertain estimate earns no credit. See [the original verdict](blood_pressure/evaluation.json).
* [ClinicalTrials.gov](https://clinicaltrials.gov/) supplied 40,836 records in the [17 December search](../trial_events/REPLAY.md). We [matched 282](blood_pressure/registry.csv) by drug name, reviewed [the large trials and matches to the main pair](blood_pressure/review.csv), and kept [six comparisons in five trials](blood_pressure/arms.csv). We checked affected patients per 1,000 using the [21 December reports](blood_pressure/counts.json). A missing term leaves a blank. Placebo arms get no model pick. We kept related words and treatment backgrounds apart. One person can have multiple events. No sums across terms or overlapping studies. [Every event](blood_pressure/events.csv) · [Extracted counts](blood_pressure/counts.csv)

## Replay

Use Python 3.11 and the environment in [the release replay](RELEASE.md). Start in this folder. The first checks use the archived predictions and aggregate files. The full inference needs the [model revision](second_gene/receipts.json) and the published wheel. Set the survey cache paths using the linked replay guides. Keep the public-use microdata outside the repository.

```sh
export PYTHONPATH=..:../trial_effects PYTHONHASHSEED=0
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B blood_pressure_panel.py --check
python -B blood_pressure_infer.py --check
python -B blood_pressure_rank.py --check
python -B blood_pressure_eval.py --check
python -B blood_pressure_events.py --check
python -B -m unittest test_blood_pressure_rank test_blood_pressure_meps test_blood_pressure_eval test_blood_pressure_nhanes test_blood_pressure_events test_blood_pressure_background
```

To verify the original inputs as well, run the following with external caches. The registry snapshot must match the recorded version. A live query may already differ.

```sh
python -B blood_pressure_infer.py "$GEMMA" --wheel "$WHEEL" --check
python -B blood_pressure_meps.py "$MEPS" --check
python -B blood_pressure_nhanes.py "$NHANES" --check
python -B blood_pressure_sensitivity.py "$MEPS" --check
python -B blood_pressure_background.py "$MEPS" "$NHANES" --check
python -B blood_pressure_arms.py "$LABELS" --check
python -B blood_pressure_events.py --cache "$EVENTS" --check
```
