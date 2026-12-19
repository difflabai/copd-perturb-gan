# Did a larger test find a reliable signal?

**No compound in this test repeated the required gene response at both amounts.** We could finally check the neural ranking on 45 chemical families. That clears the minimum of 30 we set. The simple average of responses in other cells got 56.7% of the orderings right. The two ParticleGAN runs got 55.5% and 53.3%.

This is a test of the ranking. It goes beyond the original [160 medicines](HEAD_TO_HEAD.md). We did not assume the additional compounds were available to patients. The original treatment shortlist stays unchanged.

[Plan](OUTSIDE_PLAN.md) · [Predictions saved before comparison](https://github.com/difflabai/copd-perturb-gan/commit/3c1f847aa4956aaaf61d639f95065054c807b8db) · [Chart](https://difflabai.github.io/copd-perturb-gan/comparisons/#batches) · [Replay](REPLAY.md#extra-families-and-batch-checks)

## What changed?

We went back to the archive and looked for compounds with the same two amounts, two target plates per amount and at least three matching other cell lines. We excluded all 1,642 earlier structures and every connected family touching one of them. We found **325 compounds in 305 families** across the three studies. We ran CellGemma for 5,136 inputs and applied the previous searches without tuning on these compounds.

| Study | Compounds with a match | Families | Distinct pairs | Comparisons at matching amounts | Lab order repeated |
|---|---:|---:|---:|---:|---:|
| COPD | 250 | 231 | 11,693 | 81,066 | 55.9% |
| Osteoporosis | 183 | 181 | 6,188 | 49,957 | 52.3% |
| Alzheimer’s | 46 | 45 | 1,034 | 2,068 | 57.8% |

Some compounds occur in more than one study. One additional lung compound had no opponent. **Even including it**, there were zero passes in 2,598 lung, 2,091 bone and 92 neural combinations of compound and amounts. [Test counts](outside/tests.csv) · [Exclusions](outside/eligibility.csv) · [Coverage](outside/counts.csv)

## Which compound had the stronger response?

We used the weakest of the four measurements per drug, as in the [earlier test](EXPANDED.md). We weighted amount combinations by how often they occurred in the original medicine questions, with equal weight for family pairs within each. The lab column above compares the order on the first plate with the order on the remaining plates. It measures repeatability. It is not a ceiling on the prediction score.

| Rule | Lung | Bone | Neural |
|---|---:|---:|---:|
| ParticleGAN with [corrected examples](BATCH.md) | 57.5%, 55.2% | 50.5%, 48.1% | 55.5%, 53.3% |
| ParticleGAN with previous examples, same training set | 56.6%, 56.7% | 48.5%, 50.0% | 55.3%, 49.4% |
| ParticleGAN before expanding training | 56.9%, 56.2% | 48.1%, 47.7% | 56.6%, 54.7% |
| Mean in other cells | 56.9% | 47.1% | 56.7% |
| Regression on other cells | 57.8% | 49.7% | 46.9% |
| Average of three CellGemma predictions | 50.6% | 50.9% | 48.3% |

Both corrected runs on lung beat chance. Regression on measured responses did at least as well. In bone and neural cells, both corrected runs had 95% intervals that included chance. Neural intervals were 46.6–64.1% and 46.0–59.9%. **No study met the rule for switching models.** A model can rank two weak responses correctly while neither is worth following up.

We kept the [predefined 0.19.0 Unified v21 searches](BATCH_PLAN.md), seeds 22 and 251. All 42 lung and both neural amount combinations in the medicine design were represented. One of 50 bone combinations was missing, representing one of 2,633 comparisons. The second analysis gives each distinct drug pair one vote. We used 2,000 paired draws of whole chemical families. Many comparisons share a drug. Lab batches can still overlap the training panel, and these are retrospective data. They do not establish a treatment effect.

[All scores and intervals](outside/results.csv) · [Paired differences](outside/contrasts.csv) · [Switching rules](outside/decisions.csv) · [Compounds and amounts](outside/design.csv)
