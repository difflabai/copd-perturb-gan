# Did our models find the airway growth signals?

**No.** The lab found eight compounds that increased the growth signal in cells from both donors. Seven had matching gene data. None of our 14 rankings put one of those seven in the first ten.

![In 691 compounds, eight met the growth target, four repeated and two also produced larger cell clusters. Seven of eight had matching gene data. Our rankings missed all seven in the first ten picks.](../../../docs/wider-tests.svg)

## What the larger comparison added

We could now ask the same question about **691 distinct compounds** in an airway experiment. Each had two readings at 5 µM, one per donor. Eight had a growth signal more than 1.96 standard deviations above the reference in both donors. Four of the eight repeated in a concentration series with a fresh supply. Only abacavir and leflunomide also increased the size of airway cell clusters. The earlier [product comparison](../cell_checks/README.md) covered five of the eight.

| Lab result | What it tells us |
|---|---|
| Abacavir sulfate | The researchers saw larger clusters in cells from five donors as a group. The gene database omitted one of two stereochemical assignments, so we excluded that record. The model that could use chemistry and a generated cell profile without gene data placed it 498th of 691. |
| Leflunomide | The combined ranking placed it 508th of 588. The [tested parent compound is rarely detectable in blood](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=e85c4eed-794c-409b-aed5-3c857b14b1fb) after oral use. |
| Nabumetone and rabeprazole | Growth repeated. Cluster size did not increase. |
| Chlorothiazide, dyclonine, ezetimibe and metolazone | The initial growth signal did not repeat. |

These are previously published experiments. Our contribution is the comparison of the rankings, eligibility and exposure. **Larger clusters alone do not establish repair.** A useful follow-up would have to show better mucus transport with the airway barrier intact after smoking-related injury.

The [human lung study, Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC2861507/) detected abacavir in lung washings in 5 of 12 observations at week 4 and 5 of 12 at week 24 in people with HIV. Those are visits, which can include the same people. This cannot tell us whether airway cells experienced the concentration used in the growth experiment. Abacavir carries a [warning for potentially fatal hypersensitivity](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=e3961e38-20d5-4014-a9d5-1ab13611abb9).

## Why seven signals were still hard to find

* **588 of 691** had drug response data within twofold of 5 µM. The seven positives belong to seven different chemical families. Ten random picks would usually miss all seven. The test gives little power to choose a winner.
* **Only 19** retained a measurement within 25% of the reference on a fold scale. Six had an exact 5 µM measurement. None of the seven survived that tighter filter. Allowing more distant measurements moved metolazone to sixth, yet the fresh-supply result was negative.
* **304** matched medicines in the earlier search after setting aside three material questions. For 48 the lab level was within the available blood comparison. None of the 48 met the two-donor growth target. An unknown level remains unknown.
* The combined model missed all seven in five picks with a quarter, half and all of the training families. Replacing the generated cell profiles with measured profiles also missed all seven. The [intervals for ranking quality](intervals.csv) include no improvement over both chemistry rules and the measured-cell alternative. The [earlier test](../drug_readouts/README.md) asked about growth in a different screen. Its two hits involved a single donor.

[All 691 compounds](outcomes.csv) · [Coverage and missing tests](counts.csv) · [Every prediction](predictions.csv.gz) · [Model combinations](PLAN.md)

## How we compared rankings

We used existing results. The new [plan](https://github.com/difflabai/copd-perturb-gan/commit/4847162cda9a2fa1336566bed04e892c860f6d48), [input data](https://github.com/difflabai/copd-perturb-gan/commit/d9d3391190859dfcdf0b6f86c4c5a1f2e2497797) and [predictions](https://github.com/difflabai/copd-perturb-gan/commit/bcd8603a837cf0a670b150e7660e241661131f11) were recorded in separate commits. Each method had five picks from the same 588 compounds in the main comparison. No test compound or close chemical relative could contribute training results to its own prediction.

We combined a [tissue score](../drug_readouts/PLAN.md) with a model that used chemical similarity and Google CellGemma. We compared generated cell profiles from [ParticleGAN 0.18.1](../current_v17/RELEASE.md) with measured profiles, drug text alone in the same model, and simple alternatives. Each model saw the same list of eligible test drugs. The check with a narrower concentration range removes distant cell lines before computing each average. It cannot establish the drug concentration in a person’s tissue.

[Airway screen, Table S2 and Figure S2](https://doi.org/10.1242/jcs.263487) · [Picks and results](slots.csv) · [All outcomes](outcomes.csv) · [Rankings and coverage](results.csv) · [How to reproduce](REPLAY.md)
