# What can we measure about repair and preservation in emphysema?

An osteoglycin fragment warrants an independent test in human COPD cultures. In a separate population with emphysema from severe inherited alpha-1 antitrypsin deficiency, randomized augmentation therapy slowed the loss of CT lung density at full inspiration. Predicting an individual patient's later scan from early measurements proved harder. The last observed density gave the smallest mean absolute error among the prespecified methods. [Frozen protocol](PROTOCOL.md)

![Individual culture observations in two osteoglycin experiments, alongside three estimates of lung density preservation during randomized augmentation therapy](outcomes.png)

Left, each dot is one plotted culture measurement and horizontal lines give the means. The source does not identify the treated counterpart of each vehicle dot. Right, points and 95% confidence intervals come from three scan definitions in the same RAPID trial. Positive values favor augmentation. These experiments involved different populations and treatments.

## A research decision for osteoglycin

The original study measured how often cells from stage IV COPD lungs formed organoids. We recovered the five control and five treated markers per panel from the source PDF. At a nominal concentration of 300 nM, mean colony-forming efficiency rose from 1.53% to 1.90% with intact osteoglycin and from 1.43% to 2.07% with the fragment. The figure 6 legend says the controls were shared, although the plotted control values in these two panels differ. The paper supplies no donor key to reconcile them. We used the control shown in each panel and counted the experiments separately. A direct comparison of the two formulations remains unresolved. [Original study, figures 4j and 6f](https://pmc.ncbi.nlm.nih.gov/articles/PMC11937367/)

At least four of five paired cultures improved in each experiment. With five pairs and only three positive changes, even the largest possible paired t statistic is √6, below the two-sided 5% threshold of 2.776. We also checked every possible pairing against the reported test while moving each marker and calibration tick by up to two native image pixels. At least four fragment pairs cleared the prespecified gain of 0.25 percentage points. For intact osteoglycin the corresponding lower bound was two. That threshold quantifies an assay response. Its relationship to lung function in people is unknown. [Enumeration](cultures.py) · [Bounds](culture_bounds.json)

A proposed independent replication would count each new donor once. A fragment gain exceeding 0.25 points over matched vehicle in at least 15 of 20 donors would reject a response fraction of one half or less at a one-sided error rate of 2.07%. Power would be 80.4% if 80% truly respond. The design uses an assumed response rate. These 20 donors have yet to be studied. Include intact osteoglycin as a secondary comparator. Further development would also need evidence of viable cells, achievable active exposure and recovery of an epithelial function that was measurably impaired before treatment. [Exact design calculation](replication_design.json)

## What changed in patients

RAPID randomized 180 people with severe hereditary deficiency and emphysema. Annual lung-density loss at full inspiration averaged 1.45 g/L on augmentation and 2.19 g/L on placebo. The difference was +0.74 g/L/year (95% CI +0.06 to +1.42). Combining full inspiration with resting expiration gave +0.62 (−0.02 to +1.26). The two-year shuttle-walk contrast was −13 m (approximate 95% CI −50 to +24), and the respiratory quality-of-life difference was −1.1 points (−6.3 to +4.1). Serious adverse events affected 28/93 and 28/87 people. In the extension both groups received augmentation and both continued losing density. The observed evidence supports slower structural loss in this particular deficiency. Recovery of lung tissue or daily function in smoking-related COPD remains unproven. [RAPID publication](https://pubmed.ncbi.nlm.nih.gov/26026936/) · [Randomized outcomes](https://clinicaltrials.gov/study/NCT00261833?tab=results) · [Extension](https://clinicaltrials.gov/study/NCT00670007?tab=results)

EXACTLE independently found a volume-adjusted +1.47 g/L difference over 24–30 months (p = 0.049). The unadjusted difference from the registry was +1.23 g/L (approximate 95% CI −0.94 to +3.40). SPARTA enrolled 345 participants and had no registry results on December 7, 2026. For its three-year standard-dose comparison, the archived model predicts +0.12 g/L. Extrapolating RAPID's full-inspiration difference gives +2.22 g/L. The study's randomized comparison is needed to assess the higher dose. [EXACTLE](https://pmc.ncbi.nlm.nih.gov/articles/PMC2740846/) · [SPARTA](https://clinicaltrials.gov/study/NCT01983241) · [Frozen forecasts](prospective.json)

## Do early scans predict later density?

The published supplement shows 16 randomly selected participants. We recovered 95 measurements. Fourteen participants had enough early follow-up to estimate a slope. Twelve had both a switch-period scan and a scan near year four. The authors' caption calls the measurement combined density and the axis says full inspiration. We retained the plotted units and used separately identified endpoints for the trial comparisons. [Source study and supplement](https://pmc.ncbi.nlm.nih.gov/articles/PMC5651313/)

All 16 fits used the released ParticleGAN 0.16.2 wheel and the shared ALZ Unified v17 formulation. Four whole-person folds, two recipe variants and two seeds preserved participant separation. The protocol, early scans, fitted states and forecasts were committed before numerical extraction of the extension outcomes. Earlier published trial-level findings were already known. The estimated between-person slope variance after accounting for residual variation reached zero in every training fold, giving zero weight to each person's early slope deviation. [Shared trainer](../replication_priorities/risk_readout/train.py) · [Early forecasts](forecasts.json)

| Two-year forecast from the switch scan | Mean absolute error, g/L |
| --- | ---: |
| Last scan carried forward | 2.00 |
| Mean active-treatment slope | 2.24 |
| Primary ParticleGAN | 2.28 |
| Individual early slope carried forward | 3.58 |

The model missed the improvement criterion in both original treatment groups. The bootstrap interval for its excess error versus the last scan was −0.50 to +1.03 g/L with the forecasts fixed. Smoothing the starting scan gave errors of 1.60 for persistence and 1.91 for ParticleGAN. A second image-extraction method recovered all 95 markers and the same ordering. Twelve people provide little precision for ranking individual prognosis. [Participant results](results.json) · [Independent digitization](digitization.json)

## Reproduce

Run from this directory with Python 3.11, NumPy, SciPy, Pillow, Matplotlib and Poppler. The training environment is documented with the shared trainer. The commands check archived results against public sources. To reproduce model states, run the training command for each variant, seed and fold.

```bash
python -B profiles.py initial
python -B profiles.py extension
for variant in primary challenger; do
  for seed in 22 251; do
    for fold in 0 1 2 3; do
      python -B prediction.py train "$variant" "$seed" "$fold"
    done
  done
done
python -B prediction.py freeze
python -B score.py
python -B cultures.py
python -B trials.py
python -B verify.py
python -B figure.py
```
