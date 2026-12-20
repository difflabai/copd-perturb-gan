# Would the genes left out of the screen change our decision?

20 December 2026. This is a retrospective check. We know the original [tissue results](../tissue_check/README.md) and the direction of the original comparisons. We have not yet compared the new profiles with the complete drug responses. The [new profiles](context/differences.csv.gz) are fixed. Their inputs contained no treatment measurements.

## One comparison comes first

Can we detect a response to adding budesonide in COPD? Use the [DISARM comparison](../tissue_check/DISARM.md) of the change in airway cells for 16 people on budesonide plus formoterol and 20 on formoterol alone. Give current and former smokers equal weight as before. The training material is whole lung from former smokers. Also show the two smoking groups separately, the unstratified and stable-status analyses, the second combination, the earlier GLUCOLD comparisons and the healthy-volunteer budesonide study. The two trials of inhaled steroids are different studies with different tissues and controls. The same participants recur in secondary comparisons. The much later withdrawal group is a challenge to specificity. Keep the original smoking-matched airway score as the competing rule on its own genes.

## Keep the treatment and the prediction the same

Start from the identical [treatment data](../tissue_check/REPLAY.md) with the original sample names, quality rules, visit pairing, units and scaling. Verify the archived contrasts on the original genes. Compare three fixed predictions from the [context study](CONTEXT_PLAN.md). Use the group difference from **ParticleGAN 0.19.0**, Unified v21 with both groups on each update, averaging seeds and training folds. Compare the measured group difference and the same measured difference first reduced to eight coordinates and then reconstructed, exactly as for the generator. Use the saved contrasts **before** turning them into text for CellGemma. This isolates the coverage of the measurement and the disease representation. No new network is trained on the drug response.

Compute three views of each prediction on exactly the same samples.

* The genes in the original 978-gene panel.
* The additional genes alone.
* All shared genes together.

Intersect exact symbols with the study’s approved gene mapping and the prediction. Require at least 600 common panel genes and 5,000 additional genes. Keep undetected genes when in both inputs. Record the number and fraction with no variation in the treatment matrix. Repeat leaving them out. Compare the **same** predictions across these panels. Do not attribute a difference relative to a *previous* model or study to gene coverage.

A positive value indicates movement opposite the case or maturation difference. Use negative centered cosine over genes. Calculate the projection on the unit direction, dropping one observation at a time, and removing the gene with the largest absolute centered product. Compare the small panel to 1,000 uniform gene samples of the same size without replacement, seed 20122026. Report the percentile using half credit for ties. These describe sensitivity to the choice of genes. Genes are correlated and are not independent biological replicates.

## What could change

In studies with individual participants, use the original whole-person resampling and randomization checks. Keep the trial groups and, in DISARM, smoking strata fixed in 5,000 bootstrap samples. Use the same resampled people in every paired difference. Report the two-sided projection test on 10,000 shuffled assignments or paired signs and 95% percentile intervals conditional on the training profiles.

Only favor adding genes to the ParticleGAN comparison if the **primary** all-gene direction is positive, all leave-one-person and top-gene deletions stay positive, the two-sided projection test has p below 0.05 and the paired lower 95% limit for the gain over the small panel is positive. Require the additional genes alone to give a positive direction. To favor ParticleGAN itself also require positive lower limits against both measured alternatives on all genes and a positive direction on the six-month GLUCOLD fluticasone comparison. Treat all secondary checks as descriptive. Even a pass would justify a fresh test of the score only.

We will not change a drug’s clinical status or infer recovery from a direction in RNA. The panel comparison has no authority to override exposure, cell health or a more direct functional test. Preserve the other readings, both versions of the count scaling when recorded, failed comparisons and all controls. Use no cross-disease aggregate.
