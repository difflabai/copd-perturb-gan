# What changes when people with COPD use a mucus-clearance device?

In people with stable COPD who brought up sputum most days, adding an Acapella device to usual care improved average cough-related quality of life over three months. A general COPD questionnaire missed a quarter of the observed cough responders. At a review visit, measure cough-related quality of life directly if cough is the reason for using the device. Evidence for sustained relief beyond three months is still limited. [O-COPD randomized trial](https://doi.org/10.1136/thorax-2022-219077) · [Six-month O-COPD2 registration](https://doi.org/10.1186/ISRCTN18345305)

![Paired changes in cough and general COPD scores in the UK, and observed and forecast cough changes in two Portuguese rehabilitation subgroups](responses.png)

Left, each marker represents a plotted questionnaire pair from either UK trial arm. Dashed lines mark a two-point improvement on the COPD Assessment Test (CAT) and a 1.3-point improvement on the Leicester Cough Questionnaire (LCQ). Right, Portugal tested community pulmonary rehabilitation. Point estimates come from 35 and 10 participants. [UK thesis, Figure 4.8D](https://spiral.imperial.ac.uk/entities/publication/55db0f60-f261-4ceb-b168-95539c073ba6) · [Portuguese rehabilitation study](https://doi.org/10.2147/COPD.S219480)

## Benefit, burden and follow-up

The UK trial randomized 122 people equally to Acapella or usual care, including active-cycle breathing exercises. Eighty-three percent were former smokers and median FEV₁ was 38% predicted. Participants knew their assignment. At three months, the adjusted LCQ difference was **+1.03 points** (published 95% CI +0.71 to +2.10) and fatigue improved by 4.68 FACIT points (1.34 to 8.02). The trial used last observation carried forward for missing questionnaire follow-up. A threshold of 1.3 on the LCQ describes a meaningful change for a person. The average randomized contrast cannot give the fraction who benefited. Of 45 volunteers in the cough-monitoring substudy, 18/25 device and 15/20 control participants completed follow-up. The authors reported an additional reduction of about 60 coughs per 24 hours with the device. Sleep movement measures showed no clear benefit. [Randomized outcomes](https://pubmed.ncbi.nlm.nih.gov/35948418/) · [Thesis, chapters 4 and 6](https://spiral.imperial.ac.uk/entities/publication/55db0f60-f261-4ceb-b168-95539c073ba6)

Fifty-five of 61 device participants and 48/61 controls completed follow-up. Two stopped the device because of side effects, described as headache and vomiting. Rescue-pack exacerbations were reported by 18/55 versus 26/48 completers, a difference of **−21.4 percentage points** (unadjusted 95% CI −38.6 to −2.3). Allowing every possible outcome for the 19 missing people gives an observed-sample difference from −34.4 to −3.3 points. These bounds describe missing outcomes and exclude sampling uncertainty. Baseline exacerbation history also differed between groups. The completed multicentre O-COPD2 study registered a six-month LCQ endpoint and self-reported exacerbations. Its registry listed no results on December 7, 2026. [Thesis, Figure 4.2 and Table 4.6](https://spiral.imperial.ac.uk/entities/publication/55db0f60-f261-4ceb-b168-95539c073ba6) · [Risk calculations](monitoring.json) · [O-COPD2 record](https://www.isrctn.com/ISRCTN18345305)

## What a general symptom score misses

We recovered 85 paired changes from the original vector paths in thesis Figure 4.8D. An independent Poppler rendering reproduced all their coordinates. The source contains 85 drawn markers, including three repeated coordinate pairs, versus 103 trial completers. It provides no marker-to-arm key or explanation for the remaining 18 completers. The Pearson correlation was −0.479, close to the reported −0.47. Removing one marker at a time gave −0.529 to −0.404. The observations below describe alignment of changes in the pooled arms. [Frozen analysis plan](PROTOCOL.md) · [Plotted changes](changes.csv) · [Independent extraction check](check_geometry.py)

| Three-month change among plotted cases | Meaningful cough improvement | Below cough-improvement threshold |
| --- | ---: | ---: |
| General COPD score improved by at least 2 points | 27 | 20 |
| General COPD score improved less or worsened | 9 | 29 |

Nine of 38 people below the CAT threshold still reached the LCQ threshold (24%, Wilson 95% CI 13%–39%). Twenty of 47 above the CAT improvement threshold missed the LCQ threshold. Applying the CAT rule captured 27/36 cough responders (75%, 59%–86%). Moving the LCQ boundary between 1.2 and 1.4 points gave 9–10 missed responders. Moving the CAT boundary to one or three points gave 7 or 14 misses. If all 18 unplotted completers had contributed both measures, the fraction with meaningful cough improvement among CAT-negative cases could range from 16% to 48%, allowing arbitrary outcomes for those 18. [Contingency tables and bounds](monitoring.json) · [COPD-specific LCQ threshold study](https://pubmed.ncbi.nlm.nih.gov/32099345/)

A shorter cough severity rating also missed improvement in the impact of cough on daily life. In a separate set of 79 plotted pairs in the same trial, 8/36 LCQ responders cleared a 30 mm visual-analogue improvement threshold. Allowing 0.1 mm of plotting error gave 7–8. The 30 mm threshold was derived in refractory or unexplained chronic cough. These panels do not identify which people appeared in both. [VAS pairs](vas.csv) · [Chronic cough threshold study](https://pubmed.ncbi.nlm.nih.gov/34697975/)

## Did the models add enough?

Sixteen ParticleGAN fits used the published **0.16.2** wheel, the exact ALZ Unified v17 settings, two seeds, both variants and 3,000 updates per fit. Each participant’s prediction used only the other three folds for fitting and standardization. We already knew the published direction and had seen the scatterplot when the [protocol](PROTOCOL.md) was frozen. Forecast probabilities refer to reaching the cough threshold. The second forecast is the median LCQ change. Both scores below favor smaller values. [Saved fits and forecasts](https://github.com/difflabai/copd-perturb-gan/tree/0c14eba961bb8445ce80a5f2e75cb7bd45b1293a/research/airway_clearance) · [Individual forecasts](predictions.csv)

| Method | Brier loss for cough improvement | Mean absolute error, LCQ points |
| --- | ---: | ---: |
| Pooled training cases | 0.253 | 2.68 |
| Observed outcomes within three CAT groups | 0.224 | 2.55 |
| Same groups with shrinkage to the pooled distribution | 0.225 | 2.57 |
| Continuous CAT, logistic and median regression | **0.212** | **2.34** |
| Primary ParticleGAN | 0.245 | 2.63 |
| Challenger ParticleGAN | 0.249 | 2.66 |

Neither variant met the advancement rule. UK continuous-CAT regression made better individual forecasts, with an average absolute error larger than the 1.3-point individual LCQ threshold. Retaining a separate cough assessment remains important. [Held-out scores](scores.json)

**Transfer to an independent population.** After community rehabilitation in Portugal, 45 people contributed to both change measures in Supplementary Tables S.2–S.3. Their change correlation was −0.200 (approximate 95% CI −0.47 to +0.10), versus −0.479 in the UK. The difference between correlations was uncertain (Fisher test P = 0.093). Baseline LCQ in Portugal averaged 16.6 of 21, compared with about 11 in O-COPD, leaving less room for improvement. Rehabilitation and device treatment represent different interventions. [Portuguese study](https://pmc.ncbi.nlm.nih.gov/articles/PMC6996113/) · [Published supplement](https://www.dovepress.com/get_supplementary_file.php?f=219480.doc)

| Mean cough change in Portugal | CAT improved ≥2, n = 35 | CAT improved less or worsened, n = 10 | Participant-weighted squared error of group means |
| --- | ---: | ---: | ---: |
| Measured mean (SD) | +1.0 (2.1) | −0.4 (2.8) | — |
| Pooled UK mean | +1.37 | +1.37 | 0.799 |
| UK observed means by CAT group | +2.57 | −0.10 | 1.933 |
| UK shrunken group means | +2.42 | +0.29 | 1.668 |
| UK continuous-CAT linear regression | +2.38 | +0.11 | 1.542 |
| Primary ParticleGAN | +1.34 | +1.23 | 0.683 |
| Challenger ParticleGAN | +1.31 | +1.20 | **0.641** |

Challenger came closest on the participant-weighted external score. Its advantage over the pooled UK forecast was −0.157 squared points (approximate 95% interval −0.316 to +0.002, forecasts held fixed). It still forecast improvement in the smaller group whose observed mean worsened. Weighting the two groups equally favored linear regression (1.084 versus 1.324 for challenger). External means and standard deviations allow a squared-error check, while individual Portuguese LCQ responder classifications remain unavailable. The forecasts were [committed before extracting the subgroup changes](https://github.com/difflabai/copd-perturb-gan/commit/0c14eba961bb8445ce80a5f2e75cb7bd45b1293a). [Transfer plan](TRANSFER.md) · [All rounding and uncertainty checks](external.json)

## Did the same people clear sputum more easily, feel better and walk farther?

A Canadian randomized crossover study tested Aerobika for 21–28 days. Its supplement gives individual changes during the device period. Of 14 habitual sputum producers, **8** improved at least one point in ease of clearance, **5 of those 8** also improved at least four points on the St George’s Respiratory Questionnaire, and **2 of the 8** also walked at least 25 m farther while meeting both other thresholds. Three of the eight met the walking criterion regardless of quality-of-life score. Among 13 nonproducers, two improved in clearance, one of them also improved in quality of life and neither met the walking criterion. Using the publication's 26 m walking boundary gave identical classifications. Walking was unmeasured for one producer whose clearance did not improve. [Participant measurements](crossover.csv) · [Original supplement, Table S.2](https://doi.org/10.6084/m9.figshare.7094060.v1)

These are within-person changes. The supplement supplies device-period measurements by participant. The paper also compared change during device and usual-care periods at group level. For habitual sputum producers, the authors reported differences favoring device use for ease of clearance, global assessment and forced vital capacity. Eight of 14 producers and none of 13 nonproducers had CT evidence of bronchiectasis. Both groups reported about 3.3 sessions per day. An independent sham-controlled trial of a different oscillation device, Aerosure, found no clear between-group breathlessness benefit at eight weeks (104 randomized, 96 completed). In a 26-week randomized acoustic Lung Flute study, 6/33 versus 14/36 had a moderate or severe exacerbation (difference −20.7 points, 95% CI −39.6 to +0.8). Two device recipients died versus zero controls, with neither death attributed to the device. These comparisons leave sustained benefit from Acapella on cough and activity an open question. [Canadian study](https://doi.org/10.3109/15412555.2015.1043523) · [TIDe sham comparison](https://pubmed.ncbi.nlm.nih.gov/34706980/) · [Lung Flute trial](https://pmc.ncbi.nlm.nih.gov/articles/PMC4299801/)

## Reproduce

Run from the repository root with the [ALZ training environment](../replication_priorities/risk_readout/requirements.txt) plus SciPy, scikit-learn, Matplotlib, pikepdf and Poppler. Source scripts download absent files and verify their hashes. The default commands compare new calculations with the archived results. Each fit command retrains and compares the saved tensors, draws and quantiles.

```bash
python -B research/airway_clearance/source.py /tmp/ocopd-thesis.pdf
python -B research/airway_clearance/check_geometry.py /tmp/ocopd-thesis.pdf
python -B research/airway_clearance/crossover.py /tmp/airway-crossover.pdf
python -B research/replication_priorities/risk_readout/train.py --check-pypi
for fold in 0 1 2 3; do
  for variant in primary challenger; do
    for seed in 22 251; do
      python -B research/airway_clearance/fit.py "$fold" "$variant" "$seed"
    done
  done
done
python -B research/airway_clearance/replay.py
python -B research/airway_clearance/monitoring.py
python -B research/airway_clearance/score.py
python -B research/airway_clearance/transfer.py
python -B research/airway_clearance/external.py /tmp/rehabilitation-supplement.doc
python -B research/airway_clearance/plot.py
```
