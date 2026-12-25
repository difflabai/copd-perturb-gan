# Finding existing medicines that might help

Our machine learning models simulate gene activity at two drug concentrations. **All eight signals disappeared when we doubled the assumed change.**

## [Alzheimer’s](https://difflabai.github.io/alz-perturb-gan/)

**Can we protect memory and independence?**

**0 of 10 medicines** narrowed the gap in brain cell activity at both levels.

[Explore the simulation](https://difflabai.github.io/alz-perturb-gan/simulation.html#explore) · [Checks](https://difflabai.github.io/alz-perturb-gan/simulation.html#checks)

## [COPD](https://difflabai.github.io/copd-perturb-gan/)

**Can we ease breathing and prevent flare-ups?**

**2 of 170 medicines** narrowed the gap in lung tissue at both levels. They were imatinib and benzydamine.

[Explore the simulation](https://difflabai.github.io/copd-perturb-gan/simulation.html#explore) · [Checks](https://difflabai.github.io/copd-perturb-gan/simulation.html#checks)

## [Osteoporosis](https://difflabai.github.io/osteoporosis-perturb-gan/)

**Can we prevent fractures and keep people mobile?**

**6 of 161 medicines** shifted bone cells toward an earlier stage at both levels.

[Explore the simulation](https://difflabai.github.io/osteoporosis-perturb-gan/simulation.html#explore) · [Checks](https://difflabai.github.io/osteoporosis-perturb-gan/simulation.html#checks)

## Did ParticleGAN help?

We repeated the simulation using only group averages. Both COPD signals and five of the six bone signals appeared again. **ParticleGAN added one signal, for penicillin V.** Just two of the six bone models agreed on it. [Check the six runs](https://difflabai.github.io/osteoporosis-perturb-gan/simulation.html?drug=CHEMBL615&runs=1#explore)

We also chose three medicines per project using ParticleGAN, then three using a simple average. We checked their gene patterns against separate human samples at both concentrations. **ParticleGAN scored zero out of three in every project.** The average found one uncertain match in Alzheimer’s. This test cannot establish patient benefit.

In a separate experiment we tried predicting each drug’s effect on gene activity from its chemical structure. All three projects missed every lab match in their first five picks. [Alzheimer’s picks](https://difflabai.github.io/alz-perturb-gan/simulation.html#shortlist) · [COPD picks](https://difflabai.github.io/copd-perturb-gan/simulation.html#shortlist) · [Osteoporosis picks](https://difflabai.github.io/osteoporosis-perturb-gan/simulation.html#shortlist)

## What would we check next?

* **Alzheimer’s** · Do human neurons keep their connections and activity at a concentration that can reach the brain?
* **COPD** · Can airway cells move mucus more effectively without losing healthy cells?
* **Osteoporosis** · Does a medicine reduce bone breakdown while allowing new bone to form?

We measured a gap in gene activity between people with and without the disease in the brain and lung studies. For bone, we compared two stages of normal cell development. Each medicine supplied a direction measured in lab cells. We then varied how far to move in that direction. The actual concentrations stayed fixed.

The [earlier JEPA test](https://difflabai.github.io/alz-perturb-gan/jepa.html#how-we-tested-the-models) also favored a simple average. We used the existing ParticleGAN generators for this simulation. We did not use JEPA to predict drug effects.

Read the separate patient comparisons for [daily skills](https://difflabai.github.io/alz-perturb-gan/jepa.html#how-we-checked-the-trial), [flare-ups](https://difflabai.github.io/copd-perturb-gan/flare-ups.html#how-we-counted-flare-ups) and [fractures](https://difflabai.github.io/osteoporosis-perturb-gan/clinical-fractures.html#how-we-counted-fractures).

<!-- earlier reports -->

<details>
<summary>Patient comparisons · 24 December 2026</summary>

## Previous overview

Our machine learning models simulate gene activity to guide the search. Trials show how patients fared.

## [Alzheimer’s](https://difflabai.github.io/alz-perturb-gan/)

**Can we protect memory and independence?**

No clear winner for daily skills. After a year, galantamine and donepezil differed by 0.21 points out of 60.

[How we checked the trial](https://difflabai.github.io/alz-perturb-gan/jepa.html#how-we-checked-the-trial)

## [COPD](https://difflabai.github.io/copd-perturb-gan/)

**Can we ease breathing and prevent flare-ups?**

In a high-risk group, 57 in 100 on azithromycin needed flare-up care in a year, versus 68 on placebo.

[How we counted flare-ups](https://difflabai.github.io/copd-perturb-gan/flare-ups.html#how-we-counted-flare-ups)

## [Osteoporosis](https://difflabai.github.io/osteoporosis-perturb-gan/)

**Can we prevent fractures and keep people mobile?**

In separate trials, 4 to 5 fewer people in 100 had another fracture on alendronate or zoledronic acid than on placebo.

[How we counted fractures](https://difflabai.github.io/osteoporosis-perturb-gan/clinical-fractures.html#how-we-counted-fractures)

## Did AI help?

We trained 70 ParticleGAN models on Alzheimer’s brain cell data, including 20 with a method called JEPA. A simple average was better at predicting gene activity. We won’t use JEPA to choose medicines on this evidence. [How we tested the models](https://difflabai.github.io/alz-perturb-gan/jepa.html#how-we-tested-the-models)

## What would we check next?

* **Alzheimer’s** · Compare [daily skills and side effects at equal cost](https://difflabai.github.io/alz-perturb-gan/jepa.html#what-could-change-the-treatment-decision).
* **COPD** · Check [hospital stays, deaths and harms separately](https://difflabai.github.io/copd-perturb-gan/flare-ups.html#what-should-we-compare-next).
* **Osteoporosis** · Compare [who finishes treatment safely, avoids fractures and stays mobile](https://difflabai.github.io/osteoporosis-perturb-gan/clinical-fractures.html#what-could-change-the-choice).

We found no new use for a medicine. These are research priorities. Discuss any treatment change with a clinician.

</details>


[All three studies · 24 December 2026](https://difflabai.github.io/copd-perturb-gan/findings.html)

<details>
<summary>Previous findings and forecasts · 22 December 2026</summary>

**The best result was finding clinical comparisons our own search had missed.** We recovered an inhaler benefit, found a fracture treatment that our first rule ranked too low and checked whether better thinking scores meant more independence. We found no new use for a medicine. These analyses can guide the next study. They cannot tell an individual which treatment to take.

## A short version to share

> We tested whether ParticleGAN and Google’s CellGemma could use cell data and clinical measurements to find existing drugs that help people in everyday life. The most useful step was comparing the same treatment at the same visit across trials. That brought back results the first rankings missed. Simpler predictions often did as well or better. We published the rankings, the misses and the clinical comparisons so another team can test them on independent data.

| Project | What we found | What we would ask a trial team |
| --- | --- | --- |
| [COPD](https://difflabai.github.io/copd-perturb-gan/) | Our ranking left out [glycopyrronium](current_v17/MATCHED_EVIDENCE.md). In three of four trials, 10 to 13 more people per 100 felt better after six months on the powder than on placebo. We found no clear advantage over tiotropium. | How many people felt better, stayed on treatment and avoided a severe flare-up over a year? Keep the original groups and follow people who stopped. |
| [Osteoporosis](https://difflabai.github.io/osteoporosis-perturb-gan/) | Giving more weight to fractures prevented moved [zoledronic acid](https://github.com/difflabai/osteoporosis-perturb-gan/blob/main/research/treatment/current_v17/MATCHED_EVIDENCE.md) from third to first. In three trials, about 3 to 6 fewer people per 100 had new spine fractures on X-ray over two years than on placebo. | Compared with another available treatment, who had fewer painful fractures, kept moving and avoided serious side effects? |
| [Alzheimer’s](https://difflabai.github.io/alz-perturb-gan/) | We selected [galantamine](https://github.com/difflabai/alz-perturb-gan/blob/main/research/treatment/current_v17/MATCHED_EVIDENCE.md). Thinking scores improved in three trials. Each left open whether everyday activities improved at six months. A broader review found a small average advantage. | How much help did people need, and how many stayed on treatment? Report daily function and reasons for stopping together. |

**Why we flagged budesonide.** In the [same one-year trial](current_v17/ETHOS_YEAR.md), 44% improved with budesonide added to two other inhaled medicines, versus 37% on the other two alone. Confirmed pneumonia affected 4.2% versus 2.3%. The difference persisted after accounting for time on treatment. This was [our own flag](current_v17/COMPLETION.md). It tells us nothing about current regulatory status. Two counts would help. Among the 937 and 766 people who improved, how many in each original group also had confirmed pneumonia?

## What we learned from 30 diabetes trials

**Count people, then check what happened to them.** A single report could change seven of nine [COPD comparisons](current_v17/MATCHED_REPORTS.md) and all six [hip fracture comparisons](https://github.com/difflabai/osteoporosis-perturb-gan/blob/main/research/treatment/current_v17/MATCHED_REPORTS.md) we could score. Our [only dementia comparison](https://github.com/difflabai/alz-perturb-gan/blob/main/research/treatment/current_v17/MATCHED_REPORTS.md) matched the model’s pick. The same study measured thinking directly and found similar decline in both groups. For teams with trial records, the most useful next step is to link serious reports to confirmed attacks, fractures or measured function in the same people.

## Could we cover more drugs?

**We went from 78 of 102 trial comparisons to 99.** We added a second way to connect drugs to tissue data. It uses the drug’s target when we lack a usable structure. The 21 extra comparisons covered 17 medicines. We still needed a clinical measurement from every trial. This gave us a better test of the models, without adding a patient.

* [COPD](current_v17/TARGET_FORECAST.md) — We underestimated the improvement in breathing scores on dupilumab in two trials. The strongest reason to study the right group is fewer flare-ups.
* [Osteoporosis](https://github.com/difflabai/osteoporosis-perturb-gan/blob/main/research/treatment/current_v17/TARGET_FORECAST.md) — Our forecasts came close for teriparatide and denosumab. Hip density alone did just as well. Retraining without a discontinued drug left the model behind.
* [Alzheimer’s](https://github.com/difflabai/alz-perturb-gan/blob/main/research/treatment/current_v17/TARGET_FORECAST.md) — We first predicted faster loss of daily skills with donanemab. The larger trial showed slower loss. Keeping real trials in the last step corrected the direction. A simpler calculation did that too.

## For teams testing the models

We used the same release of ParticleGAN across the projects. We combined its predictions with CellGemma’s, then checked against outcomes in drug families excluded from training.

* [COPD](current_v17/MOLECULE_FORECAST.md) — Airflow alone gave a closer estimate for 8 of 14 medicines. The [extra eight runs](current_v17/FORECAST_STABILITY.md) did better when we hid which drug had which score.
* [Osteoporosis](https://github.com/difflabai/osteoporosis-perturb-gan/blob/main/research/treatment/current_v17/MOLECULE_FORECAST.md) — Hip density alone was closer for 6 of 9.
* [Alzheimer’s](https://github.com/difflabai/alz-perturb-gan/blob/main/research/treatment/current_v17/MOLECULE_FORECAST.md) — Average error was 1.65 points on a 100-point daily skills scale. Predicting no difference missed by 1.67.

A useful replication would freeze the drug list, the simpler alternatives and the outcomes before scoring a fresh set of trials. Keep adverse events, symptom relief and ability to function separate. Repeated model runs cannot add patients.

</details>

<details>
<summary>Earlier questions, draft messages and the game-inspired search · 13 December</summary>

13 December 2026 · Secondary analyses of public data · Research use

**The strongest new clinical question concerns repeat COPD attacks.** The best reason to share the model work is a set of tests that show when a good-looking prediction would have misled us. None establishes a new treatment for patients.

Start with the benefit people need. Look for interventions that could produce it and evidence that they reach the right tissue at a tolerable exposure. Prior human use anywhere helps assess feasibility. Approval status is recorded separately. No country or approval list determined the mechanism search.

## What to send and to whom

| Audience | Finding to open with | Specific request |
|---|---|---|
| COPD trial investigators | In [a two-year acetylcysteine trial](acetylcysteine/README.md), 72% of the crude gap in treated attacks came after the first. Exactly 41 people per arm had a hospital admission for an attack. Neither primary outcome showed a clear benefit. | Send the [figure](acetylcysteine/episodes.png) with [three questions](acetylcysteine/CLARIFICATION.md). Resolve the two count discrepancies and ask for recurrent events by prior history and observation time. |
| PANTHEON investigators | In a [different one-year trial](acetylcysteine/pantheon/README.md), repeat episodes contributed about 78% of the estimated difference at day 360 when counting up to three attacks of any severity. | Send the [figure](acetylcysteine/pantheon/recurrence.png) with [questions about censoring](acetylcysteine/pantheon/share.md). This estimate cannot be applied directly to the raw annual totals or treated attacks. |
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
* **Feedback from the same study.** In a [separate comparison](feedback/within/README.md), one game controller and regression each found four bone marker hits with no overlap. Together they reached [eight in ten](https://github.com/difflabai/osteoporosis-perturb-gan/blob/research/treatment-focus/research/treatment/feedback/within/coverage.png). The next controller pairing got five and one warning. Two cheaper pairings tied eight. Removing neural forecasts reduced one regression’s yield from eight to five, but that advantage weakened with more training families. [RG-108 and DMOG](https://github.com/difflabai/osteoporosis-perturb-gan/blob/research/treatment-focus/research/treatment/feedback/within/FUNCTION.md) have mixed follow-up evidence. No consistent gain appeared in airway or neural cells.
* **Choosing among proposals.** In the [airway replay](feedback/within/README.md#did-the-generator-propose-good-lists-that-selection-discarded), 9 and 16 of 24 game proposals included a growth hit, versus 6 and 7 fresh random lists. Both selected game lists missed every hit. Most of the apparent gain came from one chemical family. The selection step lost useful options.
* **A check that changed the answer.** We removed all families linked to these screens from the RNA fits, then tested the [other 194 entries](feedback/extension/README.md). The apparent reduction in bone warnings reversed across three samplers. Results across seeds do not add people. The assay outcomes were historical.
* **Human exposure matters.** Two of 231 drug–cell pairs with two levels within a [compiled free plasma estimate](reach/README.md) passed both RNA cutoffs. Neither had supporting growth results at both levels. The airway case, [diazoxide](reach/diazoxide/README.md), depended on a single series. The bone proxy case, gemcitabine, coincided with severe growth suppression in cancer lines.

Across [50 placebo comparisons](trial_effects/README.md), 31 small molecules had structures for the earlier linked test. Rankings showed no dependable advantage over simpler approaches. These studies cannot establish clinical utility by aggregating unlike endpoints. The first measurement remains a strong reference for deciding what to repeat.

## A short public summary

> We tested whether a model that proposes game strategies could choose better experiments for COPD, osteoporosis and Alzheimer’s disease. It explored more choices with the game settings. It didn’t consistently beat the first lab measurement. We also found three questions worth checking in existing studies. Which COPD flare-ups were prevented? How much of a bone marker change was explained by fewer cells? Does a neuronal response persist at concentrations that reach the brain? We’re sharing the results and the comparisons that changed our minds.

[Earlier specialist notes and drafts](https://github.com/difflabai/copd-perturb-gan/blob/45f4509/research/treatment/SHARE.md) · [Study design](../PROTOCOL.md) · [COPD PR](https://github.com/difflabai/copd-perturb-gan/pull/120) · [Bone PR](https://github.com/difflabai/osteoporosis-perturb-gan/pull/120) · [Alzheimer’s PR](https://github.com/difflabai/alz-perturb-gan/pull/166)

</details>
