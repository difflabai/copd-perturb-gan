# Does fitting one model per drug improve selection in COPD airway cells?

**Keep all three drugs in the next donor experiment.** Training one network per drug corrected the old model's near-identical forecasts, and it recovered ivacaftor's response in D5. It chose the strongest current increase in only one of four held-out donors. In D4 it picked a drug that reduced current by 5.51 µA/cm². In D7 it chose a gain of 0.87 when GLPG1837 produced 12.03. The nearest donor by vehicle current made the same four first choices. [Frozen forecasts](forecasts.csv) · [Scores and simple baselines](scores.csv)

![Measured drug effects and held-out predictions from shared and separate ParticleGANs in four COPD donors](drug_forecasts.png)

| Donor | Separate models' first choice | Measured change | Best measured change | Fraction retained |
| --- | --- | ---: | ---: | ---: |
| D4 | GLPG1837 | −5.51 | +1.86 | Below vehicle |
| D5 | Ivacaftor | +4.54 | +4.54 | 100% |
| D6 | Ivacaftor | +0.01 | +0.57 | 2% |
| D7 | Ivacaftor | +0.87 | +12.03 | 7% |

The units are µA/cm². The mean loss relative to the best measured drug rose from 1.22 for the shared model to 4.77 with separate models. Mean absolute error across the twelve drug responses rose from 8.94 to 9.35. Across each donor's three compounds, the new predictions spanned 0.54–10.84, compared with 0.002–0.004 for the shared model. The separate model's highest two drugs retained the measured best in three donors, but in D4 both of its choices reduced current. Its single choices missed two of the three donors with a measured increase of at least 1. The one-assay rule failed its gate. [Donor choices](donor_choices.csv) · [Rankings for both seeds and their average](ranking_by_seed.csv)

## What this test changes

The shared network on ALZ skipped a deliberately imposed two-standard-deviation outcome difference that separate networks recovered. Here each drug had its own model for the three other COPD donors, with the shared training-fold scaling and the original vehicle-matched readout. Each held-out donor supplied only their measured vehicle current to the forecast. All three returned drug responses had been reported in the parent analysis. Four donors and twelve drug measurements bound what a better fit can establish about the next donor. The model settings were copied from ALZ and verified against the current PyPI ParticleGAN 0.16.2 wheel. The experiment added 48 full fits. [ALZ positive and sham controls](https://github.com/difflabai/alz-perturb-gan/pull/142) · [Prespecified decision](PROTOCOL.md) · [Parent source study and clinical trials](../README.md)

Each separate drug model saw only three training donors. Giving it 3,000 updates per drug used three times as many total updates as the shared model. At 750 per drug (2,250 total), it also found the best drug once. At 3,000 the two seeds separately picked one or two best drugs. All 24 matched setting pairs produced identical saved states and draws. Testing ivacaftor and icenticaftor separately would have captured 89–100% of the best response in this original panel. That pair was identified from these four donors, so it still needs a new panel with all three drugs as comparators. Acute current supplies no measurement of sustained mucus transport or breathing. [Observed two-drug coverage](../observed_panels.csv) · [Donor influence](donor_influence.csv)

A separate research group measured ciliary beat frequency and mucus viscosity in smoke-exposed epithelial cells from COPD donors. Both improved with nesolicaftor, a different CFTR modulator. Those two functional measurements can test whether an acute current change from one of the three drugs here persists as a mucus-related benefit. [Independent COPD airway study](https://pubmed.ncbi.nlm.nih.gov/40095970/)

## Replay

Run from the parent directory in its pinned training environment. Without the optional write flag, fitting and scoring verify the saved outputs. The original shared fits and their scores can also be replayed using the parent commands. [Training and public sources](../README.md)

```bash
for donor in D4 D5 D6 D7; do
  for drug in ivacaftor GLPG1837 icenticaftor; do
    for setting in primary challenger; do
      for seed in 22 251; do
        python -B fit.py "$donor" "$setting" "$seed" --arm "$drug"
      done
    done
  done
done
python -B forecast.py --separate
python -B score.py --separate
python -B separate/compare.py
python -B separate/figure.py
```
