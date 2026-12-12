# Can a trained model predict change beyond the 256 genes used for fitting?

12 December 2026 · Secondary test alongside the [quercetin comparison](../basal/PROTOCOL.md)

We know the short forecasts and that some vehicle arrays were reused. The treated values remain unopened. Freeze projections of all eight drug forecasts at both budgets on the reconstructed contrasts before testing whether quercetin actually moves towards normal basal expression. Use the same folds, donor sign flips and pair resampling as in the original test. Compare against full direct RNA and empirical reconstruction. No new compound can be selected from its similarity to a quercetin response.

## Why change the readout?

The old 256-gene score asks how strongly a profile projects onto a disease or maturation direction. It does not predict a full expression change. We will learn a linear map from the eight frozen principal components to every gene using training observations only. Each direction will be a prediction in the original RNA scale. This does not add any underlying biological observations.

* Reuse ParticleGAN 0.18.0 with ALZ Unified v17. Verify the saved labels, weights, particle outputs and training hashes. Use the same training donors, gene panels, eight standardized components and steps 750, 1,500 and 3,000. Never pick a step based on outcomes. Keep generators at their observed scale, without inflating a weak disease difference to unit length.
* Use ordinary least squares with intercept, fitted on the same training rows as the component transform, including intermediate stages for bone. Compute the average predicted case-minus-reference or mature-minus-initial change across the two seeds. Compare the empirical difference in the same components, full original RNA means, zero change and shrinkage of each empirical difference. For shrinkage, multiply by the positive part of one minus the estimated trace of the variance of the mean contrast divided by its squared norm. Account for paired donors in bone. Give donors equal weight.
* Evaluate the held donor mean contrast by mean squared error, cosine, and score separation of the two classes. Also report the error on genes outside the fitted panel. Check donor counts. Use only the final 3,000-step directions for the treatment comparisons. Export no individual-level profiles. Scores across folds are dependent. Do not treat gene count as sample size.
* Retain a generator-based readout for further transfer only if it beats the best fixed empirical or zero rule in mean held-fold squared error both overall and outside the panel, keeps positive cosine in every fold, and passes the treatment-specific test. The shrinkage baselines affect squared error only. No model comparison here establishes clinical response or safety.
