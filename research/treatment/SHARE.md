# What to share from three treatment searches

12 December 2026 · Secondary analyses of public data · Research use

**The strongest new clinical question concerns repeat COPD attacks.** The best reason to share the model work is a set of tests that show when a good-looking prediction would have misled us. None establishes a new treatment for patients.

Start with the benefit people need. Look for interventions that could produce it and evidence that they reach the right tissue at a tolerable exposure. Prior human use anywhere helps assess feasibility. Approval status is recorded separately. No country or approval list determined the mechanism search.

## What to send and to whom

| Audience | Finding to open with | Specific request |
|---|---|---|
| COPD trial investigators | In [a two-year acetylcysteine trial](acetylcysteine/README.md), 72% of the crude gap in treated attacks came after the first. Exactly 41 people per arm had a hospital admission for an attack. Neither primary outcome showed a clear benefit. | Send the [figure](acetylcysteine/episodes.png) with [three questions](acetylcysteine/CLARIFICATION.md). Resolve the two count discrepancies and ask for recurrent events by prior history and observation time. |
| Bone research teams | A [denosumab reanalysis](https://github.com/difflabai/osteoporosis-perturb-gan/blob/9939755/research/treatment/biopsy/DENOSUMAB.md) found both breakdown and formation markers fell in 24/24 treated women versus 4/24 on placebo. A broad model missed much of the tissue distinction. | Include both processes and cell survival in drug experiments. For [TUG-891](https://github.com/difflabai/osteoporosis-perturb-gan/blob/78a27b8/research/treatment/ffar4/model/README.md) ask how much reduction in erosion remains after accounting for viable cells. |
| Alzheimer’s cohorts | [Three microglial genes tracked earlier memory loss](https://github.com/difflabai/alz-perturb-gan/blob/f5a7a09/research/treatment/vascular/share.md). Adjusting for pathology weakened the association. The two regions share 65 people. | Ask for replication in different donors. A candidate measure in living people must add information about later loss of memory or independence. A strong response in damaged tissue could be protective. |
| Open Targets curators | [A cardiac study](human_targets/MAPPING.md) was the sole qualifying source for 57 of 213 direct COPD genetic matches at the study cutoff. That led our pipeline to an implausible drug. | Share [the short query](human_targets/share.md) and [reproduction SQL](human_targets/mapping_december.sql). Verify the mapping before reusing it. |

The messages are drafts. The PRs contain aggregate results and code. No contact with authors or curators is implied.

## What already has human evidence?

* **COPD.** In people who still had attacks on inhaled maintenance treatment and had high blood eosinophils, [two dupilumab comparisons](trial_effects/README.md) found fewer moderate or severe attacks. A separate [walking and symptom analysis](activity/share.md) warrants a replication that matches practice time. Neither answers whether smoking-related damage was repaired.
* **Osteoporosis.** [Minodronate in Japan](https://github.com/difflabai/osteoporosis-perturb-gan/blob/e5c0ac5/research/treatment/human_use/README.md) reduced new vertebral fractures on imaging in women with prior vertebral fractures. [Other randomized comparisons](https://github.com/difflabai/osteoporosis-perturb-gan/blob/647c6f8/research/treatment/trial_effects/README.md) cover men, hip fractures and the importance of continuity and cardiovascular risk. Changes in density alone cannot resolve these decisions.
* **Alzheimer’s disease.** [Galantamine and donanemab](https://github.com/difflabai/alz-perturb-gan/blob/b0a7dbb/research/treatment/trial_effects/README.md) showed smaller losses on cognition and activities in different populations. The former comparison has attrition concerns. The latter showed a material excess of brain edema or effusions. A [Chinese trial of sodium oligomannate](https://github.com/difflabai/alz-perturb-gan/blob/d1a0142/research/treatment/human_use/README.md) found a cognitive difference with uncertain daily benefit.

## For a methods audience

We linked [ParticleGAN 0.18.0 with ALZ Unified v17](MODELS.md), Google CellGemma, chemical representations and our neuronal assay networks. Across [50 fixed placebo comparisons](trial_effects/README.md), 31 small molecules had structures in the linked test. The rankings did not establish a reliable gain over simpler approaches. Differences between endpoints and populations make a combined hit rate misleading. An [independent family test](mechanisms/PROTOCOL.md) asks a narrower question about predicting drug RNA.

**A short public summary**

> We asked whether models could help choose treatments worth testing for COPD, osteoporosis and Alzheimer’s disease. The most useful checks came from people. Repeat flare-ups accounted for most of the difference in treated attacks in one COPD trial. A known fracture treatment lowered both bone breakdown and formation markers. A brain RNA signal tracked earlier memory loss but weakened after accounting for pathology. We’re sharing the measurements, failed predictions and specific replication questions.

[Earlier specialist notes and drafts](https://github.com/difflabai/copd-perturb-gan/blob/45f4509/research/treatment/SHARE.md) · [Study design](../PROTOCOL.md) · [COPD PR](https://github.com/difflabai/copd-perturb-gan/pull/120) · [Bone PR](https://github.com/difflabai/osteoporosis-perturb-gan/pull/120) · [Alzheimer’s PR](https://github.com/difflabai/alz-perturb-gan/pull/166)
