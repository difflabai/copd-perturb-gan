# Can the airway rankings select growth hits in a second library?

On 12 December 2026, before evaluating any ENZO Z scores, we set this comparison. The next decision is which compound and nominal exposure, if any, would justify a replication of human airway basal-cell growth. This first screen has one donor and an indirect readout. Recovery of a functional airway barrier requires a separate measurement.

## What is held out

Use all 159 ENZO names at 0.5 and 5 µM in [Table S2 of the UCL study](https://pmc.ncbi.nlm.nih.gov/articles/PMC12045047/). Archive the names in alphabetical order, with the registry terms and every exclusion. The donor was also in the Prestwick experiment. The two screens overlap in chemical space. This tests transfer between libraries at a single site. We make no new-donor claim. Do not use any ENZO Z score to fit, tune or choose a rule.

Prior knowledge includes the article’s growth confirmations and some named examples. The workbook displayed the first three names during header inspection, which could leak rank. Retain the full panel and also report the same rules after excluding those names (tyrphostin AG 1295, triacetylresveratrol and kenpaullone) and the named growth examples indirubin-3'-monooxime and Y-27632. Y-27632 is already absent for identity reasons. The smaller set is a sensitivity check. Neither analysis is a fully blinded prospective study.

Use parent-name matches to PubChem for single-component structures. Exclude unresolved or multiple matches, ambiguous labels, known Prestwick overlaps by normalized name or mapped connectivity, and failed InChIKey checks. Use the frozen [registry](registry.csv) of 115 eligible names and [previous screen mappings](reference.csv). Exact isomers and material in each well cannot be authenticated from registry records alone.

## Rules and decision

The primary endpoint is the published mean Z score above +1.96 for the selected drug at the selected concentration, measured by luminescence after four days. Flag scores below −1.96 as growth suppression. Give each rule five distinct compounds, one concentration each. Compare discrete choices by hits per five, with a count of suppression, separate outcomes for the other concentration and the complete rankings. A missing observation remains unknown. For dose-independent rules choose 5 µM, the concentration used in the earlier library. For dose-sensitive rules maximize over the two, then select the highest scores. Break ties by lower concentration then alphabetical name. No baseline sees the held-out measurements.

1. **Prior growth evidence.** Maximum Tanimoto similarity to the three Prestwick compounds with increased bronchosphere area, abacavir, leflunomide and luteolin.
2. **Structure model.** Kernel ridge with Tanimoto similarity and unit penalty on the centered two-donor mean Prestwick Z score. Both rules use 2,048-bit chiral Morgan fingerprints, radius two.
3. **CellGemma with measured contrasts.** Lower median blank-adjusted projection across GSE173896 and Adams, computed separately for each exposure as in the repurchase check. Use all three emphysema prompts and three draws each. For each donor and repeat, subtract the common mean of the 30 synthetic blank scores across blocks so that different batches share a baseline. Keep the 320-token cap for comparability.
4. **CellGemma with Unified v17.** Median projection on the direction from the six saved conditional lung generators under ParticleGAN 0.18.0. Same inputs, generation and adjustment as rule 3.

Freeze the lists and their commit before reading the numerical ENZO outcomes. Evaluate all four rules even if all fail. Report ties, uncertainty from compound-level resampling and a random-pick reference. Also check rank association using both doses separately, sensitivity to omission of the potentially known labels and whether the selected concentration actually performed better. These are exploratory secondary checks. A useful signal requires one extra hit above both direct evidence and ridge with no additional suppression, supported by a one-sided paired compound randomization comparison at 0.05 against each comparator, correcting for the two RNA methods. Any apparent win still requires replication in independent donors. A growth hit alone confers no treatment priority without tolerable exposure and functional evidence.
