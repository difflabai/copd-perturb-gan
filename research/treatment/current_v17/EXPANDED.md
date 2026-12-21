# Did filling the gaps find a better COPD lead?

**Our only hit failed when the lab tried a fresh supply.** We can now rank all 691 drugs, up from 438. Matching RNA through a third model moved metolazone from 54th to fourth. All five picks already had measurements. Filling gaps found no new lead.

![Among 691 drugs, the joined ranking put metolazone fourth, chlorothiazide 90th and abacavir 179th.](../../../docs/expanded.svg)

## What would make a drug worth another look?

**Metolazone** was the only drug on our list of five to pass the initial [airway screen](https://doi.org/10.1242/jcs.263487). Growth was unusually high in both donors at 5 µM. The original scores were 2.12 and 3.73 standard deviations above reference. A [fresh supply failed](../second_donor/all_signals.csv). The screening level was about **470 times** the [estimated free peak in blood](../wider_tests/outcomes.csv). Blood levels cannot establish airway exposure. We would set this lead aside.

The other four drugs, propoxycaine, mitotane, etoricoxib and pramoxine, missed the initial threshold. The same metolazone signal made the first five when we used measured tissue and when we compared the genes directly. It fell to sixth when we repeated the full search with stricter compound identification. An extra initial hit on a single list is weak evidence for the method.

Of the eight early signals, four repeated with fresh material. Only **abacavir** and **leflunomide** also had evidence of larger cell clusters. Our combined ranking put them 179th and 419th. The RNA record for abacavir left part of the structure unspecified. We did not match it as the exact molecule. Leflunomide’s [oral product](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=e85c4eed-794c-409b-aed5-3c857b14b1fb) produces little detectable parent drug in blood. Before moving either higher, we would need a functional airway result such as better mucus clearance at a credible active exposure in independent people with smoking-related COPD, alongside a harms review. Growth does not establish repair or easier breathing. [Study and exposure checks](../wider_tests/README.md)

We kept the four-day test at 5 µM. A signal needs both donors above 1.96, and a separate warning marks either below −1.96. These cells cannot tell us who will breathe better after stopping smoking.

## A fair comparison on the same drugs

We counted **8 signals, 683 misses and 0 unresolved** in 691 compounds. Here a signal means higher airway growth in both donors. A separate check flagged 35 compounds. The final column repeats the five-pick test on only the 588 drugs with nearby RNA measurements. All rows use the same outcome and number of picks within each column. A dash means a ranking required the smaller group.

| Ranking | Signals in 5 | Unclear in 5 | Flags in 5 | Signals in 10 | Signals in 5 with RNA |
| --- | ---: | ---: | ---: | ---: | ---: |
| Both scores | 1 | 0 | 0 | 1 | 1 |
| Forward model | 0 | 0 | 0 | 0 | 0 |
| Internal RNA match | 0 | 0 | 1 | 1 | 0 |
| Chemical structure | 0 | 0 | 1 | 0 | 0 |
| Three chemical neighbors | 0 | 0 | 0 | 0 | 0 |
| Both with measured tissue | 1 | 0 | 1 | 1 | 1 |
| Both with compressed tissue | 0 | 0 | 0 | 1 | 0 |
| Forward with direct RNA similarity | 1 | 0 | 1 | 1 | 1 |
| Forward with genes shuffled | 0 | 0 | 1 | 0 | 0 |
| Forward with the direction reversed | 0 | 0 | 0 | 0 | 0 |
| Forward with estimates for everyone | 0 | 0 | 0 | 0 | 0 |
| Earlier tissue combination | — | — | — | — | 0 |

All five picks already had measured RNA and were in the original output list. None of the newly covered drugs passed in our first five. With the [stricter identity filter](../wider_tests/identity.csv), the first signal ranked 6 of 680 compounds. Training with a quarter, half and all available families put the first signal at ranks **27, 29, 4** respectively.

The combined list and forward list shared 0 of five. The difference was 1 signals, with a paired 95% range of 0.025 to 3.859. We held the selections fixed and reweighted whole chemical families together 10,000 times. A single hit can give a positive lower bound because these weights stay positive. That hit failed with fresh material. We required two additional signals even under unfavorable assumptions about unresolved cases, at least the same number of signal families, no extra flags and a positive lower limit against every main alternative. We also required a tie or better with our earlier method on measured drugs. **This method did not qualify.**

## What did we connect?

1. **Forward model.** Google’s [CellGemma](CONTEXT.md) and chemical structure tell us which drugs resemble each other. We used the existing lab prediction, with the drug’s whole chemical family left out of the lab fit. This measures how well we can recover outcomes inside this published study.
2. **Internal RNA match.** The [first reverse search](INVERSE.md) could only name drugs the network already had on its list. Here we compare the patterns it calculates inside the network when it sees drug RNA and when it sees the tissue change we want. We used the three DrugReflector models, their second hidden layer and the difference between a change and its opposite. All 978 gene names were matched after resolving two aliases, [DIPK1A](https://www.ncbi.nlm.nih.gov/gene/388650) and [DMAC2L](https://www.ncbi.nlm.nih.gov/gene/27109). The tissue input covered 804 of these genes. The networks may have encountered these public drug profiles during training.
3. **Combine the ranks.** ParticleGAN 0.19.0 supplies the [generated tissue patterns](INVERSE_PLAN.md). We compared the same generated, measured and compressed tissue inputs on both sides. We averaged the two percentile ranks and used the full chemical identifier to break remaining ties. We repeated this with cell measurements and a simple eight-component compression.

### Could we estimate missing RNA scores?

The real question is whether a forecast helps when a drug has no suitable RNA measurement. We used chemical structure and CellGemma to predict **one similarity score** from drugs in other families. We used actual scores whenever possible. 103 of 691 drugs needed an estimate. The lab outcomes were already measured independently of this calculation. We assigned no invented outcome and did not count extra donors.

We tested this step by hiding existing scores from the same family. Lower absolute error is better. A rank correlation near zero means the estimated order tells us little. The mean varies when a different family is removed. We show only error for the mean.

| Score estimator | Mean absolute error | Rank correlation |
| --- | ---: | ---: |
| Structure and CellGemma | 0.060 | 0.073 |
| Structure alone | 0.059 | 0.157 |
| Training mean | 0.061 | — |

Structure alone estimated these scores more accurately. The four initial signals outside the old model included three with measured RNA and one without.

## Check our work

This is retrospective. We knew past outcomes. We recorded the [plan](https://github.com/difflabai/copd-perturb-gan/commit/fb5e2d534671a37820ed3c109cf0cda629d78e10) and saved the [new ranks and picks](https://github.com/difflabai/copd-perturb-gan/commit/9df1470866d00b64b2b104047e45f7cab1f0d4f5) before joining them to the results.

[Plan](EXPANDED_PLAN.md) · [Coverage](expanded/coverage.csv) · [Prediction quality](expanded/accuracy.csv) · [Each method](expanded/results.csv) · [Paired differences](expanded/paired.csv) · [First ten](expanded/first_ten.csv.gz) · [Every lab signal](expanded/signals.csv.gz) · [Decision](expanded/decision.json)

Use the [research environment](../requirements.txt) on CPU. Set LUNG, BONE and NEURON to the three project roots. Set LINCS to the [frozen public metadata](https://github.com/difflabai/copd-perturb-gan/blob/b9e6574a072ba5916f9ee1dea31da56c6ad2c517/research/treatment/lincs/REPLAY.md) directory. Use the [lung study](CONTEXT.md) CACHE for SOURCE and CACHE.

Set DR to the local directory containing the three [research checkpoints](https://doi.org/10.5281/zenodo.17437512) under the [publisher’s terms](https://github.com/Cellarity/drugreflector/blob/27119b7ac963b142b59894c835223c726afc5fa4/LICENSE.txt). This is a noncommercial comparison with an independent CPU reader. It verifies all three file hashes.

```sh
export PYTHONPATH=..:../trial_effects
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
python -B expanded_infer.py "$DR" "$SOURCE" "$CACHE" --check
python -B expanded_rank.py --check
python -B expanded_eval.py --check
python -B -m unittest test_expanded
```
