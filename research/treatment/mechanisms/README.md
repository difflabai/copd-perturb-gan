# Can ParticleGAN pick better drug experiments?

**The search changed the choices. It did not beat simpler rules consistently.** The strongest reason to share this work is the direct comparison at fixed budgets and the record of what went wrong when we followed apparent RNA hits into independent measurements. Nothing here establishes treatment benefit.

![Ten slots for measured RNA and five for each historical cell endpoint. The main search captured three airway, two bone-related and three neural RNA hits. The mean of the best examples got four, one and three.](comparison.png)

## Two different uses of ParticleGAN

* For [the linked prediction](PROTOCOL.md), ParticleGAN 0.18.0 with the ALZ Unified v17 formulation supplies cell profiles to Google CellGemma E4B. A chemical fingerprint, ChemBERTa and three trained neuronal assay networks add drug information. Training compounds with measured 24-hour RNA teach each forecast how to predict 978 response values. The fixed link uses four equally weighted similarities. Held drug responses are excluded from fitting. Prior foundation-model overlap cannot be ruled out.
* For [the choice of experiments](SEARCH.md), a second generator proposes **16 continuous preferences**. The first eleven weight the forecasts. Four describe chemical similarity, prior success among neighbors and disagreement between forecasts. The last affects whether to select another similar compound. We scored 64 starting rules, kept 20, sampled 24 proposals after 1,200 updates, screened them and selected a rule on separate chemical families. We also tried 24 retained examples, different settings, earlier and later updates and two seeds. Only the first specification was primary.

## Which ten measurements would we buy?

The test uses 256, 109 and 78 parents from held chemical families in A549 lung cancer cells, THP1 leukemia cells and neural progenitor cells. A hit is a 24-hour response at 10 µM pointing sufficiently far against the chosen expression contrast. The cutoffs came from training compounds. No exposure, safety, prior use or regulatory filter entered the choice. These systems differ from tissue affected by disease.

| Rule, ten measurements per study | Airway | Bone proxy | Neural |
|---|---:|---:|---:|
| ParticleGAN, main | **3** | **2** | **3** |
| Average of the 20 examples | 4 | 1 | 3 |
| Additional uniform proposals | 2 | 4 | 1 |
| Gaussian proposals | 2 | 3 | 1 |
| ParticleGAN, second seed | 1 | 3 | 0 |
| ParticleGAN, 24 examples | 4 | 1 | 2 |
| ParticleGAN, game settings | 2 | 2 | 3 |
| Remove generated inputs after learning | 3 | 1 | 3 |
| Substitute measured inputs after learning | 4 | 1 | 3 |
| Fixed linked forecast | 1 | 1 | 2 |
| Fixed link with measured state | 1 | 1 | 2 |
| Random ten, expected | 1.45 | 1.38 | 1.03 |

**Why the improvement over the fixed link is inconclusive.** The mean of the 20 starting examples selected 9, 9 and 10 of the same ten drugs as the main search. All three fixed links retained the same ten after substituting the measured state. Even the best-looking comparison is sensitive to which candidates and seed we use. No study met its declared threshold. Neither fixed linking nor the learned rule establishes an advantage from generated cell states.

The generator produced 24 distinct weight vectors for the main seed. On the screening families those led to just **1, 2 and 2 distinct sets of ten**, respectively. Using the game settings yielded 21, 20 and 18 distinct sets. It improved exploration without improving the main comparison. The initial neural search also encountered a numerical failure at update four. We [preserved it and repeated the same seed with a compatible math backend](GENERATOR.md#numerical-exception-during-the-neural-search) before viewing outcomes.

**The whole vector matters.** Using all the data instead of a quarter reduced the fixed model’s squared error by 1.6%, 0.4% and 0.1%. Predicting the mean training response still had 4.6%, 5.5% and 6.3% less error than the fixed model. In [a second test of the same molecule across cell systems](CONTEXT.md), the linked model's squared error on the change between systems exceeded the mean baseline by 3.7%, 4.7% and 3.0% in the [three comparisons](context_results.json). Supplying different cell states leaves open whether the resulting changes are drug specific.

[Airway rules](search/test.csv) · [Fixed models and learning curves](performance.csv) · [Training archive](search/audit-22.csv) · [Ablations](search/contributions.csv) · [Decision](search/decision.json) · [Scoring](SCORING.md) · [Replay](REPLAY.md)

## What survives a second measurement?

Only eight of the 60 high-concentration hits also crossed their threshold at 1–1.2 µM. Missing measurements are part of the attrition. Seven were in A549 and one in THP1. Only one of the eight came from the primary ten in its experiment. We [corrected a chemistry linkage error](CORRECTION.md) and found a growth warning in seven of eight in the first screen. In a [second check](DOSE.md), all eight had a relative growth readout at or below 80% of control in at least one condition. Only two had complete follow-up coverage. Different lines, concentrations and times limit attribution to the RNA signal.

* **Airway.** Linsitinib, pictilisib and AZD-8330 cleared the high threshold in the primary ten. Only linsitinib also passed at the lower concentration. [Run-by-run and human checks](../cessation/PATIENTS.md) weaken the case. The [original reference](../cessation/README.md) also failed to transfer consistently to smoking-matched airway brushings. Two other drugs with the same annotated target, luminespib and BIIB021, emerged from **measured responses** outside this shortlist. [Independent airway test design](../hsp90/PROTOCOL.md)
* **[Bone](https://github.com/difflabai/osteoporosis-perturb-gan/blob/34ee30e/research/treatment/mechanisms/hits.csv).** Vistusertib was the one THP1 hit at both concentrations. The primary rule missed it. Growth fell in that same cell line in a separate screen.
* **[Neural](https://github.com/difflabai/alz-perturb-gan/blob/750eb12/research/treatment/mechanisms/hits.csv).** None of the eight high-concentration hits had confirmed support at the lower concentration. Unmeasured follow-up is different from a negative measurement.

## Does an RNA-trained rule help on historical cell tests?

We kept the same 16 preferences and used [five slots per study](FUNCTION.md). These screens were already known. We removed compounds overlapping the RNA or earlier supervised assay training by the prespecified identity rules. Relatives can remain. Treat this as a retrospective diagnostic. The readouts differ and cannot be added into a treatment score.

| Five choices per screen | Airway growth | Formation and metabolic readouts | Neurons and glia in later repeats |
|---|---:|---:|---:|
| Eligible parents | 67 | 47 | 145 |
| Primary ParticleGAN rule | 1 | 1 | 0 |
| Average of 20 examples | 1 | 2 | 0 |
| Fingerprint | 0 | 3 | 0 |
| Supervised ridge | 0 | 3 | 0 |
| Primary rule, second seed | 0 | 2 | 0 |

In lung, 6 of 134 eligible exposures from four parents passed. The one hit, [AG-1296 at 5 µM](AIRWAY.md), matched the average rule. Its growth signal repeated, but the stronger concentration switched between two assays. The useful follow-up is a direct measurement of epithelial function with viable cells in people with relevant smoking histories. [All five selections per method](function/slots.csv) · [Airway results](function/results.csv) · [Bone results](https://github.com/difflabai/osteoporosis-perturb-gan/blob/34ee30e/research/treatment/mechanisms/function/results.csv) · [Neural results](https://github.com/difflabai/alz-perturb-gan/blob/750eb12/research/treatment/mechanisms/function/results.csv)

**What to change.** Give a proposal credit for a functional response that repeats in separate people at a relevant exposure. Count cell loss separately. The generator can try many policies quickly. A reward based on a high-concentration RNA shift cannot tell us whether someone will breathe, walk or remember better.
