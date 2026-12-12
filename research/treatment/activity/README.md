# Which exercise result should a COPD trial repeat?

**Ask for an independent comparison of equal duration.** In one randomized study of older adults with stable COPD, more people assigned to extra breathing training walked farther **and** had less disease impact on daily life. Additional training time could explain that difference. The data do not establish that the technique is responsible or that a model can select the patients most likely to benefit.

[Figure and unsent replication request](share.md) · [Analysis plan](PROTOCOL.md) at `26638bf` · [Exploratory checks](FOLLOWUP.md) at `afcc09f` · [Source cross-checks](source_check.csv)

**Count this as one trial.** [PR 56](https://github.com/difflabai/copd-perturb-gan/pull/56) already reported 17/25 versus 4/26 using a 30 m walk gain and two CAT points. [PR 59](https://github.com/difflabai/copd-perturb-gan/pull/59) corrected the denominators, reported breathlessness and flagged the baseline ratios. [Earlier walking analyses](https://github.com/difflabai/copd-perturb-gan/pull/19) and [cross-trial forecasts](https://github.com/difflabai/copd-perturb-gan/pull/55) also used these data. Here we reproduce the counts at 25 m and test how much the joint comparison depends on missing outcomes, baseline ratios and the CAT threshold. We knew the published results when we designed this reanalysis.

![At about three months 17 of 25 in the extra training group and 4 of 26 controls met both thresholds.](walk.png)

## Can someone walk farther and feel better?

In [the first study](https://doi.org/10.1371/journal.pone.0349597), both groups were assigned a daily 30-minute whole-body breathing exercise session. The experimental group also received 30 minutes of active cycle of breathing techniques (ACBT) daily for about 90 days. Participants had stable COPD, were at least 50 and could walk independently with or without aids. Outcome assessors for walking and lung function were blinded according to the authors. Participants could tell what training they received. The COPD Assessment Test (CAT) asks about symptoms and their impact, including activity limitation. Lower scores are better.

Our combined endpoint uses a [25 m gain on the six-minute walk test](https://pubmed.ncbi.nlm.nih.gov/20159125/) and a [two-point reduction on CAT](https://pubmed.ncbi.nlm.nih.gov/24621681/). We saw the published results before setting the rule. This analysis committed the rule before recomputing the joint counts. These are research thresholds for individual change. A person can exceed a threshold through the underlying program, practice, ordinary variability or other causes. Arm differences are the comparison of interest.

- **Joint improvement.** Among the 51 participants with measurements, 68% versus 15% met both criteria. The difference was +52.6 percentage points (95% Newcombe interval +25.9 to +70.1). A 30 m walk threshold gave identical joint counts. All 25 versus 19 of 26 met the 25 m threshold alone. Seventeen versus seven met the CAT threshold alone. Every participant in both groups increased their recorded distance.
- **Dropout.** The methods describe four and three participants leaving because of scheduling. We inferred 29 assigned per arm. If none of the four extra-training dropouts improved on both measures and all three control dropouts did, the difference is +34.5 points (interval +9.1 to +54.3). This is an imputed scenario, with the interval conditional on those assignments. The full range of compatible point estimates is +34.5 to +58.6. Reclassifying three more outcomes against the extra program can move the lower interval limit below zero. [Counts and bounds](responses.csv) · [Reclassification](fragility.csv)
- **Average gains.** Distance rose 53.9 vs 34.2 m. The adjusted difference was +19.5 m (95% interval +10.7 to +28.3). Dropping any one participant gave +17.2 to +20.5 m. The mean adjusted CAT difference was −1.03 (−1.37 to −0.69). Both point estimates fall short of the individual thresholds. The prespecified reason for seeking replication is the joint result after accounting for dropout.
- **Other outcomes.** The Dyspnoea-12 Chinese score favored extra training (adjusted difference −2.07, interval −3.33 to −0.82). The mMRC breathlessness grade was inconclusive. The adjusted FEV1 contrast of +63 mL did not survive Holm correction for the secondary measures. The FEV1/FVC ratio showed no clear difference. [Arm summaries](arms.csv) · [Estimates with model checks](effects.csv)

### What happens if we change the assumptions?

These checks came after the initial counts. Requiring a three-point CAT fall gave 6/25 versus 1/26. Removing four people who had less than two CAT points to lose at baseline gave 17/23 versus 4/24. With walking and CAT changes treated as independent within each arm, one would expect 17 and 5.1 joint successes, close to the observed 17 and four. Most of the separation comes from the symptom criterion. The joint measure alone cannot demonstrate that gains on one caused gains on the other. [Sensitivity and sex splits](sensitivity.csv)

The authors describe a diagnostic FEV1/FVC below 70% after bronchodilation. Eleven baseline ratios in [the public data](https://doi.org/10.1371/journal.pone.0349597.s001) are at least 70%. The timing and conditions of that assessment may differ from diagnosis. Restricting to the 40 below 70% gave 14/19 versus 3/21. Adjusting the original comparison for baseline CAT and walk distance in a linear probability model gave +60.4 points. Adding sex, BMI, FEV1 and FEV1/FVC gave +63.7. Treat these small-sample adjustments as sensitivity checks. [Intervals and individual omissions](adjusted.csv)

The workbook lacks age, smoking, cessation, adherence, exposure to other therapies over time and a systematic account of adverse events. It cannot settle effects specifically after smoking-related injury. We would ask for an equal-time comparator, an assessment after training ends, and measurement of exacerbations, falls and treatment burden before drawing a conclusion about lasting benefit. These measurements show neither structural repair nor a change in future decline.

## Did the same people also feel less breathless?

**Eleven people in the longer program met all three targets, compared with two controls.** This uses a three-point improvement on Dyspnoea-12 in addition to 30 m and two CAT points. The 17 people who met the walking and CAT targets overlapped only partly with the 17 who reported this much relief. Switching from 30 to 25 m left the same people in the joint group.

![Eleven of 25 versus two of 26 reached all three targets. At six points of relief only one person did.](breath.png)

The difference was +36.3 percentage points (95% interval +12.4 to +56.0). With every missing outcome assigned against the longer program it was 11/29 versus 5/29 (+20.7 points, conditional interval −2.4 to +41.2). For participants with baseline FEV1/FVC below 70% we observed 9/19 versus 2/21. These are checks on the same comparison.

**The amount of relief matters.** Three points approximates an estimate in [mixed cardiorespiratory outpatients](https://pubmed.ncbi.nlm.nih.gov/32512047/). At the six points suggested by [a COPD rehabilitation study](https://pubmed.ncbi.nlm.nih.gov/33277761/), only 1/25 versus 0/26 met all three targets. Just one participant had fewer than six Dyspnoea-12 points to lose. Neither threshold is validated for identifying responders to this program.

Ten people in each arm improved by at least one grade on the mMRC breathlessness scale. Requiring this alongside walking, CAT and three Dyspnoea-12 points gave 5/25 versus 1/26 (+16.2 points, interval −2.6 to +35.5). More people improving on several measures does not show an added effect on activity limitation itself. In an equal-time trial, measure time spent active outside the sessions and record how much extra training people can sustain.

[Exploratory plan](BREATHE.md) at `fa62d97` · [All concurrent counts, missing outcomes and baseline room to improve](concurrent.csv)

## What else did the randomized comparisons show?

In [a second trial](https://doi.org/10.1371/journal.pone.0257595), men with moderate to very severe COPD received eight weeks of endurance training with or without additional inspiratory muscle training. Among 16 versus 16 completing the program, the adjusted advantage was +12.6 m (+0.3 to +24.8). Fifteen versus eleven walked at least 25 m farther. That response difference was uncertain and no CAT comparison was available. Measures of balance and inspiratory strength favored the additional training. Actual falls were not measured in these data. Of 35 randomized, two left because of exacerbations and one for personal reasons. Smoking and cessation are unavailable in the released rows.

The [workbook](https://doi.org/10.6084/m9.figshare.16606721) gives an extra-training arm change of 42.25 m (SD 17.13). Table 3 gives 42.6 (SD 25.4). The paired pre and post data agree with the workbook’s own walking changes. A comparison of final levels need not agree with an adjusted or change analysis. Our [clarification drafts](share.md) ask about these differences. The same trial contributed to [the balance analysis](https://github.com/difflabai/copd-perturb-gan/pull/34) and [the inspiratory strength analysis](https://github.com/difflabai/copd-perturb-gan/pull/61).

[INTAR-Step](https://doi.org/10.2147/COPD.S550846) tested adding individualized goals and a pedometer to encouragement over six months. Of 80 randomized, 76 were men. Mean smoking exposure was 58.3 pack-years and mean FEV1 was 66.6% predicted. Twenty of 38 versus 12 of 35 reached their goals, +18.3 points (−4.3 to +38.4, two-sided Fisher P = 0.157). The study reports a favorable secondary comparison in daily steps (+640, interval +21 to +1,060), with no clear CAT or mMRC difference. A six-minute walking test and real-world daily steps measure different things.

The [public preview](https://doi.org/10.5061/dryad.v41ns1s6c) showed only one arm and we could not download the full files. We checked if the paired lines in Figure 3 could support a quantitative comparison. The detector fits line edges, models overlap, removes the weakest line and tests the best remaining image signal. At the reported 38 lines in the target group its fitted pre and post medians missed by 67 and 59 steps/day. Narrower and wider stroke assumptions still failed the 50-step tolerance. A 37-line solution met it but had the wrong count. We excluded reconstructed participant-level steps from prediction. [Image audit](step_check.csv) [PR 104](https://github.com/difflabai/copd-perturb-gan/pull/104) also investigated this figure and used 24 public paired records in one arm. These checks supply no additional participants.

## Did a model identify who benefits more?

**No model met the criterion for personalization.** We predicted the change in walking distance under the assigned program for each held-out person. A main-effects model uses a common treatment difference. The interaction model can vary that difference with baseline features. Comparing predictions under assignment cannot measure an individual's unobserved outcome on the opposite program.

| Held-out error in metres (RMSE) | Extra active breathing | Extra inspiratory training |
| --- | ---: | ---: |
| One change for everybody | 17.96 | 17.43 |
| One change per arm | **15.19** | 16.73 |
| Arm and starting distance | 15.40 | 16.99 |
| Ridge, main effects | 16.18 | **16.22** |
| Ridge with treatment interactions | 16.46 | 16.26 |
| Forest | 16.24 | 17.63 |

Interaction error fell from 18.10 to 17.05 to 16.46 m with one third, two thirds and all available training participants in the first trial, and from 18.26 to 16.61 to 16.26 m in the second. It increased final squared error 3.4% and 0.4% versus the respective additive fits. The protocol required 10% improvement versus both the additive and distance-adjusted references. Keeping the interaction fit’s main terms and zeroing its heterogeneous part also lowered error. [All forecasts summarized](prediction.csv) · [Loss comparisons](interaction.csv)

An initial run used the single FEV1% column. Its visit is unclear and the control mean differed from the paper’s baseline, 64.81 versus 66.14. We corrected that input to follow the protocol and retained the initial run as `acbt_ambiguous`. With that column, interactions increased error 2.8% versus additive. No post-treatment measurements enter the final feature sets.

For the combined walking and symptom outcome, we also trained on men and tested on women, then reversed the groups. Adding starting distance and CAT to assignment lowered Brier error 28.6% in women and only 0.1% in men versus the smoothed proportion in each arm. Neither the richer model nor the interaction rule cleared 10% in both directions. This exploratory check has just 22 women and 29 men in one study. It cannot justify targeting by sex. [Transfer checks](transfer.csv)

## Reproduce

Use the [parent environment](../requirements.txt). Keep the two downloaded workbooks and the study figure outside the repository. The calculations use observed directions, extra training minus control. The continuous comparisons use a common baseline slope and HC3 uncertainty with t intervals. The secondary Holm adjustment covers five other continuous outcomes per study. The combined endpoint was chosen for secondary analysis. The various binary, sensitivity and subgroup comparisons have no multiplicity adjustment. We saw the published results before designing this analysis.

```sh
export R="$(mktemp -d)" OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
curl -fLsS 'https://journals.plos.org/plosone/article/file?id=10.1371/journal.pone.0349597.s001&type=supplementary' -o "$R/acbt.xlsx"
curl -fLsS 'https://ndownloader.figshare.com/files/30736376' -o "$R/imt.xlsx"
curl -fLsS 'https://pmc-oa-opendata.s3.amazonaws.com/PMC12746748.1/PMC12746748.1.pdf' -o "$R/step.pdf"
pdfimages -f 8 -l 8 -j "$R/step.pdf" "$R/steps"
python -B audit.py "$R"
python -B estimates.py "$R"
python -B learn.py "$R"
python -B joint.py "$R"
python -B breathe.py "$R"
python -B step_audit.py "$R"
python -B figure.py
python -B -m unittest test_activity test_breathe
```

Pass `--write` to regenerate individual tables or the plot. The figure extractor uses the embedded JPEG from Poppler. No participant-level data or identifiers are committed. The statistical tests here do not validate the safety of any exercise program.
