# Is the ACY-1083 airway effect consistent across donors?

**Yes for the clearest permeability and transport comparisons. Ask for independent replication and measured exposure.** The [published plots](https://doi.org/10.1371/journal.pone.0266310) support a test of whether our [second probe, compound 21](../share.md), also protects primary airway function. They give no basis to assume it will. A direct conversion from cell-line tubulin potency greatly overestimated how much transport ACY-1083 would preserve at the two lower concentrations.

![Mean normalized bead speed was 8.7% with vehicle and 14.9%, 24.5% and 72.7% at increasing ACY-1083 concentrations. A model based on tubulin activity overpredicted the two lower responses.](transport.png)

## What we could measure

Horndahl and colleagues report primary bronchial cells from four people with COPD aged 54 to 66, two women and two men, all with smoking histories. Disease stage, pack-years, current smoking and time since cessation were unavailable for stratification. Different plots can use the same donors. Technical repeats and video fields do not add people.

We knew the paper's conclusions and committed a [plan](https://github.com/difflabai/copd-perturb-gan/commit/bb09aee) before measuring points. We digitized the original PLOS figures, kept each endpoint separate and checked all possible pairings within each comparison. These estimates approximate the authors’ measurements. We could not identify which dots belonged to the same donor. [Tick calibration](calibration.csv) · [Pixel readings](pixels.csv) · [Group summaries](measurements.csv)

| Endpoint at the highest TNF level in its panel | Vehicle | ACY-1083, 10 µM | Favorable difference, with reading limits | Donors favoring treatment across all pairings and reading limits |
| --- | ---: | ---: | ---: | ---: |
| Resistance, Fig. 2A, log scale | 2.52 | 2.77 | +0.25 (+0.09 to +0.43) | 1–4 of 4 |
| Permeability, Fig. 2B, log fluorescence | 4.96 | 4.50 | 0.46 lower (0.29 to 0.73 lower) | 4 of 4 |
| Bead transport, Fig. 6B, % of unchallenged vehicle | 8.7 | 72.7 | +64.0 points (+62.0 to +66.1) | 3 of 3 |

At the estimated marker centers, resistance favored treatment in at least three of four donors. Allowing hidden inner points to lie anywhere within the plotted extremes widened that range. The [replication criterion](decision.csv) required all three mean directions to survive, plus a strict majority for transport and at least one barrier measure. The absolute limits above are **reading and pairing checks**, not population confidence intervals. Even unanimous signs yield a two-sided sign probability of 0.125 with four donors and 0.25 with three. The paper used other tests that incorporate effect magnitude.

Transport was measured during a different challenge level from the highest resistance and permeability comparisons (20 versus 50 ng/mL TNF). At 20, the estimated resistance difference was +0.28 log units and permeability was 0.69 log units lower. The plots represent electrical resistance at day 7, leakage at day 8 per caption, and transport at day 10. The methods summarize both barrier timings as seven days. Simultaneous treatment and challenge assess protection. The data cannot establish recovery from an earlier measured loss.

**Some of the barrier effect also occurs without challenge.** In Fig. 1 the unchallenged leak signal fell from about 9,112 to 6,294 fluorescence units. At zero TNF in Fig. 2B it fell by 0.16 log units. The extra separation at the highest TNF condition was about 0.30 log units (reading limits +0.03 to +0.67). The corresponding additional resistance difference could cross zero. A ratio of plotted logs does not give a fold difference. We retain the published axes and label base-ten conversions as conditional in [all effects](effects.csv).

The smoke-extract panel reports **two donors**, with lower permeability under treatment even at the strongest challenge. The whole-smoke panel uses **one donor** and two technical repeats. Treatment started after the first smoke exposure. Without a pretreatment measurement of damage, an additional unchallenged control cannot establish repair. The two smoke panels use distinct treatments and schedules. We did not pool them with the TNF results.

## What does the tubulin assay predict?

[In a separate cell line](https://doi.org/10.1021/acs.jmedchem.3c01269), the 24-hour ACY-1083 tubulin EC50 was 79.43 nM. Compound 21 measured 63.10 nM. A [post hoc check](SHAPE.md) tested the assumption that the change in transport above vehicle is proportional to a Hill curve with the same nominal potency. We anchored the response at vehicle and 10 µM. For any positive slope, concentrations above the EC50 should deliver at least half of that increase under this model.

| ACY-1083 | Measured mean speed, % of control | Increase as a fraction of the 10 µM increase | Model, unit slope | Highest possible fraction after one omission and pixel shifts |
| --- | ---: | ---: | ---: | ---: |
| 0.1 µM | 14.9 | 9.6% | 56.2% | 24.4% |
| 1 µM | 24.5 | 24.7% | 93.4% | 47.1% |
| 10 µM | 72.7 | 100% by definition | Anchored | — |

At 10 µM individual normalized speeds ranged from 42.3% to 94.6%. The mean closed about **70% of the transport gap** between the challenged vehicle and the unchallenged reference. At the lower two levels at least two of three comparisons favored treatment but the gains were much smaller. [Every model and omission bound](shape.csv)

The observed concentrations were nominal. Protein binding, tissue penetration, duration, cell context, downstream thresholds and additional targets could all change the outcome. The [original pharmacology](../README.md) makes other activities at high concentrations relevant. The failed translation limits the use of the tubulin result to predict bead speed. It cannot identify the mechanism. An independent comparison would need matched engagement in the primary cells, free exposure, preserved ciliated cell viability and transport as well as permeability. No effect on breathlessness, lung function or activity in people was measured.

## Audit and reuse

We used the original TIFFs from [Horndahl et al., PLOS ONE (2022)](https://doi.org/10.1371/journal.pone.0266310), figures 1, 2 and 6, under the article's [CC BY license](https://creativecommons.org/licenses/by/4.0/). The new coordinates, summaries and graph are derived analyses. The potency comparison uses [these ChEMBL records](../paired_assays.csv) under the [data terms](../DATA.md).

* Fig. 6B has 12 isolated dark markers. The script locates each connected component independently of the colored lines. Limits allow two pixels in either direction. All 27 possible choices of one omitted point in each of three groups encompass the unknown identity matches. We also vary all three group means to their respective measurement bounds.
* For the four-donor plots we measured the outer marker limits and entered visual estimates for the two partially overlapping inner positions. The uncertainty calculation lets those two positions move independently to either extreme, plus seven pixels in Fig. 1 and three in Fig. 2. Single and two-donor smoke panels use the reported min–max whiskers. We use coincident estimates for merged caps and allow five pixels each way. All bounds add the largest residual from the axis calibration.
* Reading errors can be systematic. The sensitivity analysis cannot compensate for a mislabeled plot or replace the measurements. A table of aggregate paired changes by endpoint, exposure and challenge from the investigators would resolve the main remaining uncertainty.

Run here with Python 3.11, NumPy, pandas, Pillow, SciPy, Requests and Matplotlib. Set `FIGS` to a local data directory outside git. The script checks source SHA-256 hashes. Replays compare against the saved results. The figure checks exact bytes with Matplotlib 3.10.9 and the original fonts.

```bash
python -B points.py "$FIGS"
python -B contrasts.py
python -B shape.py
python -B plot.py
python -B -m unittest test_function
```
