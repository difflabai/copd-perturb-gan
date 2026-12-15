# Can an existing medicine help people with COPD?

## Three drugs point to the same target

We used ParticleGAN to help rank **440 medicines listed in the US or Canada**. When we checked the targets afterward, **three of five** drugs that block MEK had shifted gene activity away from the COPD pattern at two concentrations. Only **one of the other 236** tested at both levels did.

![At 10 µM the growth signal was 1.0% of control for mirdametinib, 0.6% for binimetinib, 21.8% for trametinib and 11.0% for midostaurin. All were below our 80% minimum.](../../docs/search.svg)

**Mirdametinib ranked fourth, then 80th.** All four hits reduced the growth signal in lung cancer cells. Slower growth alone can change gene activity. This screen cannot tell us whether breathing improves.

Only **99 of 440** medicines had two measured concentrations within the estimated free blood peak. None passed at both. Exposure in blood can differ from exposure in the airways.

## What to test next

- **Check the MEK signal in airway cells.** Mirdametinib passed in only one of eight individual lower-dose RNA readings. Look for better mucus transport or barrier function in smoking-matched donor cells with preserved growth and plausible airway exposure.
- **Set alogliptin aside.** It was the only one of 30 main RNA hits to meet our [smoking-matched check](repurpose/README.md#smoking-history) at 10 µM. It missed at 1 µM and pointed the other way after six hours.

Of 440 medicines, just two also appeared in our [earlier airway cell panel](repurpose/README.md#what-about-growth-in-airway-cells). Neither passed the RNA test. We still need a direct test of the four hits in airway cells.

## How the models compared

Chemical neighbors found four RNA hits in ten picks at 10 µM. Each ParticleGAN run found one. The two runs shared no picks.

![RNA passes in ten picks. Chemical neighbors found four, the two CellGemma profiles two each, average weights one and each ParticleGAN run one.](../../docs/methods.svg)

Switching to measured profiles left the first ten unchanged and replaced just one drug on the repeat. The repeat still found only one hit.

[How we searched](repurpose/PROTOCOL.md) · [Model scores](repurpose/performance.csv) · [Saved picks](../rounds/2026-12-15-products/picks.json)

[Explore all medicines](https://difflabai.github.io/copd-perturb-gan/#medicines) · [Decisions and data](repurpose/README.md)

[Full report](../../RESEARCH.md) · [21 placebo comparisons](trial_effects/TRIALS.md) · [Study notes](NOTES.md) · [Data and methods](EVIDENCE.md) · [Questions for investigators](SHARE.md)
