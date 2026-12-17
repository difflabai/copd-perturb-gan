# Which missing results can actually change the comparison?

17 December 2026. This is an audit of **published** drug predictions. No new fitting. Earlier outcomes and the sizes of overlaps are known. The original treatment decisions, experimental endpoints and two-level checks stay unchanged.

## Three questions, fixed in each study

* Does access to the extra lab change the ten selected drugs? Compare the two fixed regressions.
* Does access to the extra lab change ParticleGAN’s choices? Compare the two searches with the same seed, once for seed 22 and once for 251. Both the learned weights and the inputs can change.
* Does the generated cell pattern change the ten choices? Hold the extra-lab search weights fixed and replace the generated inputs with their measured counterparts. Run this for each seed separately. This isolates the input substitution within that fitted rule. The two seeds are not independent drug studies.

Use the 15 original-panel head-to-head comparisons these questions define, among the 95 complete rankings from the new comparison in each study. Keep the earlier 33-list results distinct. Count a drug once per disease in the union, even if it matters in several comparisons. Do not pool across diseases to claim treatment benefit.

## What can a missing measurement tell us?

Cancel medicines chosen by both rules. For the question of how many of the ten drugs pass both original lab checks, a shared result contributes the same amount whether it succeeds or fails. Keep earlier misses fixed and treat every other result on an unshared drug as zero or one. Report the entire possible difference between lists, including ties. A drug on neither list has no impact. This is exact for the original pass count on these fixed sets. It says nothing about replacing failed drugs, changing the endpoint, ordering inside the ten, full-ranking accuracy or novel therapies.

For each open difference record the [earlier coverage cost](../equal_repeats/PLAN.md) under the existing recorded free blood limit. A reading on a separate plate at a distinct drug level counts separately. Count the minimum further readings to reach two plates at two levels for the subset with known exposure and identity. Do not count missing exposure as zero cost. Keep the study-dependent case separate. This is a lower bound on coverage. Earlier disagreement, additional assays, viability, tissue concentrations, meaningful function, independent donors, safety and patient benefit still need their own evidence.

Show which differences overlap [the revised growth-supported plans](../active_parent/PLAN.md). Even a complete plan may test a different pair of drug levels. Count the overlap as help with prioritizing new tests only. Check also whether the same lab results predict a different outcome on a repeat or in unrelated cells. Never impute a missing clinical or experimental result from a model.
