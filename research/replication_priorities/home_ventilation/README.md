# What can home ventilation achieve after a hypercapnic COPD admission?

For trial-eligible people whose hypercapnia persisted two to four weeks after an acute COPD episode, the strongest result for adding home noninvasive ventilation (NIV) to oxygen was a longer time before readmission or death. In HOT-HMV the median was 4.3 versus 1.4 months, with an adjusted hazard ratio of 0.49 (95% CI 0.31–0.77). Mortality alone was 16/57 versus 19/59. A forecast trained on a stable outpatient trial overstated the observed post-admission survival advantage. [HOT-HMV](https://doi.org/10.1001/jama.2017.4451) · [Stable outpatient trial](https://doi.org/10.1016/S2213-2600(14)70153-5)

## The patients and the decision

The stable outpatient trial enrolled 195 people with advanced COPD and chronic hypercapnia and used ventilation targeted to reduce carbon dioxide. At one year, 12/102 on NIV plus usual care and 31/93 on usual care had died. The trial reported a hazard ratio of 0.24 (95% CI 0.11–0.49). Fourteen people in the NIV arm reported a facial rash managed by changing their mask. [Köhnlein et al.](https://doi.org/10.1016/S2213-2600(14)70153-5)

HOT-HMV selected people with persistent PaCO₂ above 53 mm Hg, hypoxaemia warranting home oxygen and a smoking history of at least 20 pack-years. The measured 12-month risk of readmission or death was 63.4% with NIV plus oxygen and 80.4% with oxygen alone, a 17.0-point reduction (95% CI 0.1–34.0). The raw difference in recorded deaths alone was −4.1 points (unadjusted 95% CI −20.3 to +12.4). The count model cannot represent censoring or the timing of admission. For a planning decision the trial supports using its admission-free survival outcome, with its original uncertainty. It supplies little precision about mortality alone or differences by current smoking status. [Trial](https://doi.org/10.1001/jama.2017.4451) · [Eligibility](https://clinicaltrials.gov/study/NCT00990132) · [Mortality counts](clinical_counts.csv)

In RESCUE, 201 patients were enrolled with elevated carbon dioxide more than 48 hours after acute ventilatory support ended. One-year respiratory readmission or death occurred in 65% versus 64%, and 30/101 versus 29/100 died. These trials used different timing, eligibility, ventilator strategies and comparators. They cannot isolate the treatment effect of waiting a specified number of days. A UK economic analysis of the same HOT-HMV participants estimated £512 additional direct cost per patient over one year (95% CI £36–£990), with estimated quality-adjusted life-years of 0.36 versus 0.31. This is an implementation estimate from the original trial population. [RESCUE](https://doi.org/10.1136/thoraxjnl-2014-205126) · [Within-trial economic analysis](https://doi.org/10.1136/thorax-2022-219653)

## Can the earlier trial predict events in the new setting?

We fitted the source trial arms separately and evaluated every frozen forecast against HOT-HMV. The observed active-minus-comparator difference was **−4.13 percentage points**. Lower Brier scores indicate more accurate event probabilities, weighting the two arms equally.

| Source-only forecast | Active risk | Comparator risk | Predicted difference (points) | Evaluation Brier score |
| --- | ---: | ---: | ---: | ---: |
| Trial arm frequencies | 11.76% | 33.33% | −21.57 | 0.22348 |
| Pooled trial risk | 22.05% | 22.05% | +0.00 | 0.21708 |
| Primary ParticleGAN, positive draws | 11.45% | 34.20% | −22.75 | 0.22413 |
| Primary ParticleGAN, continuous | 11.42% | 32.80% | −21.38 | 0.22400 |
| Challenger ParticleGAN, positive draws | 11.45% | 34.20% | −22.75 | 0.22413 |

The prespecified enriched primary model’s Brier score minus the trial-frequency score was +0.00065 (conditional 95% interval -0.00106 to +0.00226). The interval spans zero, leaving the accuracy difference unresolved. The primary model forecast a mortality reduction of 22.75 percentage points. The observed reduction was 4.13 points. This interval concerns forecast accuracy in the evaluation trial with both trained forecasts held fixed. Ordinary sampling, enrichment, alternate readouts and pooled baselines are retained. [All arm forecasts](forecasts.csv) · [Target effects](effects.csv) · [Score comparisons and intervals](scores.csv)

Using only the stable outpatient trial, the Jeffreys beta-binomial prediction for recorded deaths was **1–15 in the active arm and 10–30 in the comparator arm**. We observed **16 and 19**. Under the assumed common risk in each corresponding arm, the intervals have at least 95% simultaneous posterior predictive coverage. They allow for source estimation error and target sampling variation. A uniform prior gives the same inside/outside conclusions. [Predictive counts under both priors](predictive_counts.csv)

If the comparator risk in the evaluation setting were already known, carrying forward the source risk difference, risk ratio or odds ratio would give active-arm risks of 10.63%, 11.37% or 11.24%, respectively. The observed active-arm risk was 28.07%. This diagnostic uses target comparator outcomes. None of these aggregate methods can identify individual treatment responders. [Comparator diagnostic](comparator_diagnostic.csv)

## Reproduction

This retrospective check used aggregate counts from publicly reported trials. Each model trained on the earlier trial alone. Both ALZ Unified v17 variants use 3,000 updates and seeds 22 and 251. The trainer checks the ALZ specification digest, the installed ParticleGAN release and the downloaded PyPI wheel and code with `--check-pypi`. The forecast and count checks run from the repository root with the saved fits. The loop reproduces the model fits in the pinned CPU environment. [Design](PROTOCOL.md) · [Formulation](../inputs/formulation.json) · [Training environment](../risk_readout/requirements.txt) · [Context counts](clinical_counts.csv)

```sh
root=research/replication_priorities
study="$root/home_ventilation"
python3 -B "$root/clinical_events/evaluate.py" --data-dir "$study"
python3 -B "$study/transfer.py"
for sampling in ordinary enriched; do
  for setting in primary challenger; do
    for seed in 22 251; do
      python3 -B "$root/clinical_events/train_arms.py" "$sampling" "$setting" "$seed" \
        --data-dir "$study" --check-pypi || exit 1
    done
  done
done
```
