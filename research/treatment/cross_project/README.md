# One lookup for COPD, osteoporosis and Alzheimer’s

[Compare 593 medicines](https://difflabai.github.io/copd-perturb-gan/searches/) · [See the 32 plans](https://difflabai.github.io/copd-perturb-gan/searches/#find?show=fits) · [Download the comparisons](https://difflabai.github.io/copd-perturb-gan/searches/compare.csv) · [Offline report, sources and code](https://difflabai.github.io/copd-perturb-gan/searches/three-searches.zip)

**No new treatment reliably passed both checks.** Of 1,051 drug and disease comparisons, 340 fell short, one depended on the study and 710 lacked enough data. The six new checks within study groups fell short too. They stay separate from the original counts. The new lookup shows where a missing gene test, a repeat or an exposure check would help.

The data come from three merged reports, all pinned to the 17 December 2026 snapshot in [collect.py](collect.py). The [join](connect.py) uses the project and the full parent ID. It preserves changes in eligibility and records denominators for drug, trial, group and drug by disease. The [web page](share.py) has no external dependencies. Filtering stays on the device and shareable links keep the disease and result filters. A search by drug name stays out of the URL. The zip contains aggregate data, source URLs, hashes, release notes and all five build scripts.

## Check the publication

From the repository root with Python 3.11 or newer, run the first command to compare all packaged hashes and the two public files against the archive. The second also reproduces the data from the 161 pinned public CSV files. To work offline, point `LOCAL_REPOS` at a folder of Git clones named after the corresponding repositories, with the pinned commits available.

```sh
python3 -B research/treatment/cross_project/snapshot.py
python3 -B research/treatment/cross_project/snapshot.py --rebuild
```

For a deliberate update, extract the last archive in a clean working folder. Review and update the pinned commits, assumptions, counts and guide together. Copy the five matching build scripts into that folder and run `collect.py`, `share.py`, `plot.py` and `models.py` from it. Update the two convenience PNGs from the generated SVGs. Review the source list and data, then run `snapshot.py --publish-files /path/to/reviewed/folder --date YYYY-MM-DD`. It packages the folder’s CSVs, Markdown, scripts, charts and HTML, writes the local files under `docs/searches` and checks their hashes. It doesn’t publish to GitHub by itself.

The count on the published page belongs to the snapshot. The linked disease reports may reflect newer work. A new model run, simulated sample or repeat measurement is never a new donor or patient.
