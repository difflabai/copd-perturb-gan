# Will a different cell profile improve the next five experiments?

**Keep the functional airway comparison. Drop this way of ranking untested drugs.** The primary model chose no growth hits among five. It missed all 11 parents with a high reading at either level. [Quercetin](../basal/function/README.md) has a separately measured barrier result. Growth alone would not establish useful barrier function, clearance or recovery.

[Three-screen figure and interpretation](share.md) · [Predefined rules](PROTOCOL.md) · [Locked predictions](https://github.com/difflabai/copd-perturb-gan/commit/d0f0c2c) · [Replay](REPLAY.md)

## Where the ranking failed

The primary rule averaged two measures of similarity. One used chemical structure. The other used the change in Google CellGemma’s representation of each drug when the reference cell profile was replaced by the COPD profile from separate ParticleGAN fits. The inputs came from untreated [basal cells](../basal/README.md). A model fitted to other chemical families predicted four-day growth at 0.5 and 5 µM. A slot required Z above 1.96 at the chosen level in the [airway study](../airway/README.md).

| Primary pick, in order | Chosen µM | Observed Z |
|---|---:|---:|
| Indirubin | 0.5 | −0.76 |
| Hypericin | 5 | −0.26 |
| LY 294002 | 0.5 | −0.44 |
| AG-825 | 0.5 | −0.43 |
| SB-202190 | 5 | 0.09 |

None dropped below −1.96. The first parent with a hit at either concentration came ninth, indirubin-3′-monooxime. The model selected 0.5 µM, where Z was −0.09, instead of 5 µM, where Z was 2.48. **PD-98059 at 0.5 µM**, Z 2.90, came tenth and was the first success at a chosen concentration. Three chemical neighbors and a secondary ranking using only the separate-model difference each found that same result within five choices. The earlier CellGemma response score on the measured disease contrast found PP1 at 5 µM. Genistein and quercetin ranked 33rd and 46th under the primary rule. These are observations on growth in cells.

## Does the profile matter?

The separate fits changed 84 of the 1,000 source gene names on the reference list, compared with 85 for the measured shift and one for the joint ParticleGAN model. All 115 [profiles changed between doses](dose.csv). The two ParticleGAN variants with chemistry chose the same five interventions, despite the differences in [input ranks](GENES.md).

* We held out **77 chemical families** among 115 parents. Average precision for ranking parents with a hit at either exposure was 0.198. The difference versus chemical structure was +0.080 with a 95% family interval of −0.025 to +0.206. Against chemical neighbors it was −0.021 [−0.179, +0.101]. The intervals condition on these predictions.
* With 25%, 50% and all eligible training families, mean absolute error in the higher Z fell from 0.673 to 0.656 to 0.643. The training mean alone scored 0.637 on the full data. Dropping the nearest structure left zero full-data hits. Among the 87 parents with qualifying [measured RNA](../lincs/README.md), the primary again found zero. RNA plus chemistry found one.
* We calculated a [chance reference](chance.csv) after scoring. Five different parents sampled uniformly, each assigned a fair choice of the two levels, have a 72.8% chance of zero hits. Zero alone is weak evidence. There is no demonstrated gain to justify buying experiments on this basis.

[All rankings](predictions.csv) · [Measured responses](observed.csv) · [Selected levels](slots.csv) · [Performance](performance.csv) · [Family intervals](intervals.csv) · [Training size](learning.csv) · [RNA overlap](matched.csv) · [Decision checks](decision.csv)
