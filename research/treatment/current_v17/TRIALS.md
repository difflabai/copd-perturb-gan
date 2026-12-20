# Which COPD results held up in more trials?

**ParticleGAN and CellGemma picked four drugs that beat placebo on airflow. A simpler method tied. On seven drugs outside the earlier panel, the models found just one confirmed hit in four. We’d test whether a new pick improves how people feel or function.** These are results of a retrospective search. No new medicine cleared our research checks.

[Read the individual comparisons](READINGS.md) · [What we fixed in advance](MULTI_PLAN.md) · [All scores](multi/results.csv)

![With CellGemma, generated and compressed lung profiles each found 4 in 4 and measured profiles found 3. Using the target alone, ParticleGAN found 1 in 5, with 2 unresolved.](../../../docs/more-trials.svg)

## What did we learn from the four picks?

All four trials measured how much air people could blow out in the first second, just before the next dose. The numbers are the advantage over placebo for that trial’s first eligible treatment group. The studies differ in who enrolled and what other medicines they received.

| Our order | Difference in airflow | People with a serious event, drug vs placebo |
|---|---|---|
| [Revefenacin, 88 µg](https://pmc.ncbi.nlm.nih.gov/articles/PMC6596436/) | +79 mL on day 85 | [10/212 vs 14/209 through day 85](https://clinicaltrials.gov/study/NCT02459080?tab=results) |
| [Umeclidinium, 62.5 µg added to fluticasone furoate and vilanterol](https://pubmed.ncbi.nlm.nih.gov/26117292/) | +122 mL on day 85 | [8/206 vs 11/206 through follow-up, up to 14 weeks](https://clinicaltrials.gov/study/NCT02119286?tab=results) |
| [Darotropium, 12.5 µg](https://clinicaltrials.gov/study/NCT00676052?tab=results) | +67 mL on day 29 | 0/95 vs 0/96 through follow-up |
| [Indacaterol, 150 µg](https://clinicaltrials.gov/study/NCT00792805?tab=results) | +150 mL on day 85 | 12/187 vs 15/186 through week 26 |

These are study arms, including a research compound. The event counts alone cannot tell us which drug is safer. A higher airflow reading cannot show whether people walked further, had fewer attacks or repaired damaged lung.

**The hard test is a different kind of drug.** Ten of 17 small molecules passed, five missed and two were open. Picking four uniformly without replacement gives an 8.8% chance of four hits with ten positives and 20.8% if both unknowns also pass. That calculation ignores differences between drug classes and the number of rules tested. The first three choices share the muscarinic receptor CHRM3. Dropping every drug mapped to it left two confirmed hits and one open in four. Leaving out trials in our previous reviews left three hits and one open. Among the seven drugs outside the earlier panel, all three CellGemma methods got one hit and one open.

Giving CellGemma the measured profile got three hits in four. Compression got four, as did simply favoring targets with many known drugs. On the full order of resolved molecules, average precision was 0.876 with ParticleGAN, 0.880 with compression, 0.779 with measured inputs and 0.983 with the drug count. That last comparison benefits from decades of drug development.

**Target genes alone did worse.** Among 22 choices, 13 passed, six missed and three were open. ParticleGAN found only ensifentrine among its five. Astegolimab and roflumilast missed on these specific flare tests. Tetomilast and MK-0873 were unresolved. Compression tied ParticleGAN, direct measurement found four, the drug count found five. The target for benralizumab lacked usable RNA. All 17 small molecules had coverage for at least one target.

## What mattered to people?

* Two large dupilumab trials found fewer moderate or severe flare-ups, about 0.32 and 0.44 fewer per person-year on the registry scale. [BOREAS](https://pubmed.ncbi.nlm.nih.gov/37272521/) and [NOTUS](https://pubmed.ncbi.nlm.nih.gov/38767614/) selected people with high blood eosinophils, at least 300 per µL, and a history of flare-ups despite inhaled treatment. The molecule model did not score antibodies.
* The two largest trials agreed on a positive result for nine drug and airflow pairs and that one drug and flare pair. Two pairs missed twice, three split and two stayed open. [Mepolizumab in MATINEE](https://pubmed.ncbi.nlm.nih.gov/40305712/) is a useful reminder to check the entry criteria when results differ. In the two astegolimab trials **opposite** schedules met the nominal test. Taking the better arm each time would hide that.
* Two extra trials directly tested what people could do or feel. The [losmapimod](https://clinicaltrials.gov/study/NCT01218126?tab=results) arm missed on six-minute walking distance at 24 weeks (−6.7 m, P 0.260). The [danirixin](https://clinicaltrials.gov/study/NCT03034967?tab=results) symptom analysis gives a 90% interval, insufficient for our rule. Neither went into the ranking. Smoking criteria were unclear in 11 of 58 additional records. Entry rules do not give individual smoking histories or cessation dates.

**Next decision.** Compare drugs outside the familiar airway-opening classes at measured airway exposure. Keep clearance, barrier integrity, symptoms and flare-ups distinct. Retain the drug-count comparator and test on an unseen target family.

## How we recovered comparisons

We added **56 trials** plus two separate checks on walking and symptoms. With the [earlier panel](../trial_effects/README.md), that gives [77 trials for 28 drugs](multi/combined.csv) in the main comparison. Matched reports filled in missing tests for 16 trials here. The new ranking used one additional study for each of 22 drugs, spanning 15 distinct sets of targets and 23 gene symbols. We report a repeat check only when two trials studied the same drug and type of outcome.

Across all three projects, 61 eligible studies with multiple treatment arms and 29 smaller studies from the original screen added 90 distinct trials to 50 previous ones. Of the 92 records inspected in detail including the separate walking and symptom checks, 25 lacked any registered analysis for the chosen outcome. We matched 28 arm comparisons to [published studies or reviews](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/current_v17/multi/papers.csv) for 18 of those 25. One additional study had an analysis of a different contrast. Three trials masked the order of the doses. Those three remain open even though none of the reported arms passed.

We chose the largest additional trial per drug. We used the first eligible group in protocol order, one placebo and one preselected primary comparison. The other amounts are [sensitivity checks](multi/all_arms.csv). We retained the [original scoring convention](../trial_effects/SCORING.md) for direction, two-sided P below 0.05 or a favorable 95% interval. The ledger labels credible intervals separately. A positive result is specific to one test. We do not claim every primary outcome passed or that these tests correct for all comparisons. We do not pool effects across doses or diseases.

## How we tested the models

* We [locked the inputs](https://github.com/difflabai/copd-perturb-gan/commit/0637aef37695fbf01eae189babb612223f483d09) and [published the picks](https://github.com/difflabai/copd-perturb-gan/commit/8e80a84beab95a9d18f489b051419a7b84dce3c3) before retrieving the new set of results. These are public trials. Seven of the 50 new ranking studies appeared in six earlier review files. Prior knowledge, other sources and model pretraining remain possible. We show results excluding those studies and separately restricting to previously absent drugs.
* The main test uses the largest absolute [change in a drug target](multi/genes.csv) in the [matched tissue profiles](CONTEXT.md) from ParticleGAN 0.19.0, Unified v21. Both diagnostic groups contributed to each training update. The score ignores direction of drug action. Missing genes get zero with coverage flags. We tested the same patients and genes using direct measurements and simple compression.
* For 17 small molecules we also ran [Google CellGemma E4B](https://huggingface.co/google/cellgemma-e4b/tree/6212145e0131d3744171739ea5232afc6aaa7c76) with the verified structures, the four tissue inputs and a blank per input. We read the probability of each of 10,403 exact single-token genes after the first positive or negative sign. We subtracted the blank and scored alignment against the reverse disease pattern. This approximation leaves out later genes. [Eight checks](multi/first/stats.csv) had cosine similarity above 0.995 to a forward pass without prefix reuse. That checks computation. It says nothing about benefit. The shared 1 µM prompt is a model input only.
* We compared the [same number of picks](multi/credits.csv), including simple controls such as how many drugs share a target. [Results](multi/results.csv) include shared credit for ties, linked bounds for unknown outcomes, precision across the resolved ranking, checks by outcome and omission of shared genes where possible. A common drug has the same outcome under every method. Neither test met the [rule for expanding the ranking study](multi/decision.json).

## Reproduce the comparison

The [screen](multi/screen.csv) uses Open Targets 26.09 and the ClinicalTrials.gov API 2.0.5 protocol snapshot processed 11 December 2026. The [entry criteria](multi/context_hashes.csv) and [outcome records](multi/results_hashes.csv) use 18 December 2026 with matching study update dates. We transformed the records and manually checked group mappings. Live records can change. See the [API](https://clinicaltrials.gov/data-api/api) and [terms](https://clinicaltrials.gov/terms-conditions).

Run `python -B multi_guide.py --check` and `python -B multi_plot.py --check` here to verify the reading guide and chart offline. For the full audit, set LUNG, BONE, NEURON, TARGETS, GEMMA and TRIALS as in the [registry replay](../trial_effects/REPLAY.md). Use the pinned treatment environment and the original local caches for exact verification. The [shared readers](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/current_v17/multi_review.py) and [group map](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/current_v17/multi/arms.txt) live in COPD. Run each command from the indicated project's `research/treatment/current_v17` directory.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
# COPD
python -B multi_screen.py --check
python -B multi_collect.py context
python -B multi_people.py --check
# Each project
python -B multi_inputs.py "$GEMMA" --check
python -B multi_first.py "$GEMMA" --check
python -B multi_rank.py --check
# COPD
python -B multi_collect.py results
python -B multi_review.py --check
# Each project
python -B multi_score.py --check
python -B test_multi.py
```

The `multi_first.py` check reads the saved predictions. To rerun inference add `--cache` with a new external directory per project and a compatible GPU. For new data the collection commands accept `--download`. Verify record versions before comparing outputs.
