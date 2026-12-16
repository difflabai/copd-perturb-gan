# Did another airway test find a COPD treatment to pursue?

**No.** Five medicines cleared the growth target in cells from both donors. Three repeated with a fresh supply. Of those three, only leflunomide also gave larger airway cell clusters. We can’t establish that the tested form reaches those levels in people.

![Leflunomide, nabumetone and rabeprazole repeated. Ezetimibe and metolazone did not. Of the three that repeated, only leflunomide gave larger airway cell clusters.](../../../docs/cell-tests.svg)

[Look up the medicines](https://difflabai.github.io/copd-perturb-gan/#cell-results) · [All cell readings](cells.csv) · [Blood and gene comparisons](comparison.csv)

## What ruled them out?

The [airway experiment](https://doi.org/10.1242/jcs.263487) tested all five at 5 µM. We matched the lab records to the chemical structures in our search and checked the earlier retests. The test measured a light signal associated with cell growth. Two donors cannot represent everyone with smoking damage.

| Medicine | Why we’d set this result aside |
|---|---|
| Leflunomide | The active form after oral use is teriflunomide. The [parent is rarely detectable](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=e85c4eed-794c-409b-aed5-3c857b14b1fb). The label also [warns of serious lung injury](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=5d48fded-b43b-461a-8488-ca1da5c41a03). |
| Nabumetone | Oral use also [produces a different compound](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=8f3c1b1d-2765-4cb5-92df-044b99339c92). The cell clusters did not grow larger. |
| Rabeprazole | The experiment used about 87 times the estimated free peak in blood. The clusters did not grow larger. |
| Ezetimibe and metolazone | Neither repeated. Each was tested at more than 470 times its blood estimate. |

**What would matter more?** Evidence that airway tissue from people with similar smoking histories moves mucus better and keeps its protective barrier at a tolerable exposure. We have a [separate barrier comparison](../basal/function/README.md). Larger clusters alone cannot establish easier breathing, lung repair or protection from further damage.

## What did we gain?

Of 529 medicines on the product lists we matched 306 to a separate cell test. That includes **200 of 360** with too little information for the original gene and growth checks. Only **14** of those 200 had a cell test within the blood estimate. None of the 14 met the airway growth target there. Of the five in the chart, all except rabeprazole were among the 200.

Beyond those product lists we also checked experimental compounds. We matched 402 compounds in the two-donor panel. Five cleared the target and 23 had a low growth reading in at least one donor. Using the mean across donors gave the same five positives. In the separate one-donor panel, nine of 66 matched compounds met the target at one or both levels. We could verify none of those favorable readings against a free blood estimate.

For just six of 468 distinct matches we had a gene test at a similar concentration. Kenpaullone had a high growth signal at 0.5 µM but missed the gene target near that level. We cannot use one test as a replacement for the other.

## What did ParticleGAN add?

We compared the 33 existing rankings on the same **268 medicines** in the two-donor panel. The first ParticleGAN list found none of the five growth signals. Its second found rabeprazole, as did 12 other lists. Chemical structure and the three nearest neighbors both found leflunomide. CellGemma with measured or generated profiles found none.

No list found more than one in ten. The expected number from ten random choices was 0.19. The rankings had targeted gene activity, and we already knew some airway results. This test gave no reliable advantage for ParticleGAN. [All lists](methods.csv) · [Family comparisons](differences.csv)

[How we tested this](REPLAY.md) · [Decisions by medicine](lookup.csv) · [Main results](../../../README.md)
