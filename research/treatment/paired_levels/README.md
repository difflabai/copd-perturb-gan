# What did 63 more comparisons tell us?

**We could compare 108 medicines at levels within our blood estimates, up from 45.** None repeated the gene change we wanted. ParticleGAN and a simple regression ranked them about equally well.

![The number of medicines we could compare within the estimated range went from 45 to 108. None cleared both checks.](../../../docs/paired-levels.svg)

**This is a test of how we rank medicines.** We checked two levels in A549 lung cancer cells. The goal was to use measurements in other cell types to predict which medicines would consistently move gene activity away from a pattern seen in disease. The cells cannot tell us whether a drug helps with breathing or lung function.

## How we found more comparisons

| Step | Medicines gained | Running total |
|---|---:|---:|
| Earlier pairs within the estimated blood range | — | 45 |
| Select the levels within that range first | 50 | 95 |
| Include medicines missing an older model prediction | 13 | 108 |

For glipizide, the old pair went up to 0.769 µM. The blood estimate was 0.034 µM. We found two lower levels, 0.0095 and 0.0285 µM, with enough repeats. The gene signal still fell short.

We checked all the observed levels before choosing a pair. Both had to fit under the lower estimate of the peak amount of unbound drug in blood. We picked the highest two qualifying levels at least twofold apart, using what was measured without looking at the effect. The two levels needed repeats at 24 hours in the target and in at least three other cell types. The concentration in the lab can differ from the free amount at the site of disease.

The missing piece for 141 medicines is a repeated pair within the blood estimate, or a reliable estimate to compare with. We still need evidence of better airway function in people with smoking damage.

## Did ParticleGAN make better choices?

Eighteen medicines moved in the right direction on every reading. None reached the required size of change. Neither ParticleGAN run beat the simple model reliably. Growth measurements were missing or inadequate for 75, including 15 where a single favorable reading had been counted at both levels.

Each method chose ten from the same 108 medicines in 98 chemical families. A repeat required both readings at **each** of two levels to clear the gene target. Getting the direction right only requires the change to have the desired sign. A higher rank correlation means a closer match to the order in the hidden data. One would be a perfect match.

| Rule | Right direction on all four | Repeat signals | Growth warnings in ten | Rank correlation |
|---|---:|---:|---:|---:|
| Middle result across cell types | 4 | 0 | 3 | 0.16 |
| Average | 5 | 0 | 2 | 0.19 |
| Regression on measured data | 3 | 0 | 0 | 0.21 |
| Regression on all inputs | 2 | 0 | 0 | 0.21 |
| ParticleGAN, first run | 5 | 0 | 1 | 0.23 |
| ParticleGAN, second run | 5 | 0 | 1 | 0.19 |

Against regression using the same inputs, the change in rank correlation for ParticleGAN was 0.012 (95% range −0.107 to 0.129) on the first run and −0.023 (−0.210 to 0.168) on the second. Neither comparison rules out losing ground. A missing growth reading is never a clear result.

We trained on 256 different compounds with no listed chemical family in training. ParticleGAN proposed combinations of 16 inputs describing the responses of other cell types, the generated disease pattern and the two levels. [Both searches](search.csv) ran for 1,200 steps. We retained the same donor data, direct comparisons and concentrations across rules. In ten cases we could exclude projects shared with the target and still use three other cell types. The middle result across those cells got the direction right eight times.

## Did that close any of the original 359 gaps?

**No.** All 108 already had an answer under the original rule. The earlier screening test and this comparison have different requirements for repeated measurements and other cell types. The number we can compare across cell types is not a count of newly qualified treatments.

* Without the blood restriction we went from 221 to 251 medicines by dropping the need for an old prediction. Of the 30 additions, 17 had been missing in the original treatment search. None of the additions repeated the gene signal.
* Of the 359 originally incomplete comparisons, 218 lacked a common pair with repeats up to 1.25 µM. 141 had a pair. For 107 the pair exceeded the estimate and for 34 we lacked a usable limit.
* 6 of the gaps could change the [comparison between older lists](https://difflabai.github.io/copd-perturb-gan/searches/#differences). This work settles none of them. Measurements at the wrong levels cannot supply a missing test.

[Every medicine](all_drugs.csv) · [Observed results](outcomes.csv) · [All 44 methods](results.csv) · [Uncertainty](intervals.csv) · [Shared picks](overlap.csv) · [Design](PLAN.md) · [Reproduce](REPLAY.md) · [Earlier comparison](../matched_cells/README.md)
