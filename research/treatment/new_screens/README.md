# Do four more studies fill the COPD gaps?

**We found two lab levels for 11 more medicines in other cells.** None repeated the gene change at both levels. We still need the lung cell tests.

![Of 359 medicines with too little data, 84 had new readings in other cells, 19 had a level inside our blood estimate, 11 had two in one screen and none repeated the change at both.](../../../docs/new-screens.svg)

[Find a medicine](lookup.csv) · [What we fixed in advance](PLAN.md) · [Reproduce the results](REPLAY.md)

## What could we compare?

We started with 359 medicines missing a result. We found gene readings for 84 of them in liver, breast cancer or bone cancer cells. Only 19 had a usable reading at a level within our estimate of free drug in the blood. For 11 we could check two levels at least twofold apart in the same study. We asked if the drug shifted gene activity away from the disease pattern each time. **None did.**

Disulfiram, fenofibrate, mesalamine and metronidazole had two exact matches in both cell types. All four missed. A rounding allowance added prednisone to that group. It missed too.

**Across the full list, including drugs we had checked before**, 53 of 137 medicines had sufficient data for that two-level test in at least one study. These other cell types can tell us whether a signal appears elsewhere. They cannot fill in a missing lung cell test or tell us if a medicine will make breathing easier. Our [treatment decisions](../parent_levels/current.csv) stand.

## Did two different cell types agree?

We compared liver cells and bone cancer cells after 24 hours. We kept only matching substances and levels within the blood estimate. A repeat required at least two plates per level in each cell type.

| Check | Medicines |
| --- | ---: |
| Exact levels available on paper | 24 |
| Usable readings in both studies at both levels | 23 |
| Also usable on every planned plate | 18 |
| Two usable levels if labels could differ by 1% | 29 |
| Gene change at both levels in both cells, either way | 0 |

Doxorubicin lost all three samples at 3 µM in the bone cell study because of viability flags. We report the missing reading separately. For eight of the 24 planned comparisons, one level also had an original lung cell measurement. **None had both matching levels in the original cells.** Using a higher blood estimate, the drug-free threshold, the ParticleGAN pattern or a different way to compare genes also yielded no two-cell repeat. We kept [every failed comparison](comparisons.csv.gz).

## What looked promising at first?

At 0.03 µM in liver cells, doxorubicin cleared the original gene cutoff. It missed the ParticleGAN, rank, median and stricter control checks. That level was outside the selected pair of 1 and 3 µM. The [image count](../image_counts/all_levels.csv) at 0.041 µM was 30% of the control value. PRISM and CTRP did not show the same drop. This is a warning from another test, with no evidence of improvement in people.

[Nearby growth tests](nearby.csv) · [Every gene reading](levels.csv.gz) · [Agreement with the original cells](agreement.csv)

## Did ParticleGAN pick better medicines?

**No advantage here.** Among the original ten choices from each of 33 rankings, at most 1 had usable results in both new screens at exactly 10 µM. We gave every method the same 43 previously ranked medicines with matching labels and locked its top ten again before scoring. Both screens had usable results for 42 of them. No medicine met the gene target in both. No method found a hit among the 37 ranked medicines in a separate liver screen at that level either. This high concentration tests the predictions. It often exceeds our blood estimates.

We also compared the order of the predictions with the weaker response in the two cells. A rank correlation of 1 means the order matches exactly. Zero means no consistent ordering. The two ParticleGAN runs scored 0.309 and 0.195. Substituting measured data scored 0.312 and 0.198. That is too little evidence to favor ParticleGAN. We used the archived ParticleGAN 0.18.1 runs and the [shared Alzheimer’s formulation](../formulation.source.json). We did no new fitting here.

[33 methods](methods.csv) · [Per-drug results](outcomes.csv) · [Differences and uncertainty](contrasts.csv.gz) · [Controls and checks](signals.csv)
