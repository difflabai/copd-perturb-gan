# Does low inspiratory flow justify switching to a nebulizer in severe COPD?

For people who could use both devices, low inspiratory flow and severe obstruction did not identify a group with better average airflow on nebulized revefenacin than on dry-powder tiotropium. In the independent double-dummy trial, the 85-day difference in trough FEV₁ was **−23 mL** (95% CI −61 to +14, p = 0.22). The upper limit was below both the earlier subgroup estimate (+49 mL) and the frozen ParticleGAN forecast (+55 mL). Eligibility specifically required the participant or a care partner to be able to prepare and administer both treatments. Someone unable to use the dry-powder device faces a different decision. [Registered results and eligibility](https://clinicaltrials.gov/study/NCT05165485?tab=results) · [Frozen protocol](PROTOCOL.md)

![Forecast and measured mean airflow changes for each treatment, and randomized treatment differences with 95% intervals](airflow_transfer.png)

Both trials compared daily revefenacin 175 µg via jet nebulizer with tiotropium 18 µg via HandiHaler. The flow measurement used simulated **Diskus** resistance. Neither trial isolated a device effect from a drug effect. Both required at least 10 pack-years of smoking exposure. The newer trial enrolled current or former smokers with FEV₁ below 50% predicted and inspiratory flow below 55 L/min. The original study used a 60 L/min cutoff and included a wider range of disease severity. Its overall day-29 difference was +17 mL (95% CI −27 to +61). The +49.1 mL estimate (6.3 to 91.9) came from its prespecified severe subgroup. The flow-bin plots were post hoc. [Earlier randomized trial, Table 2 and Figure 2B](https://doi.org/10.15326/jcopdf.6.4.2019.0137) · [Replication analysis plan](https://cdn.clinicaltrials.gov/large-docs/85/NCT05165485/SAP_001.pdf)

The practical decision starts with whether the person can use the device and what their breathlessness prevents them from doing. NICE advises considering nebulized therapy for disabling breathlessness despite maximal inhaler treatment and checking for improvement in symptoms, daily activities, exercise capacity or lung function before continuing. The trial directly informs the airflow comparison for people able to use either device. [NICE COPD guidance, recommendations 1.2.26–1.2.29](https://www.nice.org.uk/guidance/ng115/chapter/Recommendations#delivery-systems-used-to-treat-stable-copd)

## What happened in the independent trial?

| Visit | Dry-powder tiotropium, mean FEV₁ change | Nebulized revefenacin, mean FEV₁ change | Adjusted nebulizer minus dry powder (95% CI) |
|---|---:|---:|---:|
| Day 30 | +81 mL | +83 mL | +2 mL (−29 to +32) |
| Day 60 | +79 mL | +73 mL | −6 mL (−40 to +29) |
| Day 85, primary | +101 mL | +78 mL | −23 mL (−61 to +14) |

A shift was visible by the first month. Compared with the original severe subgroup, the repeat trial’s day-30 dry-powder gain was 58 mL larger and the nebulizer gain 11 mL larger. Recorded day-85 FEV₁ gains of at least 80 mL occurred in **63/189 (33.3%)** on revefenacin and **83/191 (43.5%)** on tiotropium. The crude difference was −10.1 percentage points (descriptive Newcombe 95% CI −19.6 to −0.3). The registered adjusted odds ratio was 0.60 (0.39 to 0.92). This secondary analysis followed a failed primary superiority test. The registry counted missing day-85 responses as nonresponses. The response threshold measures spirometry, and the registry did not report a standalone breathlessness or daily-activity benefit. [All seven registered outcomes](replication.csv) · [Response difference](responder_difference.csv)

The registry enrolled 404 people. Two sites accounting for 23 enrollees were excluded for data-integrity concerns. Of the remaining 381 randomized, one assigned revefenacin did not start, leaving 380 treated. Study completion was 147/190 randomized to revefenacin and 156/191 to tiotropium. All-cause serious adverse events affected 16/189 versus 15/191 treated participants, with no deaths. The composite of exacerbation, clinical deterioration or premature study termination occurred in 58/176 versus 56/174 evaluable participants (hazard ratio 1.00, 95% CI 0.69 to 1.45). It includes discontinuation and does not measure exacerbation alone. [Disposition and safety](disposition.csv) · [Registry definitions](https://clinicaltrials.gov/study/NCT05165485?tab=results)

As a sensitivity calculation, hold the 380 recorded binary statuses fixed and add the other 24 people back, varying both possible outcomes and all possible treatment splits for the 23 excluded enrollees. The crude nebulizer response difference ranges from −16.4 to −2.6 points. Among the 380 already counted, reclassifying 20 additional revefenacin participants as responders, with tiotropium fixed, would erase the crude difference. The registry does not identify all missing individual responses. These are arithmetic bounds under different assumptions, without sampling uncertainty. [All allocation bounds](exclusion_bounds.csv)

## How the model performed

We trained separate models on the published source distributions of 70 evaluable severe-COPD participants per drug. Each model saw 24 points from five boxplots: flow-bin index, cumulative probability, and change in FEV₁. We omitted one unresolved median per drug. The published data do not contain 140 individual records. For each target flow bin and probability we queried the 128 nearest generated profiles in source-standardized flow and probability coordinates, averaged the two seed readouts and integrated the resulting curves. We fixed both arm forecasts in `1af4b6b` before inspecting the target’s numerical outcomes. This is a retrospective test against a separate randomized study. [Extraction and participants per bin](source_knots.csv) · [Archived forecasts](forecasts.csv)

| Frozen estimate | Predicted day-85 difference | Absolute error |
|---|---:|---:|
| Equal average benefit | 0 mL | 23 mL |
| Earlier overall randomized estimate | +17 mL | 40 mL |
| Earlier severe subgroup | +49 mL | 72 mL |
| ParticleGAN, severe and low flow | +55 mL | 78 mL |
| Interpolate the plotted source quantiles directly | +65 mL | 88 mL |

The primary model predicted +12 mL for tiotropium and +68 mL for revefenacin. The larger error was in the comparator arm (89 versus 10 mL). Forecast differences at 750, 1,500 and 3,000 updates were +68, +59 and +55 mL. An independent sample from the restored final weights gave +54 mL. The two configured variants produced identical tensors at matched seeds. Accounting for the time trend between one and three months in a separate 52-week active-comparator study reduced the primary forecast to +52 mL. The repeated visits and generated samples add no participants. [Errors by checkpoint](scores.csv) · [Restored inference](replay.csv) · [FDA study 0128, Table 9](https://www.accessdata.fda.gov/drugsatfda_docs/nda/2018/210598Orig1s000StatR.pdf#page=29)

### Could a different mix of low-flow patients explain the miss?

The source curves approximately recovered the source’s observed proportions improving by more than 100 mL. ParticleGAN estimated 22% on tiotropium and 42% on revefenacin, versus the observed 26% and 41%. At the new trial’s threshold of at least 80 mL the model predicted 18% and 52%, a **34-point advantage for revefenacin**, compared with the observed 10-point disadvantage. The worst and best source-bin response differences among the four eligible bins were +24 to +47 points with ParticleGAN and +16 to +61 with direct interpolation. Changing the proportions of those bins alone cannot recover the target point estimate while keeping their fitted response curves fixed. The target did not publish bin-specific outcomes. This analysis cannot locate who benefits within the low-flow population. [Source calibration](source_check.csv) · [Bin-specific forecasts](bin_forecasts.csv) · [Post hoc mix check](flow_mix.csv)

For the primary forecast we treated three quarters of the source’s 52–<56 L/min bin as eligible, assumed those members resembled their bin, and used common weights based on pooled source counts. Including none or all of that bin gave +57 or +55 mL with ParticleGAN. The source boxplots alone leave substantial uncertainty about mean benefit: allowing any monotone quantile curve through the visible marks gives −47 to +178 mL for the source-weighted contrast. With 75% of the partial bin retained, also allowing selective inclusion within it and ±8 mL figure reading error gives a +7 to +79 percentage-point range for the source-weighted response contrast. These ranges describe uncertainty in reconstructing source distributions. They do not cover sampling or treatment differences between trials. [Quantile bounds](quantile_bounds.csv) · [Partial-bin sensitivity](cutoff_bounds.csv) · [Unresolved median sensitivity](unresolved_medians.csv)

## Reproduce

Use the repository’s ParticleGAN 0.16.2 environment with NumPy, PyTorch, pandas, Pillow, statsmodels, Matplotlib and Poppler. The source reader verifies the original article and FDA review hashes. The scoring program verifies the registered results snapshot. The fit checks the current PyPI wheel and the exact ALZ Unified v17 specification. Default commands verify tracked files. Run from this directory.

```sh
cache=/tmp/copd-inspiratory-delivery
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B source.py "$cache"
python -B fit.py --jobs 8
python -B forecast.py
python -B replay.py
python -B source_check.py
python -B score.py "$cache"
python -B transport.py
python -B figure.py
```
