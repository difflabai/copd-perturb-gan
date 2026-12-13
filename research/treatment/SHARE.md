# What to share from three treatment searches

13 December 2026 · Secondary analyses of public data · Research use

**The strongest new clinical question concerns repeat COPD attacks.** The best reason to share the model work is a set of tests that show when a good-looking prediction would have misled us. None establishes a new treatment for patients.

Start with the benefit people need. Look for interventions that could produce it and evidence that they reach the right tissue at a tolerable exposure. Prior human use anywhere helps assess feasibility. Approval status is recorded separately. No country or approval list determined the mechanism search.

## What to send and to whom

| Audience | Finding to open with | Specific request |
|---|---|---|
| COPD trial investigators | In [a two-year acetylcysteine trial](acetylcysteine/README.md), 72% of the crude gap in treated attacks came after the first. Exactly 41 people per arm had a hospital admission for an attack. Neither primary outcome showed a clear benefit. | Send the [figure](acetylcysteine/episodes.png) with [three questions](acetylcysteine/CLARIFICATION.md). Resolve the two count discrepancies and ask for recurrent events by prior history and observation time. |
| Bone research teams | A [denosumab reanalysis](https://github.com/difflabai/osteoporosis-perturb-gan/blob/9939755/research/treatment/biopsy/DENOSUMAB.md) found both breakdown and formation markers fell in 24/24 treated women versus 4/24 on placebo. A broad model missed much of the tissue distinction. | Include both processes and cell survival in drug experiments. For [TUG-891](https://github.com/difflabai/osteoporosis-perturb-gan/blob/78a27b8/research/treatment/ffar4/model/README.md) ask how much reduction in erosion remains after accounting for viable cells. |
| Alzheimer’s cohorts | [Three microglial genes tracked earlier memory loss](https://github.com/difflabai/alz-perturb-gan/blob/f5a7a09/research/treatment/vascular/share.md). Adjusting for pathology weakened the association. The two regions share 65 people. | Ask for replication in different donors. A candidate measure in living people must add information about later loss of memory or independence. A strong response in damaged tissue could be protective. |
| Bone pharmacologists | At the lowest tested [apremilast concentration](https://github.com/difflabai/osteoporosis-perturb-gan/blob/6bf33f9/research/treatment/pde4/README.md), TRAP-positive cells fell about 21% and total cells about 44%. A selective effect is unclear. | [Request paired counts and clarify the pit-area result](https://github.com/difflabai/osteoporosis-perturb-gan/blob/6bf33f9/research/treatment/pde4/share.md). |
| Human neuronal culture groups | [Losmapimod](https://github.com/difflabai/alz-perturb-gan/blob/1976674/research/treatment/glia/p38/README.md) cleared the joint cell-count test in three rat runs. [Drug and dose recognition](https://github.com/difflabai/alz-perturb-gan/blob/1976674/research/treatment/glia/p38/model/README.md) failed to carry over to the ordering of observed responses. | [Check neuronal function and exposure](https://github.com/difflabai/alz-perturb-gan/blob/1976674/research/treatment/glia/p38/share.md) before treating a protein score as evidence of benefit. |
| Model developers | Changing settings increased the number of different experiment lists. Numerical precision and sampling affected which ones won. | Compare the [archived choices](feedback/README.md) with the first measurement. Run the [minimal failure case](feedback/NUMERICS.md) before adopting the model. |
| Open Targets curators | [A cardiac study](human_targets/MAPPING.md) was the sole qualifying source for 57 of 213 direct COPD genetic matches at the study cutoff. That led our pipeline to an implausible drug. | Share [the short query](human_targets/share.md) and [reproduction SQL](human_targets/mapping_december.sql). Verify the mapping before reusing it. |

The messages are drafts. The PRs contain the reanalyses, supporting data and code. No contact with authors or curators is implied.

## What already has human evidence?

* **COPD.** In people who still had attacks on inhaled maintenance treatment and had high blood eosinophils, [two dupilumab comparisons](trial_effects/README.md) found fewer moderate or severe attacks. A separate [walking and symptom analysis](activity/share.md) warrants a replication that matches practice time. Neither answers whether smoking-related damage was repaired.
* **Osteoporosis.** [Minodronate in Japan](https://github.com/difflabai/osteoporosis-perturb-gan/blob/e5c0ac5/research/treatment/human_use/README.md) reduced new vertebral fractures on imaging in women with prior vertebral fractures. [Other randomized comparisons](https://github.com/difflabai/osteoporosis-perturb-gan/blob/647c6f8/research/treatment/trial_effects/README.md) cover men, hip fractures and the importance of continuity and cardiovascular risk. Changes in density alone cannot resolve these decisions.
* **Alzheimer’s disease.** [Galantamine and donanemab](https://github.com/difflabai/alz-perturb-gan/blob/b0a7dbb/research/treatment/trial_effects/README.md) showed smaller losses on cognition and activities in different populations. The former comparison has attrition concerns. The latter showed a material excess of brain edema or effusions. A [Chinese trial of sodium oligomannate](https://github.com/difflabai/alz-perturb-gan/blob/d1a0142/research/treatment/human_use/README.md) found a cognitive difference with uncertain daily benefit.

## What the game idea changed

In the [first study](mechanisms/README.md), the controller learned to choose measurements of drug-induced RNA. In the [second study](feedback/README.md), it earned credit for later measured cell outcomes in two studies and then chose five compounds from a third study. We linked [ParticleGAN 0.18.0](MODELS.md), Google CellGemma E4B, ChemBERTa, chemistry and three neuronal assay networks. A second ParticleGAN generated **16 continuous preferences**. Training used the best 20 of 64 initial controllers. Each run proposed 24 new controllers after 1,200 updates.

![Diversity of choices versus later results in five slots](feedback/feedback.png)

* **More varied choices.** The game settings produced 17–21 different paired selections in each of six runs. The three completed primary searches each produced only one. [Three other primary runs failed numerically](feedback/NUMERICS.md). We preserved the settings and failures. The game variant changed four of six lists under a different arithmetic library.
* **Limited return.** In the first population the primary rule recovered the same two related airway hits and the same single neuronal hit as the first observation. Both primary bone fits failed. The game variant found two bone hits, then four. A Gaussian baseline found five twice. This perfect score appeared in only 47 of 1,024 new Gaussian searches, versus 74 with the source rewards scrambled.
* **A check that changed the answer.** We removed all families linked to these screens from the RNA fits, then tested the [other 194 entries](feedback/extension/README.md). The apparent reduction in bone warnings reversed across three samplers. Results across seeds do not add people. The assay outcomes were historical.
* **Human exposure matters.** Two of 231 drug–cell pairs with two levels within a [compiled free plasma estimate](reach/README.md) passed both RNA cutoffs. Neither had supporting growth results at both levels. The airway case, [diazoxide](reach/diazoxide/README.md), depended on a single series. The bone proxy case, gemcitabine, coincided with severe growth suppression in cancer lines.

Across [50 placebo comparisons](trial_effects/README.md), 31 small molecules had structures for the earlier linked test. Rankings showed no dependable advantage over simpler approaches. These studies cannot establish clinical utility by aggregating unlike endpoints. The first measurement remains a strong reference for deciding what to repeat.

## A short public summary

> We tested whether a model that proposes game strategies could choose better experiments for COPD, osteoporosis and Alzheimer’s disease. It explored more choices with the game settings. It didn’t consistently beat the first lab measurement. We also found three questions worth checking in existing studies. Which COPD flare-ups were prevented? How much of a bone marker change was explained by fewer cells? Does a neuronal response persist at concentrations that reach the brain? We’re sharing the results and the comparisons that changed our minds.

[Earlier specialist notes and drafts](https://github.com/difflabai/copd-perturb-gan/blob/45f4509/research/treatment/SHARE.md) · [Study design](../PROTOCOL.md) · [COPD PR](https://github.com/difflabai/copd-perturb-gan/pull/120) · [Bone PR](https://github.com/difflabai/osteoporosis-perturb-gan/pull/120) · [Alzheimer’s PR](https://github.com/difflabai/alz-perturb-gan/pull/166)
