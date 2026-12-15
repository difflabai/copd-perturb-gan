# What our COPD search found

**No drug passed both lab checks.** We could assess **144 of 529 medicines**. All 144 fell short. For the other **385**, we still need more data. [Expanded results](../extended/README.md)

[Search all 529 medicines](https://difflabai.github.io/copd-perturb-gan/#medicines) · [Product IDs and routes](products.csv) · [Original measurements and ranks](assays.csv)

This page describes the original 440-medicine model test. The wider search includes 89 more medicines that lacked a result at the level needed for ranking.

## The four hits

We looked for a drug response pointing away from the difference between airway basal cells from eight people with severe COPD and a smoking history and eight healthy nonsmokers. The drug measurements were in A549 lung cancer cells. Smoking and diagnosis could both influence our target. Neither the direction nor the size of the change tells us how easily someone breathes.

Of 440 listed drugs tested, 30 passed at 10 µM. A lower reading was available for 241 drugs. These four passed at both levels. The final column comes from a **separate** [PRISM growth screen](https://depmap.org/repurposing/) in the same cell line at 10 µM.

| Drug and product information | ParticleGAN ranks | 10 µM | 1–1.2 µM | Growth vs control |
| --- | ---: | ---: | ---: | ---: |
| [Mirdametinib](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=4c41bf90-5fa7-4935-a95c-e047ea6bbf8e) | 4 / 80 | 0.080 | 0.0622 | 1.0% |
| [Binimetinib](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=6c3408ac-d401-4925-8a03-26591afbc240) | 113 / 77 | 0.088 | 0.089 | 0.6% |
| [Trametinib](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=0002ad27-779d-42ab-83b5-bc65453412a1) | 221 / 171 | 0.070 | 0.063 | 21.8% |
| [Midostaurin](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=11fa3fc9-6776-49a6-b1c1-653f627c3e58) | 231 / 115 | 0.104 | 0.069 | 11.0% |

The first three inhibit MEK. We noticed the shared target **after scoring**. A growth signal in a cancer line cannot tell us how many airway cells survived. Our minimum was 80%. See the [concentrations](concentrations.csv) and [individual RNA readings](signatures.csv.gz).

- **Mirdametinib** barely passed the lower cutoff of 0.06204. Only one of eight individual lower-concentration signatures and three of eight at 10 µM passed. We averaged the RNA patterns before scoring, so a few strong measurements can shift the result. Its [product label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=4c41bf90-5fa7-4935-a95c-e047ea6bbf8e) reports an adult mean steady-state peak of 188 ng/mL and more than 99% protein binding. With a molecular weight of 482.20 that suggests less than 0.004 µM free at that mean plasma peak. The lower RNA test still used at least 1 µM.
- **Binimetinib** also passed at about 1.11 µM against all six smoking-stratified contrasts by sign, with a median score of 0.055. The closest A549 growth measurement was 32% of control. At 0.0095 and 0.0285 µM, the two measured concentrations within the earlier free plasma estimate, both RNA readings missed.
- **Midostaurin** passed at six and 24 hours. In one series two low concentrations gave high scores, with a miss between them. **Trametinib** missed at six hours. Neither was a top-ten ParticleGAN pick.

We checked the other drugs with the same recorded targets. Of 241 medicines tested at both concentrations, **three of five MEK inhibitors passed both tests, compared with one of the other 236**. The three came from three chemical families. Selumetinib passed only at 10 µM and cobimetinib missed at both concentrations. All five had A549 growth below 80% of control at 10 µM. MEK1 and MEK2 label the same five medicines. Counting those labels separately would overstate the finding. We chose this comparison after seeing the hits.

We could map a specific target and action for 366 of 440 medicines in [Open Targets](https://platform-docs.opentargets.org/drug). Others can have missing or incomplete records. [All annotations](mechanisms.csv) · [Counts by target](target_counts.csv)

## Smoking history

We [recomputed](FOLLOWUP.md) the direction using people with and without COPD separately among former and current smokers. The six comparisons include four subsets of the same bronchial study and two small-airway comparisons. Only **[alogliptin](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=a3768c7e-aa4c-44d3-bc53-43bb7346c0b0)** among the 30 main RNA hits passed this extra check at 10 µM. It pointed in the expected direction in six of six comparisons. The median was 0.054. It ranked 271st and 242nd. At 1 µM its original score fell to 0.025. At 0.1 µM, within the plasma estimate, it reversed to −0.092. The six-hour reading at 10 µM was also negative. We would set it aside.

Only 99 of 440 drugs had two concentrations within an estimated unbound blood peak. None passed at both fixed concentrations. When we looked across 1,837 adjacent concentration pairs in 262 drugs, 15 pairs passed on RNA. None also had adequate growth evidence at both levels. Missing growth measurements remain unresolved. For example, the promising [diazoxide readings](../reach/diazoxide/README.md) depended on the experiment series.

[Smoking comparisons](views.csv.gz) · [Source cohorts](../cessation/REPLAY.md) · [Series and growth checks](series.csv.gz) · [How we judged exposure](../reach/PROTOCOL.md)

## Do lower readings hold up?

Of 582 tested concentrations in 135 medicines at or below our free plasma reference, 31 passed the RNA test. Eight also had growth support. Using the ParticleGAN reconstruction of the airway pattern gave the **same eight**. Neither profile supplied new biological observations.

Six had just one series close to the passing concentration. The other two had conflicting data. Only one of three series passed for **erlotinib** near 0.12 µM. The pooled 0.04 µM response for **vorinostat** passed, yet no individual series cleared the threshold. We average the RNA measurements before scoring, so the pooled score can exceed each individual score. None of these readings justifies a new lead.

We compared nearby concentrations across experiment series. We required at least two series, with every reading passing on RNA and growth. None qualified, using a factor of 1.10 or either sensitivity check at 1.05 and 1.20. A missing repeat leaves the result open. A conflicting repeat reduces confidence. These are exploratory checks.

[Every concentration within the reference](in_range.csv) · [Nearby readings](nearby.csv) · [Individual series](series.csv.gz) · [Comparison rules](FOLLOWUP.md)

## What about growth in airway cells?

Only **two of 440** listed medicines also appeared in the 115-compound panel we analyzed for [growth in airway cells](../airway/README.md). Neither sirolimus nor decitabine passed the main RNA cutoff. Both also fell below the earlier growth cutoff at 5 µM. None of the four two-concentration hits had a match, so the earlier screen cannot settle whether blocking MEK helps airway cells. Growth in one donor would still leave mucus clearance untested.

[Both structural matches](other_cells.csv) · [Our earlier measurements](../airway/complete.csv) · [Source screen](https://pubmed.ncbi.nlm.nih.gov/40065746/)

## What would change the decision?

A more useful lead would preserve mucus transport or barrier function in viable airway cells at plausible free exposure across smoking-matched donors. We would still need evidence about breathing, everyday activity and exacerbations. A change in RNA alone cannot show repair.

## What ParticleGAN did

Chemical similarity found **four of ten** RNA hits, including three of the four that passed at two concentrations. The two ParticleGAN lists shared no drugs. Each found **one of ten**. Mirdametinib passed twice. Crizotinib, the repeat’s hit, missed at the lower concentration. Replacing generated profiles with measured profiles retained ten picks in the first search and nine in the repeat without changing either hit count.

We used [ParticleGAN 0.18.1](https://github.com/HyperGAN/ParticleGAN/releases/tag/v0.18.1) twice.

1. **Represent cells.** We trained on groups of donors and checked the generated profiles at three points in training. All 24 [comparisons](refits.csv) reproduced the profiles from our earlier study. That let us reuse [CellGemma](https://huggingface.co/google/cellgemma-e4b) outputs for those exact inputs. We also tried measured profiles and drug descriptions alone. Simulated cells add no donors.
2. **Combine evidence.** We gave our models 16 ways to score a drug using chemical structure, our assay networks, CellGemma and measured responses in two other cell lines. We kept the best 24 of 64 weight combinations on development drugs. ParticleGAN learned from those examples and proposed new combinations over 1,200 steps. We chose a rule on separate development families, then used it to rank the listed medicines.

We kept all 360 listed chemical families and all families with an earlier approval record out of response training. That left 479 development compounds. We saved [ten choices per method](../../rounds/2026-12-15-products/picks.json) before opening the comparison. Some compounds featured in earlier analyses or may have been seen in pretraining. This is a retrospective test.

[All 33 lists scored](performance.csv) · [Drug rankings](rankings.csv) · [Inputs](inputs.csv) · [Training history](search.csv) · [Weights](weights.csv) · [Full results](results.json)

## What the scores mean

- **Listed.** We matched 440 ingredients by name or parent compound to single-ingredient human products in [Canada](https://www.canada.ca/en/health-canada/services/drugs-health-products/drug-products/drug-product-database/extracts.html) or the [US](https://www.fda.gov/drugs/drug-approvals-and-databases/national-drug-code-directory) with comparable drug measurements. These December 2026 listings cannot establish local stock, exact formulation or suitability. Coverage outside these two countries is unknown.
- **RNA.** The score measures how closely [measured gene activity](https://pmc.ncbi.nlm.nih.gov/articles/PMC5990023/) points opposite the study pattern. The main test uses 10 µM for 24 hours. The cutoff here was about 0.06204. We required a score above both 0.05 and the 90th percentile on development drugs. This is a similarity score, with no direct interpretation as a percentage of recovery.
- **Exposure.** We checked two concentrations at or below the [estimated free plasma peak](https://www.nature.com/articles/s41467-023-40064-9), then looked for at least 80% of control in a separate [growth assay](https://depmap.org/repurposing/) at nearby levels. Concentrations reaching the relevant tissue could differ. Missing measurements remain unknown.

[Study rules](PROTOCOL.md) · [Exploratory checks](FOLLOWUP.md) · [How to reproduce this](REPLAY.md) · [Back to the report](../../../RESEARCH.md)
