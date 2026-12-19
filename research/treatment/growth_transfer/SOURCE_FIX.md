# Correction to the source indicator comparison

19 December 2026. Disclosed after we saw the [initial evaluation](comparable/results/scores.csv.gz). Keep those results under their original prediction hashes. In the initial 16 estimates, **one** missed part of the intended change. The "Concentration and source" logistic regression used four hard-coded columns. We added the study and protocol indicators to the table, but only the models using the distribution, curve or full table received them. The original implementation also labels both Sanger groups the same as CTRP. This matters for the comparison with extra training measurements. It has no effect on the primary generator test with earlier training.

## Make only the missing change

For the third component use the original four columns plus the new Sanger and protocol indicators exactly when training includes Sanger examples. Refit that component in each development fold and on the full development sample using the same training-only scaling, medicine weights, logistic settings and held families. With no Sanger training examples, check the extra columns are constants after standardization and the four-column model reproduces exactly. Skip those zero columns to preserve numerical identity. Carry the other fifteen predictions unchanged.

Rebuild both sets of 24 examples and repeat **all 28 affected searches**, including both cell splits, with the same library, seeds, budgets, checkpoints, controls and error measures. Carry forward the 32 unchanged searches. Never change the selected concentration, laboratory or outcomes. Publish all new forecasts before scoring these revised methods. Reuse the [same fixed comparison](COMPARABLE_PLAN.md) and [split criteria](CELL_SPLIT_PLAN.md). Keep the initial calculation for comparison, including the plate deletion test that left only four training rows in series 2. The corrected version supersedes it for the source experiment. The evidence remains retrospective. Neither version can establish that any drug helps a person.

## Diagnostic checks

Check the realised proportion with a warning against the predicted average. Also count how many of the held medicines had any warning and how many genuine warnings the competing shortlists share. For the development set, show how many distinct compounds and families we actually gained, and how many added examples were warnings. If different initial states select different combinations, show how much of the disagreement occurs near the decision boundary. No changes to thresholds, example selection or promotion rules.
