# One lookup for COPD, osteoporosis and Alzheimer’s

[Compare 593 medicines](https://difflabai.github.io/copd-perturb-gan/searches/) · [See the 32 plans](https://difflabai.github.io/copd-perturb-gan/searches/#find?show=fits) · [Download the comparisons](https://difflabai.github.io/copd-perturb-gan/searches/compare.csv) · [Offline report, sources and code](https://difflabai.github.io/copd-perturb-gan/searches/three-searches.zip)

**No new treatment reliably passed both checks.** Of 1,051 drug and disease comparisons, 340 fell short, one depended on the study and 710 lacked enough data. The six new checks within study groups fell short too. They stay separate from the original counts. The new lookup shows where a missing gene test, a repeat or an exposure check would help.

## Two results could rule out a large gain from the extra lab

**Only osteoporosis leaves room for two extra passes in ten picks.** If colchicine and tirbanibulin both miss, even that possibility goes away. They help test the models. Both had growth warnings at the high level. Neither is a treatment recommendation.

| Most extra passes possible with more data | ParticleGAN, in both runs | Simple model |
|---|---:|---:|
| Osteoporosis | 3 | 3 |
| COPD | 1 | 0 |
| Alzheimer’s | 1 | 1 |

The two missing osteoporosis results would need at least eight more plate readings for coverage. To guarantee a two-pass lead even in the most favorable pattern, the simple model needs eight drug results and ParticleGAN needs ten. Neither model could show a statistically convincing gain across the required comparisons even then. Just three chemical families could favor the second run or the simple model, giving a best possible two-sided p-value of 0.25 in those comparisons.

[See the two lists](https://difflabai.github.io/copd-perturb-gan/searches/#differences) · [Rules](MARGIN.md) · [Compute the limits](margin.py) · [Maximum gains](https://difflabai.github.io/copd-perturb-gan/searches/margins.csv) · [Separate runs](https://difflabai.github.io/copd-perturb-gan/searches/run-limits.csv) · [Smallest sets of misses](https://difflabai.github.io/copd-perturb-gan/searches/fewest-tests.csv)

## Which drug results could still change the score?

If two models pick the same drug, its result counts equally for both. In [six of 15 comparisons](https://difflabai.github.io/copd-perturb-gan/searches/#differences) the two models chose the same ten drugs. In the other nine, [46 results](https://difflabai.github.io/copd-perturb-gan/searches/remaining-drugs.csv) could change which list has more drugs that pass both checks. Six have growth data we can reuse. None of the nine can be settled with those six results alone.

* **Generated or measured cells?** Five of six ParticleGAN lists were identical. In the last Alzheimer’s list, generated cells added nilotinib in place of duloxetine. Neither has the two needed gene readings.
* **Did more data help?** In the [simple model](https://difflabai.github.io/copd-perturb-gan/searches/#added-lab), adding a second lab found six osteoporosis matches in ten picks instead of three. The repeat check found four instead of two. All six first matches required more drug than the blood estimates supported. Neither of the other diseases improved.
* **How much work remains?** Of the 46 results, 37 need at least 136 more plate readings altogether. Seven need better exposure evidence, one needs a drug identity check and one depends on the study. This is the cost in missing readings under the earlier blood estimates. It leaves out safety and clinical testing.

[Decision rules](DECISIONS.md) · [Calculation](priorities.py) · [15 comparisons](https://difflabai.github.io/copd-perturb-gan/searches/comparisons-needed.csv) · [Results by test](https://difflabai.github.io/copd-perturb-gan/searches/lab-results.csv)

The data come from three merged reports, all pinned to the 17 December 2026 snapshot in [collect.py](collect.py). The [join](connect.py) uses the project and the full parent ID. It preserves changes in eligibility and records denominators for drug, trial, group and drug by disease. The [web page](share.py) has no external dependencies. Filtering stays on the device and shareable links keep the disease and result filters. A search by drug name stays out of the URL. The zip contains aggregate data, source URLs, hashes, release notes and all seven build scripts.

## Check the publication

From the repository root with Python 3.11 or newer, run the first two commands to check the bounds and the third to compare all packaged hashes and the eight public files against the archive. The fourth also reproduces the data from the 189 pinned public CSV files. To work offline, point `LOCAL_REPOS` at a folder of Git clones named after the corresponding repositories, with the pinned commits available.

```sh
python3 -B research/treatment/cross_project/test_priorities.py
python3 -B research/treatment/cross_project/test_margin.py
python3 -B research/treatment/cross_project/snapshot.py
python3 -B research/treatment/cross_project/snapshot.py --rebuild
```

For a deliberate update, extract the last archive in a clean working folder. Review and update the pinned commits, assumptions, counts and guide together. Copy the six matching build scripts and `DECISIONS.md` into that folder and run `collect.py`, `share.py`, `plot.py` and `models.py` from it. Update the two convenience PNGs from the generated SVGs. Review the source list and data, then run `snapshot.py --publish-files /path/to/reviewed/folder --date YYYY-MM-DD`. It packages the folder’s CSVs, Markdown, scripts, charts and HTML, writes the local files under `docs/searches` and checks their hashes. It doesn’t publish to GitHub by itself.

The count on the published page belongs to the snapshot. The linked disease reports may reflect newer work. A new model run, simulated sample or repeat measurement is never a new donor or patient.
