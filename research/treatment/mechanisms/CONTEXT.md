# Does changing the cell input carry information about where a drug will act?

12 December 2026 · Secondary, fixed before examining any of the reserved RNA in the [family test](PROTOCOL.md). This challenge estimates a response difference for the **same drug**. It has no new drug ranking or clinical endpoint. The original rankings, screen and decision rules stay unchanged.

CellGemma could recognize a compound through its name or structure yet contribute no useful cell biology. Conversely, a drug can alter some transcripts in one line and have little effect on the same genes in another. A model that can predict such differences could help choose where to measure a response. The decision is whether it is worth providing ParticleGAN states when building a cross-context model in a new set of compounds.

## Shared compounds and target

Use the same [fixed global family split](PROTOCOL.md#who-gets-held-out). Eligibility is determined before looking at predictions. A549, THP1 and neural progenitor cells (NPC) are very different study systems. None is a COPD donor’s airway lining, mature human bone or the brain of someone with dementia. The ParticleGAN contexts use basal cells, an osteoclast context and an Alzheimer’s neuronal context respectively. Each is a proxy. Line, platform batch, treatment response and biological state can be confounded. We cannot isolate a causal effect of cell type.

| A minus B | Train | Held compounds | Held families |
| --- | ---: | ---: | ---: |
| A549 minus THP1, largest pair and primary | 299 | 81 | 80 |
| A549 minus NPC | 275 | 58 | 57 |
| THP1 minus NPC | 108 | 32 | 32 |

Thirty reserved compounds have all three lines. Do not pool these tests. Each molecule is counted once per pair. Average and normalize the 978-gene target separately within each line as in the original test. The response here is A minus B at 10 µM, 24 hours. No renormalization of the difference. Close answers can reflect a small shared effect. Missing input, nonfinite or degenerate line profiles leave the pair unresolved.

## Fit on paired drugs

Freeze a separate supervised readout for each pair. Center inputs using training compounds only. Repeat with the same deterministic quarter and half learning curves from the parent plan, applied to families shared in that pair. Reserve the full set for the primary comparison. Fit each multiple-output kernel ridge with training target mean subtracted then restored and a unit diagonal penalty. Use no target response for fitting outside the selected training subset.

1. For each drug and each context, subtract the matching CellGemma blank at the final prompt position. Now take the difference of these vectors between contexts A and B. This second subtraction cancels any purely additive identity signal shared by the two prompts. Subtract the mean difference of training compounds and normalize each row. This gives a context-change cosine kernel D. A constant context change cannot by itself create drug separation. Use the **separate fits** of ParticleGAN 0.18.0 with ALZ Unified v17 for both contexts. Repeat using measured inputs in both.
2. C is the same equal-weight average of Tanimoto, ChemBERTa and the three-seed assay kernel as in the parent study. **Primary interaction model** uses the equal average of C, D and their elementwise product. This lets a context change count differently depending on chemical similarity. Train a readout for measured inputs in precisely the same way. Also test D alone and the additive mean of C and D.
3. Compare against no difference, the average training difference, fingerprint, C, the pre-source CellGemma prefix and an interaction using the mean instead of the difference of the two ParticleGAN-context vectors. The prefix control uses the mean of the two blank-subtracted prefix vectors. Assess whether the same active ingredient produces the same prefix. Refit ordinary linked models on those same paired training compounds, one predicting A, one B, then subtract predictions. Use their original linked and measured-state kernels. These checks include a context-independent alternative and a competing way to combine the same networks.
4. Record centered alignment between context kernels, median change in angle and variation across drugs. Preserve prediction hashes, family IDs, training counts and all forecasts before reading outcomes. Store full prediction arrays locally and commit exact digests. Treat any change after measuring outcomes as a new exploratory analysis.

## Read once

Primary metric is mean squared difference error across genes, averaged over compounds. Report error relative to predicting the mean training difference, mean cosine and zero-vector counts. For each method show the change in error compared with the primary using 5,000 paired bootstrap samples of whole held-out families (seed 971, percentile 95% interval), carrying every member of sampled families, plus both smaller training fits. Check whether subtracting the mean training difference from both observed and predicted vectors still leaves positive average cosine. At the same dose compare the sign of the difference in alignment with each of the two fixed measured disease directions on common genes. Use dot products of the unrenormalized differences with a centered unit direction and give half-credit for tied forecasts, ignoring exactly tied measurements. These are diagnostic checks of tissue specificity, without a claim that reversing RNA helps patients.

Call ParticleGAN useful enough for an independent test of transfer only if the primary interaction readout improves full-training mean squared error by at least 1% over the training mean, plain chemistry, the otherwise identical measured-input interaction and the separate linked fits on the largest pair, with positive paired lower bounds against all four, positive residual cosine and improvement in point error over all four in at least one other pair. Report all other alternatives regardless. A pass would only support another cell-line comparison. This analysis does not improve the evidentiary standing of any particular treatment.
