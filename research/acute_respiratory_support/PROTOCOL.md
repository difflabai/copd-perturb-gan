# Starting high-flow nasal oxygen or bilevel mask ventilation in an acidotic COPD exacerbation

The clinical decisions are whether high flow can substitute for initial mask ventilation in the populations enrolled, and what rescue capacity that choice requires. Evaluate comfort, carbon dioxide clearance, switching, intubation and death on their original scales. The studies are public. Source review before this plan included arm counts from Tan, Pantazopoulos, Cortegiani and RENOVATE, and RENOVATE's published borrowing sensitivity. This is a retrospective transfer test. No outcome from an evaluated arm enters its model fit.

## Independent COPD trial

Fit the two randomized arms using Tan's Chinese ICU trial counts for the composite of intubation or switching to the other assigned support. (The endpoint is during the treatment episode.) Test the two randomized-arm risks in the independent Greek trial by Pantazopoulos. Use the published assigned-arm counts and retain the differences in protocol, patient selection and follow-up. Compare raw source proportions, Jeffreys-smoothed arm rates, the unstratified source proportion and both ALZ settings. Advance the primary only if it reduces participant-weighted Brier loss by at least 0.005 against each comparator and forecasts the observed risk difference within five percentage points. Report measured uncertainty and how it relates to the Chinese trial's nine-point margin. This numerical comparison does not define a common clinical margin for different studies.

## Does information from other syndromes transport to COPD?

Use RENOVATE's primary Figure 2 counts for intubation or death by day seven. Hold out the entire COPD group. Independently, rotate through the other four clinical groups, always refitting on the remaining four. Each training condition identifies one source group and arm. Draw 4,096 binary outcomes per condition and seed. For each source group form the odds ratio (nasal high flow versus mask ventilation). Combine log odds ratios with inverse-variance weights from source counts with 0.5 added to each cell. Use the same weights for the empirical source comparison. To ensure defined logits, add one-half success and one-half failure to the pooled synthetic event counts across seeds. Draws have no role in estimating biological sample size or uncertainty.

Given the held-out mask group's observed risk, forecast the held-out high-flow risk using the transported odds ratio. The target mask rate is local calibration. Score only the held-out high-flow participants. Compare with equal local risks under both strategies, the empirical inverse-variance log odds ratio, the Mantel–Haenszel odds ratio, and the challenger. The primary must reduce COPD Brier loss by at least 0.005 versus every comparator and have lower participant-weighted loss than each across all five held-out high-flow arms. Report each syndrome once. Never combine this score with scores for device switching.

## How much does a common treatment effect assumption matter?

Use the conditional likelihood of the high-flow event count given each syndrome's randomized margins and total events. Start with a Normal(0, 2.5²) prior on log odds ratio. Multiply the four external log likelihoods by a weight from zero to one and retain full COPD information. Evaluate the posterior probability of an odds ratio below 1.55 and compare with RENOVATE's 0.992 probability criterion. Examine exclusion of each source, the alternative COVID denominator in Table 3, a wider prior, and the absolute risk difference corresponding to 1.55 at the observed COPD mask-arm risk. This unadjusted common-effect sensitivity differs from the trial's covariate-adjusted hierarchical analysis. Audit trial-level comfort and rescue observations for what early physiological improvement can support.

## ParticleGAN

Use the latest PyPI wheel and exact ALZ Unified v17 trainer, primary and challenger, seeds 22 and 251, 3,000 updates, and source-only readouts at 750, 1,500 and 3,000. Preserve all fitted states, final draws and input digests. Freeze fits before comparative scoring.
