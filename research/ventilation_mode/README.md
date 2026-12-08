# Can walking improvement stand in for a blood gas measurement after a ventilation switch?

**Thirteen of 16 people walked at least 30 metres farther after switching to mechanical pursed-lips ventilation. Three of those 13 also had a morning capillary CO₂ rise of at least 5 mmHg.** Those three gained 70, 90 and 115 metres. Their walk-test oxygen flow was unchanged. This supports collecting both measurements in a controlled comparison of ventilation modes. The baseline model performed too poorly to select whom to switch or whose gas measurement to skip. [Participant measurements](paired.csv) · [Investigators’ workbook](https://doi.org/10.1371/journal.pone.0238619.s001)

![Walking distance and morning CO₂ changes in 16 people, with three people above both the 30-metre and 5-mmHg thresholds](walking_and_co2.png)

The single-centre series included 16 people with GOLD III–IV COPD, chronic hypercapnic respiratory failure, and breathlessness when taking off their established ventilation mask. They were retested after 3–7 days on the new mode. The median six-minute walk went from 200 to 270 m. The median **within-person** gain was 60 m. Median inspiratory pressure also changed, from 19.5 to 13.75 mbar. The series selected people with complete measurements and lacked a group continuing usual ventilation. Repeat walking, pressure changes and other aspects of care could contribute. Individual smoking and cessation histories were unavailable. [Original study and selection criteria](https://doi.org/10.1371/journal.pone.0238619) · [Corrected figures](https://doi.org/10.1371/journal.pone.0247693)

Ten of 16 met the combined research endpoint of gaining ≥30 m with a CO₂ rise <5 mmHg (63%, Wilson 95% interval 39–82%). The 5 mmHg cutoff is illustrative. At a 3 mmHg cutoff, four walking responders had a rise and nine met the combined endpoint. At 10 mmHg, none had a rise that large. Only four participants provided paired COPD Assessment Test scores. All four improved by at least two points, including one of the three with a CO₂ rise ≥5 mmHg. Fifteen of the 16 walked with unchanged oxygen flow, and one used less. This short series cannot estimate sustained relief, adverse-event rates or the effect of switching. [Thresholds and overlaps](outcomes.csv) · [Paired outcomes and oxygen flows](paired.csv)

## How well did individual forecasts work?

Each of four folds trained on 12 people. For the other four it used only the preceding walk, capillary CO₂ and inspiratory pressure. Sixteen ParticleGAN fits used release 0.16.2 and the byte-identical ALZ Unified v17 formulation. Each seed generated 4,096 profiles per checkpoint. The mechanism and the authors’ group findings were known in advance. We pushed the decision rule and then the individual probabilities before scoring them. These are retrospective, within-centre estimates. [Protocol](PROTOCOL.md) · [Frozen forecasts and weights](https://github.com/difflabai/copd-perturb-gan/commit/71b6ac5baf63b60f7b6521088de024d6c5cfdf91) · [Formulation](../replication_priorities/inputs/formulation.json)

| Forecast rule | Combined outcome probability error (Brier) | Mean absolute walking error, m | Mean absolute CO₂ error, mmHg |
| --- | ---: | ---: | ---: |
| Observed changes in the 12 training participants | 0.295 | 46.3 | 4.27 |
| Ridge regression with paired training residuals | 0.327 | 48.8 | 4.28 |
| Four nearest training participants | 0.488 | 48.3 | 5.19 |
| Assume no change | 0.625 | 70.6 | 3.98 |
| ParticleGAN, prespecified final checkpoint | 0.847 | 59.1 | 6.00 |

Lower errors are better. The final model assigned a combined-success probability of 1 to **all six people who missed the endpoint**. Only two of the ten observed successes received a probability ≥0.5. ParticleGAN's joint Brier error exceeded the training-frequency baseline by 0.552 (paired bootstrap 95% interval 0.394–0.691, conditional on these fits). At 750 and 1,500 updates its errors were 0.375 and 0.472. The evidence rules out using this fitted decision rule in these records. It leaves the treatment comparison open. [All scores](scores.csv) · [Paired differences](paired_scores.csv)

## What was observed elsewhere?

A prospective study at the same centre tested the new mode for one night in ten symptomatic patients after a night on established ventilation, in a fixed order. Mean morning Borg breathlessness fell from 7.2 to 5.6. Mean walking distance rose from 114.9 to 129.8 m, and mean CO₂ changed from 47.2 to 47.4 mmHg. Those means cannot validate our individual predictions. A separate randomized study comparing the two modes is listed as suspended for lack of devices, with no results posted. A controlled comparison measuring morning breathlessness, walk distance, capillary CO₂ and longer-term tolerability in the same people would address the treatment decision. [Prospective study, Table 5](https://doi.org/10.1186/s12931-022-01924-y) · [Randomized study record](https://clinicaltrials.gov/study/NCT03299764)

## Reproduce

Install [the requirements](requirements.txt) and run from this directory. The reader verifies the workbook checksum. Each command compares its output with the committed file by default. The fit checks the current PyPI release, the installed Python sources against its wheel, and the canonical ALZ formulation hash.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
cache_dir=/tmp/copd-ventilation-mode
python -B fit_mode.py "$cache_dir" --jobs 4
python -B predict.py "$cache_dir"
python -B evaluate.py "$cache_dir"
python -B predict.py "$cache_dir" --replay
python -B figure.py
```

A second download from PLOS matched the workbook checksum. Refitting from that copy reproduced every stored array in all 16 archives. Restoring each generator reproduced its saved final draws. With fresh noise, the mean absolute shift in the final combined probability was 0.00073. All eight primary/challenger archive pairs matched at the same fold and seed. [Fresh individual forecasts](fresh.csv) · [Archived weights](weights)
