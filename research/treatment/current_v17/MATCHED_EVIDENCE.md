# An inhaler we missed helped more people feel better

**Glycopyrronium powder deserves a place in our comparison.** In three trials, 10 to 13 more people per 100 reported a meaningful improvement at six months than with placebo. In a fourth the difference was about four, and could be due to chance. We found no convincing reason to prefer it to tiotropium.

![At 26 weeks, 10.5, 10.1, 13.2 and 3.9 more people per 100 improved with glycopyrronium powder than with placebo. The fourth result and the one-year estimate of 3.5 were uncertain.](../../../docs/same-question.svg)

## What did we learn by matching trials?

Our [first ranking](rank_transfer/predictions.csv) put glycopyrronium **11th of 25**, outside the four places. We had no answer for it from the largest trial. That study tested several drugs. We traced the single-drug group in the [full report](https://portal.dimdi.de/data/ctr/O-2710973-1-0-4B4D11-20140319095109.pdf#page=14) and checked the same powder, dose, survey and visit in three more studies. We kept the weaker result.

| Powder compared with placebo | Improved with inhaler | With placebo | Extra per 100 |
| --- | ---: | ---: | ---: |
| [GLOW1, 26 weeks](https://www.pmda.go.jp/drugs/2012/P201200141/300242000_22400AMX01403_K113_5.pdf#page=8) | 56.8% | 46.3% | 10.5 |
| [GLOW2, 26 weeks](https://www.pmda.go.jp/drugs/2012/P201200141/300242000_22400AMX01403_K112_5.pdf#page=14) | 58.9% | 48.8% | 10.1 |
| [GLOW7, 26 weeks](https://www.dovepress.com/getfile.php?fileID=23085#page=6) | 68.1% | 54.9% | 13.2 |
| [SHINE, 26 weeks](https://portal.dimdi.de/data/ctr/O-2710973-1-0-4B4D11-20140319095109.pdf#page=14) | 60.5% | 56.6% | 3.9, uncertain |
| [GLOW2, 52 weeks](https://www.pmda.go.jp/drugs/2012/P201200141/300242000_22400AMX01403_K112_5.pdf#page=14) | 54.3% | 50.8% | 3.5, uncertain |

Improvement means gaining at least four points on a survey about breathing, activity and daily life. We subtracted the printed percentages. These were current or former smokers with moderate to severe COPD. GLOW7 was predominantly Chinese. Some studies reused earlier answers. GLOW2 contributes two visits from one study. The results leave open how long a person benefits.

**What about attacks?** In [GLOW1](https://pmc.ncbi.nlm.nih.gov/articles/PMC3266210/), [SHINE](https://portal.dimdi.de/data/ctr/O-2710973-1-0-4B4D11-20140319095109.pdf#page=22) and [GLOW2](https://www.pmda.go.jp/drugs/2012/P201200141/300242000_22400AMX01403_K112_5.pdf#page=15), about seven fewer people per 100 had a recorded moderate or severe flare-up. Follow-up differed. [GLOW7](https://pmc.ncbi.nlm.nih.gov/articles/PMC4293291/) was inconclusive. A [blinded comparison with tiotropium](https://doi.org/10.1186/1471-2466-14-4) also found no clear difference on the survey at 12 weeks.

## What could change the choice?

This is an existing [maintenance inhaler](https://www.ema.europa.eu/en/documents/product-information/seebri-breezhaler-epar-product-information_en.pdf#page=2). Glaucoma and trouble emptying the bladder matter. Trial exits for side effects showed no clear excess over placebo. The reports cannot tell us how many of the same people improved **and** stayed on treatment. A useful next comparison would track those outcomes together, including after stopping, against an active inhaler on the same background care. These results do not demonstrate repair of smoking damage.

**ParticleGAN underestimated the benefit.** Asked to predict the average survey change from a breathing test, it missed by 2.68 points across the two planned comparisons. A straight line missed by 2.32. We recovered useful evidence by matching trials. The model did not discover this treatment.

[Checks, exact counts and forecasts](MATCHED_EVIDENCE_METHODS.md) · [Original search](PREFERENCES.md) · [Why we flagged budesonide](COMPLETION.md)
