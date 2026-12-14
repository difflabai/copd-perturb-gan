# Would we buy more RNA profiles to pick five airway experiments?

**Keep chemistry as a baseline and measure airway function.** Adding 24-hour drug RNA to chemistry found one growth hit. Three chemical neighbors found a different one. Neither result establishes a functional improvement. [Quercetin](../basal/function/README.md) remains a useful barrier comparison.

[Rule](PROTOCOL.md) · [Which genes were measured](DEPTH.md) · [CellGemma check](CELLGEMMA.md) · [Replay](REPLAY.md)

## What did five slots buy?

We could [match](links.csv) 87 of 115 parents in the [original airway screen](../airway/README.md) on exact structure with qualifying signatures. Of these, nine had a four-day growth signal above Z = 1.96 at one or both levels. A slot counted only at the chosen level. Holding out entire chemical families left 55 groups. Several compounds in a family can share training data. Separate assays, cells and concentrations cannot be counted as new donors.

* **Chemistry plus measured RNA** ranked kenpaullone first at 0.5 µM. Growth Z was 3.89. GW 5074, AGK2, roscovitine and SB-202190 missed. None of the five showed suppression below −1.96. Quercetin ranked 65th and genistein 73rd.
* **Three chemical neighbors** selected PD-98059 at 0.5 µM (Z = 2.90). **CellGemma with the direct reference** selected PP1 at 5 µM (Z = 2.58). Both had one hit in five.
* Adding the joint ParticleGAN direction moved kenpaullone to eighth and left no hits in five. Adding the separate fits kept it first. Just 30 of 978 landmark genes enter these directions. Expanding to 287 overlapping genes including inferred values recovered one hit with the joint direction.

| Ranking | Growth hits in five | Unresolved slots | Average precision |
| --- | ---: | ---: | ---: |
| Training mean | 0 | 0 | 0.061 |
| Three chemical neighbors | 1 | 0 | 0.315 |
| Three RNA neighbors | 0 | 0 | 0.144 |
| Chemical structure | 0 | 0 | 0.139 |
| Measured RNA | 1 | 0 | 0.223 |
| Chemistry plus measured RNA | 1 | 0 | 0.242 |
| Cell-line count and agreement | 0 | 0 | 0.071 |
| Mixture plus measured contrast | 1 | 0 | 0.230 |
| Mixture plus joint ParticleGAN | 0 | 0 | 0.142 |
| Mixture plus separate ParticleGAN fits | 1 | 0 | 0.231 |
| CellGemma response similarity | 0 | 0 | 0.108 |
| Chemistry plus CellGemma similarity | 0 | 0 | 0.123 |
| Chemistry plus both RNA sources | 1 | 0 | 0.160 |
| CellGemma projection on direct contrast | 1 | 0 | 0.151 |
| CellGemma projection on ParticleGAN contrast | 0 | 0 | 0.095 |

Average precision measures the ranking of drugs with a signal at either level. Slot counts also test the concentration choice. Against the three-neighbor and chemical kernel rules the mixed model's paired 95% intervals for the average precision difference were −0.450 to +0.420 and −0.098 to +0.447. The difference from a coverage-only control was favorable (+0.021 to +0.515). We required improvement over all three, alongside two successful families. The mixture found one hit with 36 compounds tested near both levels and also one after dropping the closest training parent. Its average precision rose from 0.150 to 0.179 to 0.242 using one quarter, one half and all eligible training groups.

## Did Google's drug responses match the measured ones?

The [archive](generated_qc.csv) contains 2,070 drug predictions and 270 blank controls. Of the drug predictions, 2,068 reached the 320-token limit. Each emphysema input had a median of 12 nonzero responses on the 962 available landmark genes per drug draw. We replayed the 2,340 original draws and verified their projections. A zero in a short output cannot distinguish an unchanged gene from a gene the model never listed.

The [measured data](signatures.csv) available to the 87 parents came from 1 to 103 cell lines per parent and level, median 11. Just four of 174 profiles had any exact concentration. Forty-four parents used the same measurements at both levels. The cells and exposures differ from the simulated study, and some inputs may have been seen in pretraining.

An individual predicted response ranked the correct drug first **once in 174 comparisons**. Against drugs in other families the correct match won 53.2% of pairs (95% interval 48.5–58.2%). A mean prediction from other families scored 50.0%. For the 43 parents whose empirical data actually changed, the model correctly assigned the two concentrations in 26 cases (60.5%, interval 45.5–77.1%). The data are compatible with chance. [Identity and dose results](retrieval.csv) · [Per compound](identities.csv)

## How to check the comparison

The [LINCS signatures](signatures.csv) are processed 24-hour expression profiles from other cell lines. The mixture weights structure and RNA equally. [Condition matches](selected_levels.csv.gz) · [Coverage](summary.csv) · [Gene overlaps](axes.csv)

[Five-slot lists](https://github.com/difflabai/copd-perturb-gan/blob/0bcecf7/research/rounds/2026-12-12-lincs/picks.json) were frozen before comparing the new rankings. These are retrospective experiments on known outcomes. Intervals condition on the fitted rankings and resample chemical families 10,000 times. The counts use five slots per rule, including any unresolved slots. The [previous image comparison](../morphology/README.md) covers different subsets.

[Predictions](predictions.csv) · [Slot results](slots.csv) · [All variants](performance.csv) · [Intervals](intervals.csv) · [Errors](errors.csv) · [Learning curves](learning.csv) · [Family omissions](omitted.csv) · [Replay](REPLAY.md)
