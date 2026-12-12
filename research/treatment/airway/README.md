# Three neighbors of luteolin led to two growth hits and a barrier comparator

**The chemical rankings matched or beat both original RNA rankings on this panel.** The first three picks by similarity to prior growth hits were apigenin, quercetin and genistein, all closest to luteolin. Apigenin and genistein cleared the four-day airway growth threshold at 5 µM. Quercetin did not, yet a separate study found better barrier resistance and more ciliated cells in COPD donor cultures at 1 µM. This makes quercetin a useful functional comparator. Lung repair and relief of breathlessness remain untested by this screen. [Primary screen](https://pmc.ncbi.nlm.nih.gov/articles/PMC12045047/) · [Quercetin study](https://pubmed.ncbi.nlm.nih.gov/38468259/)

## Five slots per method

We [pushed the compound and concentration lists](https://github.com/difflabai/copd-perturb-gan/commit/52c3d52c87128ac9e7723711c1ad9cc8fd304b97) before scoring the second library. Each method chose one concentration for each of five compounds. These are the mean Z scores reported in [Table S2](https://pmc-oa-opendata.s3.amazonaws.com/PMC12045047.1/joces-138-263487-TableS2.xlsx). The endpoint is a luminescence measure from one donor, also present in the first library. Every listed hit exceeded +1.96. None of the five lists included a value below −1.96 at the selected concentration.

| Rule | Hits | Hits at chosen concentration, all 5 µM | Chose 0.5 µM | Chose the better of two concentrations | Hits at opposite concentration |
| --- | ---: | --- | ---: | ---: | ---: |
| Nearest to a prior growth hit | 2/5 | Apigenin +3.23, genistein +2.14 | 0 | 4/5 | 0 |
| Kernel ridge on 691 earlier drugs | 2/5 | Resveratrol +3.39, AG 1295 +2.10 | 0 | 1/5 | 1 |
| CellGemma with measured lung contrasts | 1/5 | PP1 +2.58 | 4 | 3/5 | 0 |
| CellGemma with saved v17 | 1/5 | Resveratrol +3.39 | 4 | 2/5 | 0 |
| CellGemma with refitted v17, secondary | 0/5 | None | 5 | 1/5 | 1 |

The earlier 15-drug comparison was retrospective. It did not predict a ranking advantage here. All four primary paired tests gave Holm-adjusted one-sided probabilities of 1. The uniform probability of at least two hits in five picks at 5 µM was 4.84% for this panel. That descriptive reference gives no evidence that one chemical method beats the other. There were no ties at fifth place. The structure rules always chose 5 µM by design.

- Of 159 names, 115 met the [identity and overlap rules](INPUTS.md). All 230 eligible measurements were present. At 0.5 µM, five increased and two suppressed the growth readout. At 5 µM, nine increased it and none suppressed it. The suppressive readings were for rapamycin and triciribine. AG 1295, AG-1296 and PD-98059 cleared the cutoff at both concentrations. Two concentrations in one donor are not two replications.
- Excluding four eligible names that could have been known during setup left 111. The five hit counts in the same order were 2, 1, 1, 1 and 0. The ridge method lost AG 1295. The refitted model chose triacetylresveratrol at 0.5 µM (Z +1.28), missing the 5 µM hit (Z +4.60).
- The authors' [Figure 2A](https://pmc-oa-opendata.s3.amazonaws.com/PMC12045047.1/joces-138-263487-g2.jpg) reports a three-donor concentration response for apigenin, genistein, resveratrol and AG 1295 among other selected compounds. PP1 is absent from that panel. These published follow-ups informed the project. They cannot establish an unbiased replication rate or a concentration-specific effect in independent COPD donors.
- Of 2,070 active and 270 blank outputs, 2,068 active and all 270 blanks hit 320 tokens. The median active response included 155 distinct recognized genes. Median rank correlations across repeated RNA scores ranged from 0.63 to 0.74. Against measured growth, all RNA correlations were between −0.16 and +0.10. The structure rules ranged from +0.16 to +0.27. Repeating a score was easier than predicting which cells would grow.

## Which experiments could change a decision?

Keep the 1 µM quercetin condition as the comparator for epithelial function. Compare the growth signals for apigenin, genistein, resveratrol and luteolin with vehicle and that comparator under a common injury and recovery endpoint. The selected 5 µM culture concentrations do not establish achievable unbound airway exposure. Require a functional gain without impaired cilia, loss of viable cells or an unacceptable effect on differentiation. Any candidate still needs route-specific exposure, tolerability and patient outcomes before a treatment claim.

[Design](PROTOCOL.md) · [Statistical rules](ANALYSIS.md) · [Every choice](choices.csv) · [Both doses](complete.csv) · [Full rankings](results.csv) · [Coverage](coverage.csv) · [Hit counts and chance references](performance.csv) · [Paired comparisons and intervals](paired.csv) · [Correlations](correlations.csv) · [Seed agreement](repeatability.csv)

## Replay

Use [the pinned environment and model files](../README.md), the [registered workbook](INPUTS.md) and the checked-in [raw responses](draws/). The outcome loader ignores 681 entirely blank worksheet rows, retaining both concentrations for all 159 names. No cutoff, choice or tie break changed during scoring.

```sh
python -B prior.py /path/to/TableS2.xlsx
python -B rank.py
python -B test_metrics.py
python -B evaluate.py /path/to/TableS2.xlsx
```

The first two commands can run without any ENZO measurements. To generate the predictions again, run `python -B screen.py --device cuda:0` with an empty draws directory in a separate checkout. GPU and library differences can affect stochastic generation. Use the original files to check the exact selections.
