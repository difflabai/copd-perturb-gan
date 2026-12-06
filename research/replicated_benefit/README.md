# Which add-on treatments repeatedly reduced COPD exacerbations?

Of the four programs in this panel, dupilumab met the two-trial test for fewer moderate or severe exacerbations after adjustment across drugs. In two trials of patients with recurrent exacerbations and elevated blood eosinophils, it prevented about 32 and 44 exacerbations per 100 patient-years.

## What the randomized trials show

BOREAS and NOTUS compared add-on dupilumab 300 mg subcutaneously every two weeks with placebo in people with symptomatic COPD, a smoking history of at least 10 pack-years, recurrent exacerbations despite maintenance inhalers and blood eosinophils of at least 300/µL. The moderate/severe exacerbation rate ratios were 0.70 (95% CI 0.58 to 0.86) and 0.66 (0.54 to 0.82). Rates per patient-year were 0.78 versus 1.10 and 0.86 versus 1.30, respectively. These count recurrent episodes. FEV₁ improved in both trials. The between-arm week-52 respiratory quality-of-life difference was inconclusive in NOTUS. Serious adverse events and discontinuations due to adverse events were balanced in BOREAS. The clinical benefit here concerns prevention of attacks in the enrolled population. [BOREAS](https://doi.org/10.1056/NEJMoa2303951) · [NOTUS](https://doi.org/10.1056/NEJMoa2401304)

For dupilumab the adjusted two-trial p-value was 0.00137 for any reduction and 0.0334 for at least a 10% reduction. Only the first met our one-sided 0.025 threshold after adjustment. MATINEE found a rate ratio of 0.79 (0.66 to 0.94) for mepolizumab in participants with eosinophils of at least 300/µL receiving triple inhaled therapy. The favorable 100 mg estimate from METREO had multiplicity-adjusted P=0.07 in the original trial. ENHANCE assessed exacerbations outside its primary lung-function testing hierarchy. Efficacy in one enriched population cannot establish superiority to another drug studied in different patients. [METREX and METREO](https://doi.org/10.1056/NEJMoa1708208) · [MATINEE](https://doi.org/10.1056/NEJMoa2413181) · [ENHANCE](https://doi.org/10.1164/rccm.202306-0944OC)

## An independent trial outside the original panel

RESOLUTE tested whether selecting a higher-risk population improved the evidence for benralizumab. Participants had at least 10 pack-years, blood eosinophils of at least 300/µL at screening and maintenance inhaler treatment. In the prespecified primary group with at least three prior-year exacerbations, rates were 2.04 versus 2.46 per patient-year (241 versus 249 analyzed). The adjusted rate ratio was 0.83 (95% CI 0.66 to 1.05, P=0.1172). The broader group with at least two previous attacks had a rate ratio of 0.91 (0.74 to 1.11) and overlaps the primary group. In the primary subgroup the week-56 difference in SGRQ quality-of-life change was −2.09 points (−5.07 to +0.89). Across the reported safety groups, serious adverse events occurred in 155/331 versus 186/345 people. Those counts include events related to the underlying disease. We counted the trial once. The model gave the primary comparison a 48% probability of a favorable interval at its achieved precision. The three available benralizumab trials leave the reduction in these settings uncertain. [RESOLUTE registry results, posted November 2026](https://clinicaltrials.gov/study/NCT04053634?tab=results) · [GALATHEA and TERRANOVA](https://doi.org/10.1056/NEJMoa1905248)

## Evidence for benefit in at least two trials

The outcome is a lower recurrent moderate/severe exacerbation rate. For each drug we test the hypothesis that at most one distinct trial population benefited beyond the specified margin. One exceptionally positive trial cannot establish replication. The Bonferroni partial conjunction test uses the second-smallest one-sided trial p-value multiplied by the number of trials minus one. Holm adjustment covers the four drugs within the disease. The primary margin is any benefit, with a one-sided family threshold of 0.025. Larger margins are illustrative, with separate adjustment at each margin. This retrospective test uses selected public trials and unadjusted endpoint contrasts. Each trial’s original outcome hierarchy and multiplicity analysis still matter. [Protocol](PROTOCOL.md) · [Partial conjunction method](https://doi.org/10.1111/j.1541-0420.2007.00984.x)

| Drug | Distinct trials | Two-trial p | Adjusted p |
|---|---:|---:|---:|
| Benralizumab | 2 | 0.1984 | 0.1984 |
| Dupilumab | 2 | 0.0003 | 0.0014 |
| Ensifentrine | 2 | 0.0250 | 0.0750 |
| Mepolizumab | 3 | 0.0291 | 0.0750 |

One-sided p-values approximate the reported contrast likelihood from its effect and lower-side 95% confidence width on the analysis scale. Rounding can move a nominal boundary. [All trial estimates and margins](evidence.csv) · [Adjusted results](replication.csv)

## Could the first trial predict a favorable confirmation?

We replayed the 16 previously fitted ALZ Unified v17 checkpoints for the four drugs using ParticleGAN 0.16.2. In each case the model had seen one initial estimate from each of three other drugs. We reweighted its draws by the first estimate for the target drug, gave each seed equal weight, and integrated over the uncertainty of a separate confirmation estimate. The event is a lower two-sided 95% normal confidence limit exceeding the chosen margin. These probabilities describe a trial result. They cannot estimate a particular patient’s chance of benefiting. The reported rate ratios come from recurrent-event models. Their confidence limits and p-values can reflect trial-specific adjustments. [Earlier model fits](../trial_replication/README.md) · [Forecast code](forecast.py)

In the first column of probabilities the later trial supplies its achieved standard error. The second column assumes the later trial has the same standard error as the earlier one. This second calculation can run before anyone knows the later trial’s size or outcome. We added it after inspecting the achieved-precision results. [Planning amendment](PLANNING.md) · [Probability curves at three levels of planned precision](planning_curves.csv)

| Confirmation trial | Probability at achieved precision | Probability at first-trial precision | Favorable interval observed |
|---|---:|---:|---|
| TERRANOVA | 69% | 63% | No |
| NOTUS | 75% | 77% | Yes |
| ENHANCE-2 | 26% | 22% | Yes |
| METREO | 54% | 61% | Yes |
| MATINEE | 63% | 61% | Yes |

Both scores measure probabilistic accuracy and smaller values are better. We averaged over confirmations within a drug before averaging across the four drugs. The Gaussian method learns a mean and variance from the other three initial trials. The empirical method retains the three discrete estimates. Both update with the target drug’s first result. The same-drug method propagates its first estimate and sampling uncertainty. The zero-benefit model has a 2.5% one-sided false-positive probability at the primary margin.

| Forecast | Brier, achieved precision | Brier, first trial’s precision | Log loss, achieved | Log loss, first trial’s precision |
|---|---:|---:|---:|---:|
| ParticleGAN | 0.3146 | 0.3019 | 0.8352 | 0.8142 |
| Three other drug estimates | 0.3144 | 0.3017 | 0.8348 | 0.8139 |
| Gaussian model | 0.3001 | 0.2905 | 0.7992 | 0.7785 |
| Same drug’s first trial | 0.1903 | 0.1847 | 0.5556 | 0.5406 |
| Fixed zero benefit | 0.7131 | 0.7131 | 2.7730 | 2.7730 |

ParticleGAN missed the prespecified comparison across the three data-based alternatives. At achieved precision, adding between-trial variation of one anchor standard error gave a zero-margin Brier score of 0.2814 and log loss 0.7567. Over the design-based scenarios, the largest absolute difference between the primary ParticleGAN and discrete empirical forecast probabilities was 0.06 percentage points. The two ParticleGAN settings gave identical forecasts. Four distinct drug programs offer limited evidence about calibration in other programs. [Every forecast and observed result](validation.csv) · [Sensitivity to one omitted drug](benchmark.csv) · [Both forecast score comparisons](planning_scores.csv)

## Reproduce

Use the [shared research environment](../clinical_response_replication/README.md). From the repository root, run the following commands.

```sh
python research/verify_formulation.py --check-pypi
python research/replicated_benefit/test_replication.py
python research/replicated_benefit/forecast.py
python research/replicated_benefit/score.py
python research/replicated_benefit/planning.py freeze
python research/replicated_benefit/planning.py score
```
