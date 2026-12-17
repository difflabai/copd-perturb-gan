# Which COPD experiments have the clearest data?

**Timing correction, 17 December.** The second lab used several cell health tests with different reading times. [Checking the source records](../cell_readouts/TIMES.md) shows which conclusions still hold. The original archive labels overstated how closely these tests matched.

**8 of the 27 proposed experiments have well documented checks from two labs.** Riluzole made ParticleGAN’s first ten. It has a second cell check at both proposed levels. We still need to see whether it changes gene activity in lung cells. No medicine earned a treatment recommendation.

![8 medicines still need two gene readings each. We changed the levels for one proposal.](../../../docs/paired-checks.svg)

[Find these medicines](https://difflabai.github.io/copd-perturb-gan/#paired-list) · [All local plans](next.csv) · [All three searches](three_studies.csv) · [How to reproduce this](REPLAY.md)

## What changed?

We started with a lab that measured growth. We found another that checked cell health in several ways. A fall can be a warning about the cells. A steady signal cannot tell us that a drug works or is safe. We looked for two levels that the second lab had tested in the same cells with the same method.

| What we can check | Experiments |
|---|---:|
| Original plans with nearby readings in the second lab at both levels | 9 |
| Same tests and cell lines at both levels | 8 |
| Still works across the blood estimates we checked | 7 |
| If we can also change the two proposed levels | 11 |
| With exact drug identities, sample quality checks and original well records | **8** |

The last two rows allow us to choose compatible levels again. We used the experimental records to pick the levels before looking for a favorable signal. These are exploratory designs. We already knew the overall results. Each still needs **two gene measurements** in the original cell type, before repeats. The cells in the second lab are different from the cells used to study COPD. No test here measured breathing or lung function.

**The best documented plans are for capecitabine, domperidone, exemestane, fenofibrate, mebendazole, methotrexate, nilutamide and riluzole.** We changed the levels for domperidone. Clotrimazole, nevirapine and tiagabine have a second check with less documentation.

Palbociclib, ruxolitinib and selumetinib require a specific blood study. A lower estimate for selumetinib falls just below the upper proposal. Higher estimates can also bring a previously tested level into the pair. We found no replacement that works in all the groups.

## What could mislead us?

**Check methotrexate again.** At the lower proposed level, a separate test counted 78% as many immature neurons as its reference. At a nearby higher level it counted 105%. That is a single sample with three wells per level. It is a reason to investigate, and cannot establish harm in people. [Test description](https://clowder.edap-cluster.com/files/66df2dc2e4b0a7c65d2edf68/blob#page=1) · [Observations](tissue.csv)

The new Sanger comparison for docetaxel uses levels much lower than the other growth warnings. We’d keep those warnings visible. It has no paired confirmation in this test.

The airway panel covered two levels within the earlier estimate for 10 medicines. Only isoniazid had both measurements near its original gene tests. Its gene result still fell short.

We could check 51 of 170 earlier comparisons with the same tests at both levels. Of these, 28 lacked the original growth data but already missed the gene target. A new cell check cannot change that. We also checked the 10 comparisons where the old analysis used one growth reading for both levels. One COPD comparison, vorinostat, has two well-separated measurements in the same tests in place of the shared reading. Its 24-hour gene result still falls short.

[All 529 medicines](coverage.csv) · [Same tests](same_tests.csv.gz) · [Each cell line](next_lines.csv) · [Every alternative](menu.csv.gz) · [Model comparison and common results](RESULTS.md)

## Did the models help?

Across the three searches we tested predictions on 659 measurements for 99 medicines. Only one crossed the new lab’s main warning threshold. ParticleGAN’s first ten missed it. None of the 324 measurements within the earlier blood estimate crossed the threshold. **Too few warnings to pick a model.** Neither ParticleGAN nor CellGemma can supply the missing gene measurements.
