# Did the same drug look promising for more than one reason?

**No new treatment lead for COPD.** Five of 428 drugs matched the COPD pattern on both readings. Four also slowed cell growth. The fifth, regorafenib, lost the match at the next lower level. All five were above our blood estimate.

Regorafenib was the only one of five matches without a growth warning. The test used about 270 times our conservative estimate of free drug in blood. Its gene change did not repeat at the next lower level.

![8 repeat changes in 428 medicines. 5 were closer to the intended pattern. 4 growth warnings, 1 clear and 0 unknown. 0 of 5 matched at both levels.](../../../docs/three-patterns.svg)

[All 428 medicines](drugs.csv) · [Compare the models](methods.csv) · [Back to the drug search](https://difflabai.github.io/copd-perturb-gan/#three-patterns)

## Which high-level matches held up?

We checked the same drug sample against patterns from lung, bone and brain studies. We wanted a strong shift away from the **COPD airway pattern** that was also stronger than the shift away from either alternative. We required both the first reading and the average of the remaining readings to pass. The readings came from A549 lung cancer cells.

| Drug | Growth | Lab level vs blood estimate | Matched at lower level? | Passed earlier rule? |
| --- | --- | --- | --- | --- |
| Afatinib | Low | Above | No | Yes |
| Midostaurin | Low | Above | No | Yes |
| Mirdametinib | Low | Above | No | No |
| Regorafenib | Clear | Above | No | No |
| Trametinib | Low | Above | No | No |

Growth comes from a separate test near the same level. Low means below 80% of control. A clear growth check cannot establish safety. The blood estimate is the lower estimate of the peak free concentration. It does not measure what reached the cells. The high lab level was 10 µM. We used the next lower level with repeat readings for each drug where available.

None of the five matched again at the next lower level with repeats. Four still matched after accounting for the solvent. Of 259 medicines with a lower test, just two matched there. Belinostat was within the estimate and had a growth warning. Sirolimus was above the estimate.

## Why the totals differ from the earlier chart

The [earlier test](../shared_tests/README.md) used all available genes for COPD and a single cutoff. We used the 872 genes shared by all three projects and recalculated thresholds for each pattern and reading. Afatinib and midostaurin passed both rules. Both had growth warnings. Crizotinib and nilotinib passed the earlier test but matched another pattern more closely on at least one reading. For example, crizotinib moved furthest from the airway pattern on the first reading and the bone pattern on the remaining readings.

The same 46 drugs had repeat data in all three studies. Of those, **2 matched here**. The full screen covers 498 different medicines across the three studies. A medicine may appear in several studies. Other patterns can reflect real shared biology. A closer match cannot establish a disease-specific effect.

## Did ParticleGAN improve the next ten picks?

**Neither new ParticleGAN list found a match. Chemical similarity and CellGemma each found the same two, mirdametinib and trametinib. Both slowed cell growth.** We gave 51 rankings the same 428 drugs and ten places each. The comparison rule was fixed before opening these results. The data had been analyzed for other questions.

| How we picked ten | Matches in ten |
| --- | ---: |
| Chemical similarity | 2 |
| Original ParticleGAN runs | 1 and 0 |
| Average of good examples, new objective | 0 and 0 |
| New ParticleGAN runs | 0 and 0 |
| Same weights with measured inputs instead | 0 and 0 |

Exchanging the generated cell inputs for measured ones left **all ten choices unchanged in both new runs**. The measured and generated patterns selected the same five matches. These are different checks. One changes the model inputs. The other changes the reference used to score a drug.

For a closer look at lung function we would need data on damaged airway cells at levels the lungs could actually reach. A match in a cancer cell cannot tell us whether breathing improved.

[All matches](matches.csv) · [First and remaining readings](listed.csv.gz) · [Earlier decisions](../parent_levels/current.csv) · [All ten-place lists](picks.csv) · [Paired differences and intervals](comparisons.csv) · [How to reproduce the test](REPLAY.md)
