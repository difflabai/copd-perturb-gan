# Home oxygen in severe, moderate resting and nocturnal hypoxaemia

In the Polish trial, 38/68 participants assigned to long-term oxygen and 32/67 controls died during follow-up. These were people with advanced airflow limitation and moderate resting hypoxaemia (PaO₂ 56–65 mmHg). Participants reported they had stopped smoking at prescription. The mean observation periods were 42.8 and 38.9 months, respectively. The crude difference was 81 more deaths per 1,000 (95% interval 85 fewer to 242 more). The trial’s survival analysis found no detectable advantage. The oxygen arm began with lower mean PaO₂ (59.5 versus 61.3 mmHg). The difference in crude death proportions cannot establish harm or a common five-year effect. [Górecka et al., Table 1 and survival analysis](https://thorax.bmj.com/content/52/8/674) · [Trial abstract](https://pubmed.ncbi.nlm.nih.gov/9337824/)

This adds a study confined to moderate resting hypoxaemia to LOTT’s broader population with moderate resting or exertional desaturation. Isolated nocturnal desaturation is another decision. In INOX, 48/123 participants receiving nocturnal oxygen and 50/119 receiving sham air died or met criteria for long-term oxygen by three years (difference −3.0 percentage points, 95% CI −15.1 to 9.1). Recruitment stopped early. The composite is broader than mortality. The trials leave uncertainty about smaller effects while giving no basis to extend the large MRC survival estimate to either group. [LOTT](https://pmc.ncbi.nlm.nih.gov/articles/PMC5216457/) · [INOX](https://pubmed.ncbi.nlm.nih.gov/32937046/)

## What the model learned from the source arms

In all four replays, changing the treatment label changed the continuous generator output, but zero of 4,096 paired draws crossed the event threshold in either direction. The old binary result therefore reflects loss of arm information at the threshold. The new model learned the distribution of event fractions among 16 people sampled from one source arm. The expected fraction equals that arm's original event proportion. The 4,096 training quantiles encode the published counts and add no participants. [Design](PROTOCOL.md) · [Source counts](../source.csv) · [Source contrasts for every seed](source_fidelity.csv)

The grouped model recovered 42–49% of the source difference across the two primary seeds, below the 50% floor in both. It came closer than the simple baselines in LOTT. In the Polish study, its prediction of 399 deaths per 1,000 oxygen recipients was well below the observed 559. The equal-risk forecast was closer. The primary did not pass the combined source and external criteria. An observed event count and a model's arithmetic error in one trial cannot establish comparative clinical effectiveness. [All forecasts, including the challenger](external_scores.csv) · [Observed arm differences and intervals](trial_effects.csv)

## Calibration to each external control arm

All figures are events per 1,000 intervention participants during the respective study follow-up. The observed intervention rates were 179.3 in LOTT and 558.8 in Gorecka. Each prediction uses that trial's measured control proportion. Errors are absolute. The primary and challenger results use their two original ALZ seeds. [Initial external population](../external.csv) · [Additional trial](second_trial.csv)

| Method | LOTT forecast | Absolute error | Gorecka forecast | Absolute error |
| --- | ---: | ---: | ---: | ---: |
| Equal risks | 197.3 | 17.9 | 477.6 | 81.2 |
| Source counts | 133.9 | 45.5 | 324.1 | 234.7 |
| Half the source log risk ratio | 162.5 | 16.8 | 393.4 | 165.4 |
| ParticleGAN, binary threshold | 197.3 | 17.9 | 477.6 | 81.2 |
| ParticleGAN, binary continuous mean | 192.3 | 13.0 | 465.6 | 93.2 |
| ParticleGAN, grouped mean | 165.0 | 14.4 | 399.4 | 159.4 |

## Reproduction

Use the environment documented in the [original comparison](../README.md#reproduce-the-result). Each fit checks the latest published wheel, replays the original hard counts and verifies both the paired binary diagnostics and group-fraction fit. The scoring command reads the external arms only after fitting. The additional comparison was selected from published literature. [Formulation](../../replication_priorities/inputs/formulation.json)

```sh
for setting in primary challenger; do
  for seed in 22 251; do
    .venv-eligibility/bin/python research/eligibility_transfer/grouped/fit_grouped.py "$setting" "$seed"
  done
done
python3 research/eligibility_transfer/grouped/score_grouped.py
```
