# Does blood eosinophil count distinguish the benefits and harms of adding an inhaled steroid?

In exacerbation-prone COPD, the benefit of adding an inhaled corticosteroid to two bronchodilators increased with baseline blood eosinophil count. In ETHOS, the 320 µg budesonide triple inhaler had an adjusted recurrent moderate/severe exacerbation rate ratio of **1.03** (95% CI 0.81 to 1.31) at <100 cells/µL, **0.78** (0.70 to 0.87) at 100 to <300, and **0.48** (0.37 to 0.61) at ≥300. Confirmed pneumonia was more frequent on the 320 µg regimen than dual therapy in all three groups. The absolute pneumonia differences across groups were imprecise. [ETHOS subgroup safety and efficacy results, table 2 and figure 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC9738173/)

| Budesonide dose | Baseline eosinophils (cells/µL) | Triple | Dual | Difference per 100 (95% CI) |
|---|---|---:|---:|---:|
| ETHOS 320 | <100 | 18/382 | 7/348 | +2.70 (+0.01 to +5.51) |
| ETHOS 320 | 100 to <300 | 59/1452 | 31/1481 | +1.97 (+0.72 to +3.27) |
| ETHOS 320 | ≥300 | 13/310 | 10/295 | +0.80 (-2.43 to +4.04) |
| ETHOS 160 | <100 | 14/368 | 7/348 | +1.79 (-0.79 to +4.48) |
| ETHOS 160 | 100 to <300 | 52/1438 | 31/1481 | +1.52 (+0.31 to +2.78) |
| ETHOS 160 | ≥300 | 9/318 | 10/295 | -0.56 (-3.60 to +2.34) |

The table shows people with at least one confirmed pneumonia during 52 weeks of treatment. Counts come from ETHOS table 2 and arm-specific safety denominators from supplementary table S2. The trial averaged available eosinophil counts at screening and randomization. The high and middle strata together form the published ≥100 group. Keeping only the three disjoint groups counts each participant once per dose comparison. The two triple-therapy arms share the same dual-bronchodilator controls. [ETHOS trial and supplementary tables](https://pmc.ncbi.nlm.nih.gov/articles/PMC9738173/)

For the 320 µg regimen, the high-minus-low eosinophil difference in excess pneumonia was −1.90 per 100 (95% CI −6.18 to +2.31). The corresponding ratio of exacerbation rate ratios was 0.47, with a conservative approximate interval of 0.26 to 0.81 from the published marginal log-scale intervals. The 160 µg dose gave 0.52 (0.29 to 0.91) for exacerbations. IMPACT independently found a triple-versus-dual exacerbation rate ratio of 0.88 (0.74 to 1.04) below 90 cells/µL and 0.56 (0.47 to 0.66) at or above 310 using different drugs and boundaries. Blood eosinophils can inform discussion of added exacerbation benefit in patients like those enrolled. Pneumonia risk still warrants consideration at every count. A rate of repeat attacks and the proportion of people with pneumonia cannot be subtracted into a patient-level net benefit. [ETHOS rate contrasts](exacerbation_interaction.csv) · [IMPACT treatment-response study](https://pubmed.ncbi.nlm.nih.gov/31281061/)

## How the held-out forecasts performed

With the observed ETHOS dual-therapy pneumonia risk of 10/295 in the ≥300 group, the frozen IMPACT model predicted 6.22% on the higher-dose triple inhaler. The IMPACT arm counts gave 6.42%, and a common odds ratio estimated from the two lower ETHOS strata gave 6.75%. The actual risk was 13/310 (4.19%). Agreement with the overall ETHOS pneumonia rate concealed this subgroup error. The forecast had no eosinophil input and produced the same conditional result for both steroid doses. Across the three eosinophil groups at the 320 µg dose, giving each group equal weight, mean absolute error was 1.06 percentage points with the primary model and 1.04 with the corresponding source-count method.

Every target stratum is held out once. The local estimator uses only the two other strata to estimate a common treatment odds ratio (Mantel–Haenszel with a large-sample 95% interval). The main conditional comparison then supplies the observed comparator risk in the held-out group. That value would require a separate source in prospective use. Errors measure trial-arm probabilities. They do not predict who will experience an event. [Source-only risk forecasts](external.csv) · [Odds ratios from other groups](other_strata.csv) · [Held-out forecasts](predictions.csv) · [Prediction errors by method](scores.csv)

## Reproduction

The retrospective comparisons were specified before fitting the new development cohorts. Source-only models use ParticleGAN 0.16.2, the original ALZ Unified v17 configuration, eightfold event sampling, separate fits per arm, two seeds and both transport settings. Odds correction is applied before averaging seeds. All four prespecified readouts are retained. The treatment risk differences use unadjusted Newcombe intervals. The extreme-group comparison combines independent subgroup bounds by the method of variance estimates recovery. The three-group Q test uses binomial variances and two degrees of freedom. Subgroup intervals and P values are exploratory. [Protocol](PROTOCOL.md) · [Counts](observed.csv) · [Observed effects](effects.csv) · [Interaction estimates](interactions.csv) · [ALZ formulation](../inputs/formulation.json)

The source arm fits are the same files used in the [previous whole-trial comparison](../regimen_decisions/README.md). Run `python3 research/replication_priorities/pretreatment/exacerbations.py` for the rate-ratio contrast. It widens each 95% interval to an approximate 97.5% interval on the log scale and combines their opposite endpoints. This uses the rounded limits and does not assume independence of the two fitted rate ratios.

From the repository root, verify the scores offline with the first command. With the [pinned training dependencies](../risk_readout/requirements.txt), the loop refits each source member and checks the installed package against the current PyPI wheel.

```sh
root=research/replication_priorities
python3 -B "$root/pretreatment/evaluate.py"
for folder in regimen_decisions; do
  for setting in primary challenger; do
    for seed in 22 251; do
      python3 -B "$root/clinical_events/train_arms.py" enriched "$setting" "$seed" --data-dir "$root/$folder" --check-pypi || exit 1
    done
  done
done
```
