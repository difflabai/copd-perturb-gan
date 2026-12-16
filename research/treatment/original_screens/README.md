# Did another airway test turn up a COPD treatment?

**Vorinostat gave a signal in airway cells. It’s a weak lead for COPD.** The cells had an inherited defect. We don’t know if the drug helps airways damaged by smoking. Growth slowed in a separate cell test.

![The estimated free peak in blood was 0.35 µM. A repeat airway test gave a half-response at 0.93 µM. In another test both readings met the protein target at 3.13 µM. Rat cells reached a different target at 14.17 µM.](../../../docs/screen-check.svg)

[Find a medicine](https://difflabai.github.io/copd-perturb-gan/#screenknown) · [Chart data](chart.csv) · [All results](results.csv) · [All 33 rankings](methods.csv) · [Reproduce the search](REPLAY.md)

## What did the extra data solve?

**260 of the 359 incomplete medicines** had a clear result on at least one other measure in this search. We found 264 with the exact chemical identity. 4 had only inconclusive or incomplete results. Including [verified salt forms](MATERIALS.md) separately raised coverage to **270**. We counted each drug once even if several experiments included it.

80 gained a result that our [earlier cell search](../cell_checks/README.md) didn’t provide. Across those two searches, coverage grew from 199 to 279 using exact matches here. A negative result counts as evidence. These are different measurements. None fills in a missing gene test or changes the [original treatment decision](../parent_levels/current.csv).

## What was worth a second look?

**Vorinostat is the best example of why a repeat matters.** We found one airway reading of 24.84%. The file has room for two, and we required two at or above 8%. We left the result open. The same sample then showed activity in [another airway test](https://pubchem.ncbi.nlm.nih.gov/bioassay/743267) and a [rat cell test](https://pubchem.ncbi.nlm.nih.gov/bioassay/743402). All three used an inherited form of faulty CFTR. [Smoking can impair the same channel](https://pubmed.ncbi.nlm.nih.gov/22768130/), but the cause and the tissue context differ.

* The [airway follow-up](curves.csv) estimated a half-response at 0.933 µM. The measured changes were small at 0.21 µM and larger at 0.6 µM. The rat assay used a different measure, a 35% response at 14.17 µM. These are different endpoints.
* Our earlier free blood estimate was 0.92 µM. A [second source](https://dailymed.nlm.nih.gov/dailymed/lookup.cfm?setid=cd86ee78-2781-468b-930c-3c4677bcc092) reports a mean peak of 1.2 µM total and about 71% binding. That gives **about 0.35 µM free**. The binding study used higher concentrations. Neither estimate establishes the amount that reached an airway cell. The drug can cause anemia and low platelets.
* Another test measured a signal linked to [CFTR production](https://pubchem.ncbi.nlm.nih.gov/bioassay/1224863) in cervical cancer cells. At 3.13 µM both readings first cleared an eightfold rise with at least 80% cell viability. Another submission had an unspecified result. Four other drugs with an active submission had an inactive one too. We [kept these conflicts](paired_production.csv).
* At 0.37 and 0.74 µM in our [earlier lung cancer cell comparison](../shared_tests/measurements.csv), neither gene change met the repeat rule. Both levels had a separate growth warning. Earlier human tissue studies of vorinostat reported [a gain in channel activity](https://pubmed.ncbi.nlm.nih.gov/19966789/) and [lower CFTR expression in another system](https://pubmed.ncbi.nlm.nih.gov/28478266/). These are different measurements. We would want evidence of **better mucus clearance in human airways damaged by smoking**, preserved cell growth and a tolerable exposure before pursuing the drug.

## Did anything else repeat?

Among 1,675 exact matches including research compounds, only two had both required initial measurements above target. **Both failed both follow-ups.** Of seven listed medicines with an initial signal, five had an inactive follow-up. For erythromycin we have no matched follow-up. Vorinostat was the only listed one active in both. The experimental compound semaxanib also gave both signals, with an airway half-response at 10.84 µM. Neither had the required second initial reading.

Adding salt forms brought in daunorubicin, with both follow-ups active. Its airway half-response of 7.44 µM is over 34 times the higher [earlier free blood estimate](../parent_levels/current.csv). High concentrations of a mixture or an encapsulated product cannot establish free drug in airways. The [separate microscopy test](https://pubchem.ncbi.nlm.nih.gov/bioassay/1224864) measured fluorescence, not restored transport. None of its seven active matched submissions was one of the five production signals.

## Did ParticleGAN pick better drugs?

**No.** Neither full run picked a confirmed hit. Of the original tens, only three and two choices had the exact airway measurement. We then gave all methods the same 163 measured drugs. Six lacked a second reading after an initial positive. Among 329 ranked medicines in the production screen there were six unresolved results, including one choice in the second run. The missing result affects its measured comparison too.

We also scored the initial laboratory labels alone. This extra check drops our repeat requirement. ParticleGAN picked **0 of 6** initial airway signals in either ten. Chemical similarity found olanzapine. A model trained on a different cell type found disulfiram. Both drugs fell short on follow-up. Across 942 hit–miss pairs, the generated inputs changed the order of 11 pairs in the first run and three in the second. The first change helped on eight and hurt on three. All three changes in the second run hurt. The same six positives recur in those pairs. This is too little evidence for a ranking advantage.

## What did the models have to work with?

| Test | Ranked drugs | Met the rule | Fell short | Unknown |
|---|---:|---:|---:|---:|
| Airway salt transport | 163 | 0 | 157 | 6 |
| CFTR production | 329 | 0 | 323 | 6 |

Each row uses its own exact matches. We kept the [original lists](../repurpose/README.md) and also asked every method to choose ten from the same set in each row. Predictions came from an earlier gene study, including ParticleGAN 0.18.1 with the Alzheimer’s v17 setup. We saved the [lists and identifiers](https://github.com/difflabai/copd-perturb-gan/commit/239b21d8753c6495549a5a36800f6ea234324c91) before processing activities. The models never trained on these outcomes here. Earlier databases may include related tests.

[Individual medicines](medicines.csv) · [Unresolved comparisons](all_pairs.csv) · [Changes in rank](rank_pairs.csv) · [Signals and follow-ups](signals.csv) · [Recorded levels](curves.csv) · [Human levels](blood.csv)

Before pursuing this drug, we would need to see mucus move better in smoke-damaged human airways at an amount that leaves cells healthy.
