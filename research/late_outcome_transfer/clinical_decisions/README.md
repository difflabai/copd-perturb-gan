# Which maintenance comparison can guide exacerbation prevention?

COLUMBUS randomized 92 patients who had at least three treated COPD exacerbations in the previous year. During twelve months of azithromycin or placebo added to usual care, observed rates were 1.94 versus 3.22 exacerbations per person-year. The adjusted rate ratio was 0.58 (95% CI 0.42–0.79). Diarrhea occurred in 9/47 versus 1/45 participants. MACRO also found fewer exacerbations on treatment in selected high-risk patients, with hearing decrements in 25% versus 20%. An exploratory MACRO analysis found a smoking-by-treatment interaction (P = 0.03). Among current smokers the exacerbation HR was 0.99 (95% CI 0.71–1.38). Use smoking status as a candidate effect modifier requiring independent confirmation. These comparisons address maintenance therapy during exposure. [COLUMBUS randomized trial](https://pubmed.ncbi.nlm.nih.gov/24746000/) · [MACRO trial and harms](https://www.nejm.org/doi/full/10.1056/NEJMoa1104623) · [MACRO smoking subgroup analysis](https://pubmed.ncbi.nlm.nih.gov/24779680/)

RELIANCE randomized 1,032 patients to azithromycin or roflumilast. The registry marks the study complete with no results posted as of December 7, 2026. Its primary outcome is time to first all-cause hospitalization or death. The protocol requires the upper bound of the final, interim-adjusted confidence interval for the azithromycin-to-roflumilast hazard ratio to be below 1.20 for noninferiority in the as-randomized analysis. An upper bound of exactly 1.20 misses this criterion. Superiority requires the protocol's subsequent test. Compare the per-protocol result, adherence, harms and prespecified smoking interaction when results become available. [RELIANCE registry](https://clinicaltrials.gov/study/NCT04069312) · [Trial design and analysis](https://journal.copdfoundation.org/jcopdf/id/1578/Rationale-and-Design-of-the-Roflumilast-or-Azithromycin-to-Prevent-COPD-Exacerbations-Clinical-Trial) · [Registered protocol, section 3.2](https://cdn.clinicaltrials.gov/large-docs/12/NCT04069312/Prot_005.pdf)

A separate observational comparison estimated an azithromycin-to-roflumilast HR of 0.94 (95% CI 0.88–0.99) for first all-cause hospital admission or death in its routine-care cohort. The point estimate and unity provide two reference values for the eventual randomized comparison. Residual confounding and differences in eligibility and follow-up limit transport. The randomized trial's final interval determines the noninferiority result. [Observational target-trial emulation, Table 2](https://www.bmj.com/content/394/bmj-2026-100111)

## Would the archived forecasts change a choice?

At a 2.5-point minimum benefit the primary spread model crossed the threshold, forecasting a 4.93-point reduction in subsequent failure. The observed difference among participants still event-free when treatment stopped went 3.14 points in the other direction. The different risk sets and the absence of an arm continuing treatment preclude using this comparison to decide whether to continue azithromycin. Both binary fits assigned equal outcomes to every arm, so they tied the zero-contrast forecast.

| Forecast | Mean decision loss per 1,000 |
| --- | ---: |
| Observed source odds ratio | 65.41 |
| Half the source log odds ratio | 22.77 |
| No treatment contrast | 0.00 |
| Binary ParticleGAN, primary | 0.00 |
| Binary ParticleGAN, challenger | 0.00 |
| Within-class spread ParticleGAN, primary | 27.63 |
| Within-class spread ParticleGAN, challenger | 32.24 |

Lower values indicate better agreement with decisions based on the observed group risks. The table averages across hypothetical minimum benefits from 0 to 10 percentage points. Loss is measured in event equivalents per 1,000 people, using equal weight across thresholds and intervention arms. These analyst-selected scenarios score the earlier study only. The independent trial outcomes above were never fed into the forecasts. [Frozen sensitivity analysis](PROTOCOL.md) · [All arm decisions and thresholds](decisions.json)

Run `python3 -B decisions.py` from this directory to verify the decision table. Run `python3 -B registry.py` to compare the dated trial extract with the current registry. A change requires checking what the trial posted. [Registry extract](registry.json)
