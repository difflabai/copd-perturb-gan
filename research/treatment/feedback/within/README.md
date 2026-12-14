# Can a controller learn from the same assay it is trying to predict?

**ParticleGAN generated more ways to choose five compounds with the game settings. It did not reliably choose better ones.** In the bone screen the first controller found four hits missed by regression. It paired well with regression in a ten-slot comparison, but two simpler combinations did just as well. The second controller lost that advantage.

In a game, success in a previous round can tell the controller how to play the next one. Our [first comparison](../README.md) asked whether success in **two other cell studies** was useful. Here we trained and selected on chemical families in **the same study** as the final test. This makes the reward more relevant. Each study has a small, finite set of observations. We can replay the choices but cannot create fresh biological evidence by replaying them.

## What did five slots buy?

Numbers give hits / assay warnings. An airway hit is a growth response, a bone hit is a formation marker with sufficient metabolic activity and a neuron–glia hit requires repeat cell counts in rats. The warnings are specific to those measurements. They do not measure harm in patients. Seeds 22 and 251 change the starting population. Both see the same data.

| Rule | Airway growth | [Bone markers](https://github.com/difflabai/osteoporosis-perturb-gan/blob/research/treatment-focus/research/treatment/feedback/within/README.md) | [Neurons and glia](https://github.com/difflabai/alz-perturb-gan/blob/research/treatment-focus/research/treatment/feedback/within/README.md) |
|---|---:|---:|---:|
| First measurement | 2 / 0 | 2 / 1 | 1 / 1 |
| Fixed linked RNA score | 0 / 0 | 1 / 2 | 0 / 0 |
| Ridge regression | 2 / 0 | 4 / 0 | 0 / 0 |
| ParticleGAN with ALZ settings, 22 | 1 / 0 | 1 / 3 | fit failed |
| ParticleGAN with ALZ settings, 251 | 2 / 0 | 3 / 1 | 0 / 0 |
| ParticleGAN with game settings, 22 | 0 / 0 | 4 / 0 | 0 / 0 |
| ParticleGAN with game settings, 251 | 0 / 0 | 2 / 1 | 1 / 0 |

* **Airways.** The low-concentration measurement and regression recovered tyrphostin AG 1295 and AG-1296 at 5 µM. Both belong to one chemical family. Only the second Gaussian search also recovered indirubin-3′-monooxime, the third hit. The first Gaussian search found none. The two game winners found zero despite means of 0.58 and 0.88 hits over their 24 proposals. Adding the game choices to the first five regression choices still gave two hits in one family after ten slots. Growth cannot tell us whether the airway clears mucus or functions better.
* **Bone.** The first game search and regression each found four hits with no warnings. Their hits were all different. In a [post hoc ten-slot comparison](https://github.com/difflabai/osteoporosis-perturb-gan/blob/research/treatment-focus/research/treatment/feedback/within/coverage.png), either regression or the first measurement alone got six hits and two warnings. Regression plus the first game controller got eight with none, then five with one for the second controller. A second regression trained on fewer families also gave eight with none when paired with the first. Removing the generated profiles from the first controller after selection preserved all eight hits.
* **Neurons and glia.** The second game search recovered L-838417 with no warning. The first observation alone had already found it along with a warning for BX-795. The hit passed two of three repeat runs. The first game search found none. Adding either list to regression did not uncover another hit.

## How closely did this follow the game?

We used the [released ParticleGAN 0.18.0](../../MODELS.md) generator twice. The tissue models used the ALZ Unified v17 formulation. For the separate controller search, 14 weights combine the [linked RNA forecasts](../../mechanisms/README.md), chemical neighbors and disagreement. Weight 15 controls the initial measurement. Weight 16 changes the score as similar compounds enter the list. The underlying models include Google CellGemma E4B, ChemBERTa and three neuronal networks. They contribute predictions through a common scoring rule.

The [v22 knight search](https://github.com/mikkel/grimpack/blob/1a6d06639e0133aae655bd664a90ff4297fd75d4/tools/learn.py#L20-L21) kept **20 of 64** examples and generated **24** proposals. The [player report](https://github.com/mikkel/grimpack/blob/1a6d06639e0133aae655bd664a90ff4297fd75d4/docs/BALANCE.md#L224-L256) distinguishes the best ParticleGAN player, `particle6`, from the overall validation winner, `uniform23`. The [separate pack search](https://github.com/mikkel/grimpack/blob/bbe97f17d21fa91090c446d38eef8943a8c71607/docs/HUNT.md#L389-L393) used 24 examples.

Our runs kept 20 of 64 starting preference vectors by hits minus warnings on training families. Each completed run proposed 24 controllers after 1,200 updates. We chose one on separate selection families and held its settings fixed on test families. The [game configuration](../ADDITION.md) uses the knight’s generator and trainer settings. The medical decisions, reward and validation scheme differ. We also used the ALZ controller recipe and several inexpensive controls.

| Study | Training entries (families) | Selection entries (families) | Test entries (families) | Test hits / warnings |
|---|---:|---:|---:|---:|
| Airway | 35 (26) | 16 (12) | 64 (59) | 3 / 0 |
| Bone | 29 (17) | 12 (8) | 38 (34) | 17 / 8 |
| Neuron–glia | 69 (62) | 33 (30) | 123 (121) | 2 / 5, one unresolved |

The [RNA refit](../extension/README.md) excluded relatives of all 419 entries. Some development families had been used to train a neuronal network. No test family had this known overlap. Exposure during foundation-model pretraining remains uncertain. The smaller regression trained on half of each study’s initial families found the same number of hits as the full regression in all three studies.

**The selection step mattered.** Each of five completed ALZ-setting runs offered just one distinct selection set from 24 proposals. The first primary neural fit failed numerically. The six game runs offered 15–22 different selection sets and 18–21 distinct test sets each. The rule for selecting among those options did not consistently identify which ones would work on different chemical families. Neither controller met the [replication criteria](PROTOCOL.md) in any study. A more useful result would have to persist in independent data and reach the relevant function at tolerable exposure.

## Did the generator propose good lists that selection discarded?

**Yes in the airway screen.** The game settings put at least one hit in more lists than fresh uniform sampling in both populations. Yet the one controller chosen on separate families missed all three test hits both times. Neither winning selection score was tied. Most of the apparent enrichment comes from repeatedly proposing two related chemicals. In the second population a simple Gaussian sampler did even better, including on the selected list.

Each entry counts how many of the **24** proposals had a confirmed hit among their five choices. The last column shows the hit count among the five choices from the selected game controller. No controller was reselected after seeing these outcomes.

| Assay and seed | Game settings | Fresh uniform | Matched Gaussian | Selected game hits out of five |
|---|---:|---:|---:|---:|
| Airway 22 | 9 | 6 | 4 | 0 |
| Airway 251 | 16 | 7 | 21 | 0 |
| Bone 22 | 22 | 18 | 19 | 4 |
| Bone 251 | 21 | 24 | 23 | 2 |
| Neuron–glia 22 | 3 | 3 | 8 | 0 |
| Neuron–glia 251 | 6 | 6 | 5 | 1 |

These are repeated nominations on the same compounds. A randomly chosen five in bone has more opportunities for a hit than in the neuronal screen. A list can contain both hits and warnings. Across the two game runs in bone, the 120 slots per run included 50 hits each time but 30 and 40 warnings. In the neuronal screen the initial game run also filled six slots across proposals with the same unresolved compound. No patient or donor sample size increases.

[Full counts by method and compound](proposal_summary.csv) · [Recheck 432 lists and the original selection decisions](proposal_summary.py)

## Did the networks help?

We checked two different questions after seeing the main results.

* **Would the same controller change its mind?** We kept every fitted weight fixed and removed groups of inputs. Removing all CellGemma forecasts changed five of five airway choices in the first game run. It still got no hits. The second run gained the two related hits after the removal. Its full list had missed both.
* **Could a simpler method learn without those inputs?** We refitted the regression at both training sizes. Every airway variant gave two hits in one family, with no warnings, at both five and ten. No neural input was needed to find that family. In bone the smaller regression found eight hits in ten with all forecasts and five without any neural forecasts. The full training set yielded six versus five and lost the advantage when we removed one family’s credit. In the neuronal test no refit beat the initial observation on hit count.

These post hoc changes do not prove which network learned a useful biological mechanism. They show why a simple model that consumes neural predictions can look stronger than a fully non-neural baseline. The [bone comparison](https://github.com/difflabai/osteoporosis-perturb-gan/blob/research/treatment-focus/research/treatment/feedback/within/README.md#how-much-did-the-forecasts-matter) separates those effects.

[Fixed preferences and removed inputs](input_checks.csv) · [Individual choices](input_lists.csv) · [Refit design](INPUTS.md) · [Refitted weights](refits.csv) · [Lists](../../../rounds/2026-12-13-inputs/picks.json) committed in [e2e2f14](https://github.com/difflabai/copd-perturb-gan/commit/e2e2f14) · [Refit results](refit_results.csv)

## Audit trail

These are historical tests. We already knew the biological results. Within this comparison, the optimizer could use the later outcomes of development families only. We fixed the [five choices](../../../rounds/2026-12-13-within/picks.json) in [f450867](https://github.com/difflabai/copd-perturb-gan/commit/f450867) before joining those lists to the outcomes. The [ten choices](../../../rounds/2026-12-13-coverage/picks.json) in [228b5ec](https://github.com/difflabai/copd-perturb-gan/commit/228b5ec) followed the five-slot result. They test an idea raised by the bone data. They cannot independently validate it. We skipped duplicate compounds and filled open slots in regression order.

[Same-assay design](PROTOCOL.md) · [Family assignments](membership.csv) · [Training and selection labels](development.csv) · [Preferences](settings.csv) · [Search](search.csv) · [Proposals](proposals.csv.gz) · [Selection history](history.csv.gz)

[Five-slot results](yield.csv) · [Compound readings](picks.csv) · [Family sensitivity](pairs.csv) · [All proposal yields](distributions.csv) · [Decision](decision.json) · [Extra slots](COVERAGE.md) · [All budgets](coverage.csv) · [Replay](REPLAY.md)

[Earlier cross-study results](../README.md)
