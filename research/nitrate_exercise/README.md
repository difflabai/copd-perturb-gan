# Can dietary nitrate help people with COPD exercise longer?

Fourteen of the 21 people who completed the blinded crossover used less oxygen on nitrate at the same point in a constant-work cycling test. Only four of those 14 also cycled more than one minute longer. Three of the other seven reached that endurance threshold. The average endurance difference after accounting for randomized treatment order was −0.06 minutes (95% CI −2.06 to +1.95). A lower oxygen cost alone gives little guidance about who can keep going longer. [Curtis et al. trial](https://doi.org/10.1371/journal.pone.0144504) · [Authors’ paired data](https://doi.org/10.1371/journal.pone.0144504.s002)

## What happened during the cycling tests?

Twenty-five people enrolled and 21 completed both conditions. They averaged 40.3 pack-years of smoking, and two were current smokers. Everyone cycled at the same personal workload on both visits. The study excluded people with hypotension and people using long-term oxygen. Diastolic blood pressure fell an additional 5.5 mmHg on average after nitrate compared with placebo. The only adverse effect the authors recorded was red urine. One visit per treatment and the four missing pairs limit conclusions about repeatable individual benefit and tolerability. [Trial and eligibility](https://doi.org/10.1371/journal.pone.0144504)

| Observed nitrate minus placebo cycling time | Result |
| --- | ---: |
| Any gain | 10 of 21 |
| Gain over one minute | 7 of 21 |
| Gain over 101 seconds | 7 of 21 |
| Gain over 33% of individual placebo time | 5 of 21 |
| Loss over one minute | 4 of 21 |
| Median within-person difference | −0.04 min |

Using a stricter oxygen-cost decrease of at least 1 mL/kg/min, two of seven people with that decrease cycled over one minute longer. The average paired cycling difference was +1.92 minutes in the ten people who received placebo first and −2.03 minutes in the 11 who received nitrate first. The second visit averaged 1.98 minutes longer after balancing the sequences (95% CI −0.03 to +3.99). Chance, day-to-day symptoms, familiarity and carryover can each affect these estimates. [Threshold rationale and analysis protocol](PROTOCOL.md) · [Complete outcomes](results.json)

## Could a pretreatment measurement identify who gained over a minute?

Each forecast used baseline oxygen saturation at peak exercise in a separate incremental test. Training on one randomized sequence and testing on the other put every person in the held-out set once. Only two people had peak saturation below 90%. The training medians of 94.1% and 94.9% defined relative strata for the model. Brier error measures the squared error of response probabilities (lower is better). The decision rule offered nitrate at a predicted probability of at least 50%. The last column averages the observed time differences of those selected across all 21 completers, counting zero for everyone else. It describes a retrospective decision scenario.

| Forecast or choice | Brier error | People offered nitrate | People offered nitrate who gained >1 min | Minutes gained per completer |
| --- | ---: | ---: | ---: | ---: |
| Training response rate | 0.291 | 11 | 2 | −1.07 |
| Training response rate by saturation stratum | 0.311 | 8 | 2 | −1.02 |
| Logistic regression on continuous saturation | 0.270 | 8 | 2 | −1.02 |
| ALZ primary ParticleGAN | 0.317 | 8 | 2 | −1.02 |
| ALZ challenger ParticleGAN | 0.324 | 8 | 2 | −1.02 |
| Nitrate for everyone | — | 21 | 7 | −0.15 |
| Placebo for everyone | — | 0 | 0 | 0.00 |

The primary model missed all five gains over one minute when testing on the placebo-first sequence and found two of two on the nitrate-first sequence, where it selected eight people. It failed both requirements for advancing a selection rule. The uniform-nitrate value weights each completer equally. The clinical estimate above weights each sequence equally to account for a possible period effect. [Decision criteria](PROTOCOL.md) · [Scores for each order](results.json)

## Where the walking evidence points

| Separate randomized study | Functional result and limitation |
| --- | --- |
| ON-EPIC, nitrate alongside eight weeks of pulmonary rehabilitation | Among 122 of 165 randomized participants with primary outcome measurements, nitrate improved incremental shuttle walk distance by an estimated 30 m over placebo (95% CI 10 to 40). Among 65 with paired activity monitoring, median changes were +348 and −329 steps/day, respectively. The trial found no clear between-group improvement in reported breathlessness. [Trial](https://pubmed.ncbi.nlm.nih.gov/32376732/) · [Activity results, page 6](https://thorax.bmj.com/content/thoraxjnl/75/7/547.full.pdf#page=6) |
| EDEN-OX, participants already using long-term oxygen | All 20 walked longer on nitrate during an endurance shuttle test using their prescribed oxygen. The estimated treatment difference was +62 seconds (95% CI 33 to 106). Both eligibility and the exercise test differed from the cycling trial, so the comparison cannot establish a baseline saturation threshold. [Trial](https://pubmed.ncbi.nlm.nih.gov/34853156/) |
| ON-BC, 12 weeks in stable COPD with home systolic pressure ≥130 mmHg | The primary blood-pressure difference was −4.5 mmHg (95% CI −5.9 to −3.0). Forty-four of 81 randomized participants took the secondary walk test, with an estimated six-minute walk distance difference of +30 m (95% CI 15.7 to 44.2). [Trial](https://pubmed.ncbi.nlm.nih.gov/38123239/) |
| Friis et al., separate six-day crossover | Fifteen people completed both six-minute walk tests, averaging 515 m on nitrate and 520 m on placebo. The study also found no clear difference in measured daily activity. [Trial](https://pubmed.ncbi.nlm.nih.gov/28670117/) |

The most informative next treatment test is whether a walking gain during rehabilitation persists in daily life. Measure walking, daily steps, breathlessness and blood-pressure symptoms through follow-up, and account for everyone randomized. The overlap in investigators across the three positive trials adds a reason to seek independent confirmation. The cycling data provide little basis for selecting people by a saturation cutoff.

## Reproduction

From this directory, use Python 3.11 and the shared pinned ALZ training environment. The source and scoring commands fetch the original workbook and verify its SHA-256. Both also accept `--workbook /path/to/nitrate.xls` for a local copy. Each fit checks the installed ParticleGAN source against the published wheel and checks the current PyPI release. Commands below verify the archived data, eight fits and scores.

```sh
python3 -m pip install -r ../replication_priorities/risk_readout/requirements.txt pandas==1.5.3 xlrd==2.0.1 scipy==1.16.0 scikit-learn==1.4.2
python3 -B source.py
for held in placebo_first nitrate_first; do
  for variant in primary challenger; do
    for seed in 22 251; do
      python3 -B fit.py "$held" "$variant" "$seed" || exit 1
    done
  done
done
python3 -B evaluate.py
```
