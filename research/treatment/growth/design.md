## Do the RNA predictions recover the known repurchases?

After the six-drug test, use the complete 15-entry Prestwick repurchase subset from [the published screen](https://pmc.ncbi.nlm.nih.gov/articles/PMC12045047/) and [the prior extraction](https://github.com/difflabai/copd-perturb-gan/pull/110). Outcomes are already known. This is a retrospective diagnostic with a fixed comparison before generating these predictions. No new reserved drugs or donors.

Use parent structures at 1 µM, three emphysema AT2 profiles, three seeds and two blank prompts per batch. The published endpoint is a growth increase on repurchase across a concentration series in human airway basal cells. It differs in cell type, exposure and endpoint from the prompt. Keep secondary organoid findings separate. Missing organoid measurements stay unknown.

For three retest slots, count confirmed growth increases among the top three. Compare the mean of the two reported primary-screen donor Z scores, the lower of the two median blank-adjusted measured RNA projections, and the median blank-adjusted Unified v17 projection. Larger scores first, then name ascending. Report the random expectation and the actual names. Check whether any recovered hits increased bronchosphere area. A failure means these RNA scores have no basis to displace the measured growth comparator. A win would require an independent test.
