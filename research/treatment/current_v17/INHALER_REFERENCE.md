# Could the model recognize the inhaler people took?

**No tissue input identified both inhalers reliably.** The ParticleGAN profile passed the first part of our test in **29 of 343** ways of writing the same three medicines. The strongest alternative managed 92. We required at least 275 before considering a new study.

We knew which treatment each group had received. We hid the answer from the prediction code and compared its predictions with measured changes in airway gene activity. We gave each profile exactly the same choices. A useful prediction had to point in the right direction **and** put the right drug first in both studies.

| Tissue given to CellGemma | Both drugs first | Both first and positive | Passed with the original strings alone? |
| --- | ---: | ---: | --- |
| ParticleGAN | 81 | **29** | No |
| Measured COPD | 131 | 36 | No |
| Reference lung | 163 | 66 | Yes |
| Compressed COPD | 118 | 92 | No |

Each row uses the same 343 combinations. The last column includes the [person and gene checks](INHALER_IDENTITY_PLAN.md) on just one of those combinations. The reference lung passed once with the original inputs. None passed the full test after averaging over spellings. A pass here would still be a match to gene activity. It cannot tell us which inhaler prevents more attacks.

## Where did the apparent success go?

* **The same answers rarely survived a change in input.** Of the 29 combinations that gave two positive matches with ParticleGAN, 28 also worked with the compressed profile. Just one worked only with ParticleGAN in that comparison. The compressed profile added 64. The reference and measured profiles each had zero overlap with the 29. [All paired changes](inhaler_reference/paired.csv)
* **Averaging the seven predictions for each molecule failed.** All four methods gave a negative match for fluticasone propionate at six months. With ParticleGAN, budesonide also lost first place at 12 weeks. [Average scores](inhaler_reference/averages.csv) · [Checks on individual people and genes](inhaler_reference/match.csv)
* **The problem starts early.** We compared how much a predicted response changed when we rewrote the same drug or switched to another drug. On a scale where zero means identical direction and one means no correlation, those distances averaged **0.524 vs 0.567** with ParticleGAN. Even the first positive gene probabilities after subtracting the blank gave 0.390 vs 0.396. Changing how we draw the next eight possible genes cannot explain that first change. [Distances](inhaler_reference/spread.csv) · [Separate gene readings](inhaler_reference/splits.csv)

## What did we hold fixed?

We reused [two randomized airway studies](INHALER_MATCH.md), without adding patients. DISARM compared budesonide plus formoterol with formoterol in 16 and 20 people, with equal weight for current and former smokers. GLUCOLD compared fluticasone propionate with placebo at six months in 37 and 16 people. Fluticasone furoate was a third possible answer. We kept all 9,912 shared genes, the named 1 µM inputs and seven equivalent strings per drug. The reference is a lung profile without the COPD change. Each profile has its own blank. We reproduced all five original drug inputs and the blank for each new profile, with two identical runs per prediction.

We also checked the smaller panel, the other budesonide structures and two further comparisons. GLUCOLD at 30 months includes some of the same people. The short healthy crossover involved 11 people. Neither is a third independent COPD test. No version using the original two gene positions reached 80%. These are sensitivity checks on known results. We have no linked patient data to predict an individual response.

[What changed with concentration](INHALER_PLASMA.md) · [Patient outcomes](INHALER_BONE.md) · [Frozen plan](https://github.com/difflabai/copd-perturb-gan/commit/cfea220d56bfdeeb0bdf3c1b026c03b89629a64a) · [Calculations](https://github.com/difflabai/copd-perturb-gan/commit/3dc5a90cbccdbde26d65ad9fb455e32156a7d36f) · [All choices](inhaler_reference/joint.csv) · [Decision table](inhaler_reference/summary.csv)

## Replay

Use [the release environment](RELEASE.md) and the same data directories as in [the first comparison](INHALER_MATCH.md). From this directory, check the stored predictions and results.

```sh
python inhaler_reference_infer.py --check
python inhaler_reference_eval.py --check
python -m unittest -q test_inhaler_reference test_inhaler_identity
```

To repeat inference with the pinned local CellGemma snapshot and ParticleGAN wheel, run `python inhaler_reference_infer.py "$MODEL" --wheel "$WHEEL" --check`. To repeat the calculation from public studies, run `python inhaler_reference_eval.py "$DISARM" "$SOURCES" --check`.
