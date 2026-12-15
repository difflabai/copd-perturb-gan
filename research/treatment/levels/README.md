# Can we fill the missing measurements for COPD?

**Four more medicines could be checked in a separate lung cell study.** Only disulfiram moved gene activity in the intended direction at both levels in both repeats. The original experiment disagreed at the shared level. In a separate growth test the cells grew only 45% as much as untreated cells. We set it aside.

## Four new comparisons in lung cells

Both studies used A549 lung cancer cells. We matched the drugs by their chemical structures and chose two levels from [the independent study](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSM4150378) before measuring the gene changes. Each level had two experimental repeats. The numbers below count readings pointing in the intended direction, even if the change was small.

| Medicine | Lab levels in µM | Readings in the intended direction |
| --- | --- | ---: |
| Disulfiram | 1 and 10 | 4 of 4 |
| Tofacitinib | 0.01 and 0.1 | 2 of 4 |
| Baricitinib | 0.01 and 0.1 | 1 of 4 |
| Zileuton | 0.01 and 0.1 | 1 of 4 |

**Why set disulfiram aside?**

- At 10 µM the [original reading](../repurpose/concentrations.csv) was −0.031. The [new readings](replicates.csv) were +0.008 and +0.034. Another cancer cell line, K562, had four positive readings too. Shuffling the gene labels together gave four positives in 157 of 2,000 tries for this A549 pair. That is a check on chance agreement before accounting for the other drugs.
- At 10 µM the [growth measurement](../repurpose/assays.csv) was 44.8% of control in A549 and 22.8% across the cancer cell panel. We required 80% in both. The [source](https://depmap.org/repurposing/) measures growth and survival together.
- The [compiled estimate](../coverage/audit.csv) of 18.9 µM free drug in blood is questionable. In a [human study](https://pmc.ncbi.nlm.nih.gov/articles/PMC6379104/), almost all participants in the lowest exposure group stayed below about 0.34 µM **total** parent drug, as [summarized here](https://pmc.ncbi.nlm.nih.gov/articles/PMC10726457/). A [binding study](https://academic.oup.com/jpp/article-abstract/42/11/806/6164521) found 96.1% bound over 0.2–0.8 µM. We cannot rely on the compilation to claim either selected level is attainable in the lungs.

**Can we combine the studies?** Among 21 medicines at four concentrations each, the two new repeats disagreed on direction in 38 of 84 comparisons. Both agreed with the earlier study in only 18 of 59 matched comparisons. The score rank correlations with the earlier study were −0.02 and +0.20. The data do not justify transferring the old test threshold to the new platform. The four medicines remain unresolved by the original rule. Neither study measured mucus clearance, breathing or recovery after smoking damage.

## Could the model tell us what to measure?

We hid **2,063 lower readings for 303 medicines** and kept a high reading for each. The model learned from 316 other compounds, excluding the test families. We checked all the hidden measurements. We also let each method choose ten medicines to test at one lower level. Of the 303 eligible readings nearest 1 µM, 16 crossed our gene activity threshold.

| Method | Average error, lower is better | Positive readings in ten picks |
| --- | ---: | ---: |
| ParticleGAN | 0.03273 | 2 |
| ParticleGAN repeat | 0.03283 | 3 |
| Best individual method in training | 0.03336 | 3 |
| Regression combining predictions | 0.03295 | 2 |
| Predict the same average for every drug | 0.03343 | 0 |
| Copy the high reading | 0.04571 | 1 |

The comparison chosen in training was the combined neighbor model. ParticleGAN’s difference in average error versus regression was **−0.00022 (−0.00047 to +0.00003)**. The interval covers zero. The near ties and the ten choices do not support switching to ParticleGAN. For the constant average, ties use drug ID. These are single gene activity readings. The drug search requires both gene and growth results at two plausible concentrations.

There were 569 hidden measurements across 132 medicines within available estimates of free blood levels. The missing cases can differ from the cases we could check. We retained 30 pairs of estimates for genuinely unmeasured levels as research questions. **None changed a drug verdict.**

[Registered design](PROTOCOL.md) · [Frozen predictions](https://github.com/difflabai/copd-perturb-gan/commit/2a2ce79c77b87d796055c15e5131eb139bb2fdd8) · [Independent study choices](https://github.com/difflabai/copd-perturb-gan/commit/0a97fbac7c9c60a64c2b2d4a3c95a72bc8604cfc) · [All errors and ranks](performance.csv) · [Differences by family](paired.csv) · [Measurements](choices.csv) · [Both repeats](replicates.csv) · [All pairs](pairs.csv) · [Reproduce the work](REPLAY.md)
