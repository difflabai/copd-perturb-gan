# Could more measurements change our choice of model?

17 December 2026. Retrospective. We know the earlier [15 comparisons](DECISIONS.md), the six growth overlaps, the older plots of list size, and three repeated misses in the 46 open results. We saw the three picks unique to the second osteoporosis run with the extra data. We have not run the joint calculation. Keep the [earlier primary comparisons and conditions for a win](../borrow_cells/PLAN.md) unchanged.

## Narrow the decision before filling every gap

An absolute count, a lead by one and a lead by two are different questions. For test planning only, borrow the **size** of the earlier two-hit margin. Here a hit means a pass on both original blood-range checks. The earlier model benchmark used a different endpoint, a single gene test. This extra calculation never replaces it. It cannot prove superiority, statistical significance, reproducibility or benefit to people.

Use the 15 published sets of ten. For each disease ask three questions. Could the extra lab contribute at least two additional passes in the regression? In ParticleGAN, could it contribute at least two **in each run**? Could generated instead of measured profiles contribute at least two in each run with the weights fixed? Assign each unresolved drug one unknown binary result across all lists in that disease. Include the case where studies disagree. Keep recorded misses at zero. Cancel shared drugs. A backward check asks about a lead of two in the opposite direction as well.

For each question compute the exact largest lead the weaker run can attain. Never combine incompatible results on a shared drug. Count minimum numbers of drugs that, if they all fail, exclude the forward lead. Also find the smallest subset whose measured pattern of passes and misses could guarantee the forward lead even if every other outcome counted against it. Retain names and the actual outcomes a guarantee would require. Use no prevalence assumption. Extreme scenarios are logical possibilities, with no probabilities attached.

As a sensitivity check, give zero credit at a [fixed pair with repeated misses](../split_studies/PLAN.md). Keep it separate from the unrestricted case. Count only the minimum missing readings for technical coverage. Do not price an exposure or identity question as zero. A plan that reuses growth data may have different levels. A miss there need not rule out another pair. No missing medicine is reclassified.

## Check whether more data could give a convincing answer

Each of the 15 questions about one run has a limited number of unrelated chemical families where the first list can gain. For any assignment of outcomes, a two-sided family sign flip (as used in the earlier benchmark) has p at least 2 to the power of 1 minus the number of potentially positive families, capped at one, for a positive lead. Flipping all positive terms to their observed signs guarantees a sum at least as big as observed, regardless of the negative terms. Reversing all signs gives the other tail. The bound can be attained here by giving one unique success to each possible positive family, and zero to the rest. Report this best case before any adjustment. No hypothesis test on imputed outcomes.

Keep the old methods, their weights, exposure and growth requirements, study limitations, model controls, and both seeds. Include a reproducible offline calculation and tests against exhaustive small problems. No retraining, new participants, new assay results or clinical recommendations.
