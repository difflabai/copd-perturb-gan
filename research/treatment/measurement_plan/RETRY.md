# If all three example orders fail

18 December 2026. After fixing the [comparison](EXTEND_PLAN.md), the second COPD search on the lower-only training set failed numerically with all three standard orders. The failures occurred at steps 8, 420 and 112. We kept the [original log](extension/copd/lower/exhausted_251.json), including the one intermediate set of proposals. We have not joined the new predictions to target results.

To finish a search that exhausts those three attempts, move the first row of the draw-ordered examples to the end and try again, continuing through the 23 nonzero circular shifts in order. Keep the first complete run without looking at its performance. Keep the same 24 examples, actual ParticleGAN 0.18.1, ALZ unified_v17, step budget, seed, data and selection rules. Save the failures with their partial checkpoints in the log. Never combine proposals from different attempts. If no order finishes, report the failure. Apply this rule only after the standard attempts fail.

This operational amendment cannot change the primary comparison. COPD has no held cases below its previous training range. The COPD refit is a secondary check for effects elsewhere. Numerical instability counts against relying on a ranking, even if a later run finishes.
