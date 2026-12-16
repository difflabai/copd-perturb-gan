# Correcting the missing solvent controls

16 December 2026. While preparing a comparison across growth screens, we found a coding error in the earlier Sanger check. We have seen the previous results, the first 5,000 rows of each raw file and the control codes. This note precedes recomputing the affected plate results.

The [GDSC raw data guide](https://cog.sanger.ac.uk/cancerrxgene/GDSC_release8.5/GDSC_Raw_Data_Description.pdf) shows a solvent control with drug ID 4000 and no concentration on page 1. Page 3 identifies NC-1 as the solvent control tag. The earlier parser required that drug ID be empty, including on NC-1 wells. In GDSC2 that can remove valid controls.

Keep the [original panel and thresholds](GDSC_PLAN.md). Require a unique untreated, solvent or blank position, no concentration and no drug ID except the explicit 4000 code with NC-1. Inspect all control IDs on both cell lines. Check raw input hashes, compare counts against the earlier tables, and verify that the untreated-control analysis is unchanged. Continue to separate chemical identity conflicts and comparisons outside the chosen concentration range. Never use an auxiliary solvent tag on a treated well as a control.
