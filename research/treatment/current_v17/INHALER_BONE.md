# Could we tell which steroid would do the most for COPD?

**No. Our first choice was budesonide.** Changing how we wrote the same three molecules changed the winner in 173 of 343 comparisons. Each steroid already had evidence of fewer flare-ups. Even a random choice would have met that test.

**Writing the same amount two ways changed our choice.** Our earlier switch between 1 µM and 1 nM cannot establish that the model learned a dose response. [See both entries side by side](INHALER_PLASMA.md)

**What looks useful instead?** We compared published results in two trials. In both, the drop in treated flare-ups was larger in people with higher blood eosinophil counts. Eosinophils are a type of white blood cell. We would use this existing test and prior attacks as the starting point for evaluating any prediction of who benefits.

![Our top choice depended on spelling. Of 343 combinations, budesonide came first 170 times, fluticasone furoate 155 times and fluticasone propionate 18 times.](../../../docs/inhaler-bone.svg)

## What would we investigate next?

**Can we predict relief better than a blood count and a history of flare-ups?** Eosinophils are one clue. In [IMPACT](https://pubmed.ncbi.nlm.nih.gov/31281061/), adding fluticasone furoate was associated with 80 fewer treated attacks per 100 patient-years in the highest count group and 11 fewer in the lowest. The latter estimate was uncertain. People can have repeat attacks. In [ETHOS](https://pmc.ncbi.nlm.nih.gov/articles/PMC9738173/), both budesonide strengths also showed a larger relative effect at higher counts. [How we compared the groups](INHALER_GROUPS.md).

**Did the model recognize the inhaler?** The original predictions put both drugs first in the right airway studies. One match pointed away from the measured response. With equivalent chemical descriptions we found two positive matches in **29 of 343** comparisons with ParticleGAN, 36 with measured lung, 66 with reference lung and 92 with compressed lung. [Why all four fell short](INHALER_REFERENCE.md)

## What about harms?

Our separate [bone model](https://github.com/difflabai/osteoporosis-perturb-gan/blob/main/research/treatment/current_v17/INHALER_BONE.md) flagged budesonide for a closer look. In [ETHOS](https://des-pneumo.org/wp-content/uploads/2020/09/Rabe-ETHOS-nejmoa1916046_appendix.pdf#page=35), **2.1% in each group** had a fracture over one year with or without the higher strength. Confirmed pneumonia was more common with it, 4.2% versus 2.3%. The question of longer-term bone loss remains open.

These results do not establish which inhaler is safest or support changing treatment.

**What about longer use?** Five people on budesonide and three on placebo had a new spine fracture in a three-year study. Nearly half lacked paired spine X-rays. [Three unobserved cases could change the direction](INHALER_TRIALS.md#did-longer-follow-up-settle-the-bone-question).

[Compare the trials, fractures and pneumonia](INHALER_TRIALS.md) · [See what changed our ranking](INHALER_MATCH.md) · [Check the original plan](INHALER_BONE_PLAN.md)
