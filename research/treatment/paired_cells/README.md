# Can other cells tell us which measurements to make for COPD?

**No reliable shortcut emerged.** We checked 148 medicines with known results in A549 lung cancer cells. Other cells missed the only medicine with a big enough change in gene activity at both levels.

**7 of our 41 planned comparisons** had readings near both levels in at least three other cell lines. Across 39 matches, **none met the gene target twice**. We still need the measurements in A549. A result in another cell type cannot rule a medicine in or out.

[See which medicines have matching data](missing.csv) · [See every decision](../bounds/current.csv) · [Return to the drug search](https://difflabai.github.io/copd-perturb-gan/)

## What happened when we hid known answers?

We took medicines with two reliable gene readings and a single estimate of the highest free drug level in blood. We hid both readings in A549 and checked the same medicine at similar levels in other cells. Each cell line contributed one result. We used the middle score across lines.

| What we could compare | Medicines |
| --- | ---: |
| Known pair with one blood estimate | 155 |
| At least one other cell line near both levels | 154 |
| Three or more other cell lines near both levels | 148 |
| Of these, met the gene target twice in A549 | 1 |
| Of these, correctly flagged by other cells | 0 |

Only belinostat cleared the gene target twice. The estimate from 18 other lines missed it. Belinostat also fell short on growth. After excluding results from the same research projects, 32 medicines still had enough comparisons. This check found no new reason to rely on the shortcut.

## Where could more data help?

We had a single blood estimate for 263 unresolved medicines. For 65, we found two levels within that estimate in other cells. These levels can differ from the levels we picked for follow-up. We kept separate results for each cell line.

Of 515 drug and cell line pairs, 5 met the gene target twice. Only two also met the separate growth target at both levels. **Baricitinib and regorafenib each cleared the gene and growth checks in just one line, PC3. That was one of 17 lines for baricitinib and one of four for regorafenib. Neither has a complete comparison in A549.**

The two older releases had 19 records in range for 15 unresolved medicines. None added a pair within a release. In the separate sci-Plex 3 study, the only new match with a measurement gap was prednisone. Its deposited structure lacked the stereochemical detail needed to verify the full parent. Removing the 10 µM ceiling on our archive did not add a single pair to these gaps. The useful next measurement is whether airway cells from people with comparable smoking histories can clear mucus better while staying healthy.

## How did the models do?

For 148 medicines from 137 chemical families, the average error in the weaker of two gene responses was 0.02933 using other cells and 0.02685 using a typical result from unrelated drugs. The 95% interval for the difference ran from −0.00011 to 0.00501. The interval includes zero. A lower error is better. The [registered rule](PROTOCOL.md) also required enough positive cases to test whether a model could spot them.

For 82 of these medicines we had [earlier predictions](../levels/README.md) for both levels. We kept those predictions fixed. The ParticleGAN model combined other cells with chemical features, our assay networks and CellGemma. We also repeated the check using the disease pattern from ParticleGAN 0.18.1. Neither approach found a reliable positive pair.

| Same 82 medicines | Average error |
| --- | ---: |
| Middle score from other cells | 0.02872 |
| ParticleGAN | 0.02914 |
| Single method chosen during training | 0.03093 |
| Regression | 0.02904 |

These are retrospective lab comparisons. They cannot establish safety or clinical benefit. The published drug decisions are unchanged.

[Fixed matches](https://github.com/difflabai/copd-perturb-gan/commit/5d98ec7af8cbde4f9dfda7130705c536afa292c6) · [Measured and estimated scores](comparison.csv) · [All comparisons](performance.csv) · [How to reproduce this](REPLAY.md)
