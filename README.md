# Can an existing medicine help people with COPD?

## Three drugs point to the same target

We used ParticleGAN to help rank **440 medicines listed in the US or Canada**. When we checked the targets afterward, **three of five** drugs that block MEK had shifted gene activity away from the COPD pattern at two concentrations. Only **one of the other 236** tested at both levels did.

![At 10 µM the growth signal was 1.0% of control for mirdametinib, 0.6% for binimetinib, 21.8% for trametinib and 11.0% for midostaurin. All were below our 80% minimum.](docs/search.svg)

**Mirdametinib ranked fourth, then 80th.** All four hits reduced the growth signal in lung cancer cells. Slower growth alone can change gene activity. This screen cannot tell us whether breathing improves.

## What did ParticleGAN add?

Chemical neighbors found four RNA hits in ten picks at 10 µM. Each ParticleGAN run found one. The two runs shared no picks.

<details>
<summary>Compare the ten-pick lists</summary>

![RNA passes in ten picks. Chemical neighbors found four, the two CellGemma profiles two each, average weights one and each ParticleGAN run one.](docs/methods.svg)

We compared how drugs look to a chemistry model, our trained assay networks and Google’s CellGemma. We also used gene activity measured in other cells. ParticleGAN 0.18.1 generated cell profiles for CellGemma and learned how to combine those signals. We saved each method’s ten picks before checking them against published measurements.

</details>

## What to test next

Can blocking MEK help airway cells clear mucus without harming them?

[Explore all 440 medicines](https://difflabai.github.io/copd-perturb-gan/#medicines) · [Search results](research/treatment/repurpose/README.md) · [Full report](RESEARCH.md) · [Methods and models](STUDY_GUIDE.md)

[Treatment decisions](research/treatment/README.md) · [How we combined the models](research/treatment/repurpose/README.md#what-particlegan-did)
