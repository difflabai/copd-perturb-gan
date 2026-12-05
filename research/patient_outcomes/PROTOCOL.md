# Exacerbations in COPD

Can a model predict the exacerbation benefit of an inhaler class in another trial? Compare specific products in direct head-to-head studies and review pneumonia and other harms.

Baker et al., randomized trials compiled as dat.baker2009 (https://wviechtb.github.io/metadat/reference/dat.baker2009.html). Use all placebo-controlled active contrasts with reported event counts. Model log risk ratio for experiencing at least one exacerbation, with lower values favorable. Use inhaled corticosteroid alone, LABA alone, LAMA alone and ICS plus LABA as conditions.

## Retrospective validation

The data are published. Literature-level results and study metadata can already be known. Freeze these rules before model fitting or opening the numerical test table. Retain exact study and treatment identifiers, original source, outcome scale and limitations. A row represents a randomized trial contrast. Participants, trials, model seeds and generated samples have different denominators. Preserve shared controls when reporting uncertainty.

Group all doses, arms and publications from the same identifiable randomized study. Sort unique study IDs by SHA-256 of the fixed prefix `difflab-patient-v17/1/` plus the stable source study ID, ascending. Hold out the first ceiling(N/3) studies and fit on the remainder. Freeze both lists. Report coverage. A treatment condition needs at least two distinct training trials to enter the primary conditional comparison. Report excluded conditions, and the null forecast separately. For count-based contrasts use log risk ratio and the usual count-based standard error. Add 0.5 to every cell only if an arm has zero events or non-events. Omit double-zero event trials from relative-effect fitting and retain their counts. For published estimates, recover the standard error from the 95% limits on the analysis scale. Exclude non-estimable contrasts with a recorded reason.

## Models and decision

Compare no effect, the training-study pooled median and a within-condition median with two pseudo-trials at the pooled median. Within each class, give each study equal weight after averaging contrasts within the same study and class. Use the pooled training median and standard deviation to center and scale model targets. Hold these fixed for prediction. The ParticleGAN learns the distribution of randomized treatment contrasts conditional on the intervention or class. Trial-arm risks and outcomes from a held-out study never enter its forecast.

Use the ALZ NeuroKO Unified v17 formulation on the published ParticleGAN 0.16.2 wheel (SHA-256 `5d5fe74b8c7f3c01897544f8018885e0a91a8e243bfc1c5ea2a017c58cef20a2`). Reuse its 16 latent coordinates, 64 particles, 64-row single-condition batches, two 96-unit tanh layers, generator / critic / particle rates 0.014 / 0.021 / 0.0406, prior regularization 0.02 and training jitter 0.15. Fit 3,000 updates with seeds 22 and 251. Keep the ALZ all-seed leader (epsilon 0.35, rho 6) as primary. Change only transport to the ALZ fresh-seed leader (epsilon 0.45, rho 7.5) as a challenger. Check training-only behavior at 300 and 1,000 updates. At 3,000 updates use sampling jitter 0.25, 512 generated contrasts per seed and condition, and the ensemble mean of the seed medians. Verify completed updates, effective rates and finite predictions. Preserve the model states and individual forecasts. Generating many samples from a few trials supplies no additional patient evidence.

Score one absolute prediction error per trial, averaging errors across its eligible arms. Compare trial-mean absolute error, direction, coverage and per-trial outcomes. Use 10,000 paired whole-trial bootstrap draws (seed 20261205) for the error difference against the shrinkage baseline. Promote only if error improves by at least 10% over the stronger of the two empirical forecasts, the upper 95% bootstrap error-difference bound against the shrinkage comparator is below zero, and at least five independent held-out trials contribute. A tie, poorer result or small comparison retains the empirical approach. Assess the two frozen v17 settings separately and keep the challenger exploratory. Never promote a therapy on this model score alone.

## Treatment decision

Use directly randomized contrasts to describe observed benefit, duration, baseline risk where available, harms and population. Prefer a documented direct comparison for a practical product choice. Seek a distinct trial for external calibration and screen for overlapping participants. Prediction failure is grounds to change the ranking method. It leaves the underlying clinical evidence intact. A clinical benefit on one endpoint does not establish repair or an individual treatment response.

## Independent clinical check

POET-COPD (NCT00563381). Forecast tiotropium versus salmeterol as LAMA minus LABA on the log-risk-ratio scale. Compare with the proportions experiencing one or more exacerbations by one year where reported. Report the time-to-first hazard ratio and recurrent-event rate ratio as separate endpoints. Record exacerbation history, device and relevant harms. Verify trial identity against every fitting and test study. For this external forecast reuse the frozen training-only fits, without test-driven refitting. If an intervention has fewer than two fitting trials, mark its conditional forecast unavailable. Retain the empirical estimate and the direct clinical evidence with explicit coverage.

### Publication overlap audit

Before scoring the reserved outcomes, we identified Casaburi 2000 and Donohue 2002 as subset reports included in Casaburi 2002 and Brusasco 2003, respectively. Retain the fuller report as one study cluster and list the earlier arms among the exclusions. Recompute the hash split and refit all four models. The initial fits used publication labels and were discarded before scoring. The pooled studies count as one validation unit each. [Study identity audit](https://pmc.ncbi.nlm.nih.gov/articles/PMC6544812/) · [Brusasco pooled report](https://pubmed.ncbi.nlm.nih.gov/12728159/)
