# How we tested the survey benefit from a lung function test

[Patient summary](MATCHED_EVIDENCE.md) · [Plan](MATCHED_EVIDENCE_PLAN.md) · [Inputs](same_question/inputs.csv) · [Outcomes](same_question/endpoints.csv) · [Harms](same_question/events.csv)

**Retrospective, 22 December 2026.** We selected this drug after seeing earlier results. We recorded the [design](https://github.com/difflabai/copd-perturb-gan/commit/4740f36a7ad40bd0e015ace79e711ed67d8ce970), [training code](https://github.com/difflabai/copd-perturb-gan/commit/db8ee4c9f2f2267f317d729afed161ac55fd3cd5) and [forecasts](https://github.com/difflabai/copd-perturb-gan/commit/371c674bfd3c5bf46c6505ad09d75c90d153274d) before automated scoring. The outcomes were public and known to us. The comparisons measure errors on a selected drug. They cannot estimate the chance of discovering an effective treatment.

## Breathing, daily life and treatment exposure

The main forecasts used [GLOW1](https://clinicaltrials.gov/study/NCT01005901?tab=results) and [GLOW7](https://clinicaltrials.gov/study/NCT01566604?tab=results), 50 µg nominal once daily through a dry powder device. The [European product](https://www.ema.europa.eu/en/documents/product-information/seebri-breezhaler-epar-product-information_en.pdf#page=2) delivers 44 µg. Participants were at least 40, with at least 10 pack-years and moderate to severe COPD. The same powder and visit help, but geography, background inhaled steroids, withdrawal of other medicines, missed visits and exacerbation history can still differ. We have group data, without a matched comparison by smoking cessation or background treatment.

The input is the difference in trough FEV1, the volume of air blown out in the first second, measured near the next dose. The outcome is how much lower the St George’s Respiratory Questionnaire (SGRQ) score was on treatment. Four points defines an individual responder here. Our separate research screen on the **average** asks a different question.

| Trial and visit | FEV1 advantage (mL) | Mean survey benefit (95% interval) | ParticleGAN | Line |
| --- | ---: | ---: | ---: | ---: |
| [GLOW1 at 26 weeks](https://www.pmda.go.jp/drugs/2012/P201200141/300242000_22400AMX01403_K113_5.pdf#page=8) | 112 | 2.81 (0.93 to 4.70) | 1.05 | 1.39 |
| [GLOW7 at 26 weeks](https://pmc.ncbi.nlm.nih.gov/articles/PMC4293291/) | 136 | 4.92 (p < 0.001) | 1.32 | 1.69 |
| [GLOW2 at 52 weeks](https://www.pmda.go.jp/drugs/2012/P201200141/300242000_22400AMX01403_K112_5.pdf#page=14) | 109 | 3.32 (1.35 to 5.29) | 1.01 | 1.36 |
| [GLOW2 at 26 weeks](https://www.tga.gov.au/sites/default/files/auspar-glycopyrronium-130710-cer.pdf#page=40) | 134 | 3.38 | 1.30 | 1.67 |
| [SHINE at 26 weeks](https://portal.dimdi.de/data/ctr/O-2710973-1-0-4B4D11-20140319095109.pdf#page=14) | 110 | 1.83 (−0.21 to 3.87) | 1.03 | 1.37 |

**Keep the first two rows for scoring.** GLOW2 at a year was a planned secondary check. The last two rows are [later questions](same_question/extra.csv) using the saved weights. We found SHINE while tracing the unresolved first study in [our earlier search](rank_transfer/trials.csv). The registry's first SGRQ table compares a combination to placebo. A separate table and study report identify the glycopyrronium-only arm. Of the ten earlier records for this drug these four trials had the powder, comparator and 26-week survey. This is a retrospective search within that set.

GLOW1 uses the registry's rounded lung volumes (112 mL versus 113 in the paper). GLOW2 at one year uses the reported mean difference, 3.32 versus 3.31 from rounded means. In GLOW7, 288 and 144 had survey means at week 26. The report did not supply a contrast interval in the table we used. We did not use separate arm errors as if independent adjusted estimates.

## How many people improved?

[Raw counts](same_question/powder_counts.csv) and [sensitivity checks](same_question/powder_missing.csv) cover five direct contrasts. GLOW2 at 26 weeks and GLOW7 give response percentages but we could not verify exact response denominators. We kept those percentages. Rounding before subtraction explains small differences from the [chart](same_question/response.csv).

| Comparison | Improved, drug vs other | Extra per 100, crude (95% interval) | All starters, extreme range |
| --- | --- | ---: | ---: |
| [GLOW1](https://www.pmda.go.jp/drugs/2012/P201200141/300242000_22400AMX01403_K113_5.pdf#page=8) vs placebo | 285/502 vs 114/246 | +10.43 (+2.81 to +17.90) | +0.52 to +18.47 |
| [SHINE](https://portal.dimdi.de/data/ctr/O-2710973-1-0-4B4D11-20140319095109.pdf#page=14) vs placebo | 260/430 vs 111/196 | +3.83 (−4.39 to +12.16) | −8.94 to +16.77 |
| SHINE vs tiotropium | 260/430 vs 254/450 | +4.02 (−2.49 to +10.47) | −4.68 to +11.62 |
| [GLOW2 at 52 weeks](https://www.pmda.go.jp/drugs/2012/P201200141/300242000_22400AMX01403_K112_5.pdf#page=14) vs placebo | 271/499 vs 126/248 | +3.50 (−4.06 to +11.05) | −3.42 to +10.06 |
| GLOW2 at 52 weeks vs tiotropium | 271/499 vs 149/251 | −5.05 (−12.40 to +2.48) | −10.71 to +1.30 |

The final column fills the gap between the reported response table and **all starters** in opposite directions. It describes possible values conditional on those records, without sampling uncertainty. [GLOW1](https://clinicaltrials.gov/study/NCT01005901?tab=results) carried forward missing survey components. [SHINE](https://clinicaltrials.gov/study/NCT01202188?tab=results) allowed earlier answers within time limits. GLOW2 has more survey records than completers. These bounds cannot recover the real answer at a missed visit. SHINE and GLOW2 used open-label tiotropium. [Blinded GLOW5](https://doi.org/10.1186/1471-2466-14-4) compared the two inhalers for 12 weeks. Response was 55.2% versus 54.0% (adjusted odds ratio 1.11, p = 0.575). The mean score difference was 0.65 (−1.19 to 2.50), lower favoring glycopyrronium in that convention. None establishes equivalence on the survey.

**How many improved and stayed?** We used the [registered completion counts](same_question/followup.csv). Even the overlap of a recorded response and study completion is unknown. With R responses, C completers and N starters it can range from max(0, R + C − N) to min(R, C). In GLOW1 the difference could be −9.07 to +30.89 per 100. Every [joint range](same_question/joint.csv) spans zero. Finishing a study need not mean continuing medication. Trial exits attributed to adverse events were 30/552 vs 16/270, 13/475 vs 10/234, 40/529 vs 29/269 and 4/306 vs 2/154 for GLOW1, SHINE, GLOW2 and GLOW7. Deaths listed as a reason for leaving are a separate field. The registries lack a complete mortality count here. See [serious events and exits](same_question/tolerability.csv).

## Do attacks tell a different story?

**Post hoc check.** We kept time to first moderate or severe exacerbation separate from the number of attacks per year. Ratios below one favor glycopyrronium. Each row uses its own follow-up. Raw counts are susceptible to early exits. The time analyses use the reports’ adjusted estimates.

| Study vs placebo | People with an attack | Fewer per 100, crude (95% interval) | First attack hazard ratio | All attacks rate ratio |
| --- | --- | ---: | ---: | ---: |
| [GLOW1, 26 weeks](https://pmc.ncbi.nlm.nih.gov/articles/PMC3266210/) | 93/532 vs 63/260 | 6.75 (0.83 to 13.06) | 0.69 | 0.72 |
| [SHINE, 26 weeks](https://portal.dimdi.de/data/ctr/O-2710973-1-0-4B4D11-20140319095109.pdf#page=22) | 89/473 vs 60/232 | 7.05 (0.62 to 13.87) | 0.58 | 0.63 |
| [GLOW7, 26 weeks](https://pmc.ncbi.nlm.nih.gov/articles/PMC4293291/) | Counts unresolved | Unavailable | 0.72 | 0.71 |
| [GLOW2, 52 weeks](https://pmc.ncbi.nlm.nih.gov/articles/PMC3485572/) | 172/524 vs 107/266 | 7.40 (0.35 to 14.54) | 0.66 | 0.66 |

The GLOW1 rate interval includes one. Both GLOW7 comparisons remain uncertain (p = 0.153 and 0.119). Against tiotropium the attack rate ratios were [1.09 (0.81 to 1.45)](https://portal.dimdi.de/data/ctr/O-2710973-1-0-4B4D11-20140319095109.pdf#page=25) and [0.82 (0.61 to 1.09)](https://www.pmda.go.jp/drugs/2012/P201200141/300242000_22400AMX01403_K112_5.pdf#page=17). SHINE's report lists 0.53 on glycopyrronium per year versus 0.52 in the registry. Use the published adjusted ratios, without combining rounded rates. [Sources and ratios](same_question/attacks.csv) · [Count differences](same_question/flares.csv)

## Separate test of a nebulizer

These 12-week groups received glycopyrrolate twice daily. This [US presentation was discontinued](https://pharmacy.ca.gov/about/recall_alerts/063023_sunovion.pdf#page=1). Shared placebo arms cannot count twice. We used [all collected data, tables 8 and 11](https://www.accessdata.fda.gov/drugsatfda_docs/nda/2017/208437Orig1s000StatR.pdf#page=21). Mean benefits are positive for treatment. The [responder tables](https://www.accessdata.fda.gov/drugsatfda_docs/nda/2017/208437Orig1s000StatR.pdf#page=42) give adjusted odds separately.

| Study and amount | Mean benefit (95% interval) | Forecast | Improved by four points | Adjusted odds ratio (95% interval) |
| --- | ---: | ---: | --- | ---: |
| GOLDEN 3, 25 µg | 3.37 (1.17 to 5.56) | 0.88 | 94/189 vs 71/179 | 1.49 (0.97 to 2.27) |
| GOLDEN 4, 25 µg | 3.09 (0.92 to 5.25) | 0.73 | 80/183 vs 55/186 | 1.91 (1.22 to 2.98) |
| GOLDEN 3, 50 µg | 1.48 (−0.74 to 3.70) | 0.96 | 79/179 vs 71/179 | 1.22 (0.79 to 1.87) |
| GOLDEN 4, 50 µg | 3.69 (1.54 to 5.84) | 0.66 | 74/188 vs 55/186 | 1.54 (0.99 to 2.40) |

In that order, the [on-treatment paper](https://www.resmedjournal.com/article/S0954-6111%2817%2930210-X/fulltext) gives 3.072, 3.585, 1.848 and 3.557. [GOLDEN 3](https://clinicaltrials.gov/study/NCT02347761?tab=results) lists the placebo mean as −0.844 versus −0.884 in table 11. [GOLDEN 4](https://clinicaltrials.gov/study/NCT02347774?tab=results) differs only by rounding on mean benefit. We kept the registry values separately. The GOLDEN 3 high-dose heading lists 217 vs 218 randomized in the analysis table, GOLDEN 4 lists 217 vs 214 in both active arms. [Both denominator checks](same_question/missing.csv) allow a reversal in every group when unassessed people are assigned opposite outcomes. GOLDEN 3 lacks a verified count for exits specifically due to adverse events.

## How well did ParticleGAN predict the size of the benefit?

We excluded glycopyrronium, aclidinium, tiotropium, umeclidinium and revefenacin. The [main training data](same_question/training.csv) cover 27 trials of 16 drugs. Each drug had equal weight, divided between its trials. The outcome of the treatment being tested was held out. Each test trial had one vote. Every main test input lay inside the range of magnitudes in training.

| Method | Average absolute error in SGRQ points, lower is better |
| --- | ---: |
| **ParticleGAN, main estimate** | 2.68 |
| Line through zero on real trials | 2.32 |
| Average of similar real trials | 2.60 |
| Assume no effect | 3.87 |
| ParticleGAN with unrelated inputs and outcomes | 3.94 |
| ParticleGAN without added training noise | 1.75 |
| ParticleGAN on the first half of training medicines | 1.38 |

At 750, 1,500 and 3,000 steps the main errors were 2.70, 2.71 and 2.68. The two final seeds scored 2.70 and 2.66. Neither beat the best simple method. Leaving out each main trial in turn never gave the main model the lead over all the controls. With half the medicines a line missed by 1.10, less than the corresponding model. Allowing related drugs back in (38 trials of 19 drugs) gave 2.21 for ParticleGAN and 2.09 for nearby trials. The main model and line both ordered the two trials correctly. Neither reached four points for GLOW7. Removing smoothing improved the estimate on this drug. We need other medicines to tell whether that change generalizes.

The half-size run is a sensitivity check on one fixed subset of the same trials. The small number of trials and a single selected drug make comparisons of tuning choices unstable. The calculations do not pool participants, adjust for all the questions tried or convert a screening threshold into a clinical recommendation.

## Reproduce the estimates

1. [Assemble the contrasts](matched_evidence_trial.py). We transcribed the linked evidence into separate endpoint and safety files. Where possible we calculated an unadjusted difference between independent proportions with a 95% Newcombe interval using Wilson limits without continuity correction. Each source’s adjusted analysis stays separate. We retain the original follow-up and event definitions. Figures are rounded for reading.
2. [Fit and freeze](matched_evidence_fit.py). The [ALZ unified_v17 settings](../formulation.active.json) run on [ParticleGAN 0.19.1](RELEASE.md). Standardize within training data, reversing both signs together to enforce symmetry. This adds no trials. The main model learns a joint distribution of input and outcome from batches with independent Gaussian noise of 0.1 on both standardized coordinates and a variance correction. The broken-pair control samples outcomes independently. The plain fit omits this smoothing. We kept [all runs](same_question/runs.csv), including both seeds (22 and 251). All 10 reached 3,000 steps.
3. [Predict](outside_fit.py) on 4,096 draws per checkpoint per seed with inference noise 0.25. Weight outcomes by proximity to the query using a Gaussian with width 0.5 in standardized units. Subtract the estimate after reversing the query sign and halve the difference. Average the final two seed estimates. Use the same sign convention for real-study controls. This clinical model uses trial summaries alone. The [earlier shortlist](PREFERENCES.md) used separate molecular evidence.
4. [Check](matched_evidence_eval.py) the [locked forecasts](same_question/forecasts.json), [every error](same_question/errors.csv), [scores](same_question/summary.csv) and [omitted-trial checks](same_question/comparisons.csv). The stored generators and priors reproduce the recorded draw hashes.

Use Python 3.11 in the [release environment](../requirements.txt) from this directory. Set `WHEEL` to the published wheel for 0.19.1. The following replay uses the committed inputs without fetching trial records.

```bash
set -e
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH=..:../trial_effects
python -B matched_evidence_fit.py --wheel "$WHEEL"
python -B matched_evidence_trial.py --check
python -B matched_evidence_eval.py --check
python -B -m unittest test_matched_evidence
```

For a fresh fit, run the following in the same environment. It trains outside the repository and compares against the committed forecasts.

```bash
MODELS="$(mktemp -d)"
python -B matched_evidence_fit.py --wheel "$WHEEL" --root "$MODELS" --fit $(seq 0 9)
python -B matched_evidence_fit.py --wheel "$WHEEL" --root "$MODELS"
```
