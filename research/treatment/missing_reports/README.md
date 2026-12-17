# Did simvastatin help people breathe?

**Three short trials found no clear airflow benefit from simvastatin.** People reported fewer symptoms in one four-week study. We need a second study that asks about symptoms directly.

![No clear airflow benefit. The four- and six-week confidence intervals include zero. The twelve-week paper gives rounded group means.](../../../docs/missing-reports.svg)

ParticleGAN’s second list included simvastatin. We matched three trials in people with COPD to papers even though the registry had no results tables. Each measured how much air people could blow out in one second. In the four-week trial, 21 people finished both treatments. They rated COPD symptoms and their impact 3.2 points lower on simvastatin than on placebo. The study set out to measure inflammation. This extra result could be a chance finding.

| Time on simvastatin | Air blown out in one second compared with placebo | Who finished |
|---|---|---|
| [4 weeks](https://pmc.ncbi.nlm.nih.gov/articles/PMC4631035/) | −0.05 L (95% interval −0.20 to +0.05) | 21 of 26 randomized. Each person took both treatments in separate periods. |
| [6 weeks](https://pmc.ncbi.nlm.nih.gov/articles/PMC4321645/) | 0.00 L (−0.07 to +0.05) | 64 of 70. Walking distance also showed no clear benefit. |
| [12 weeks](https://pmc.ncbi.nlm.nih.gov/articles/PMC5935853/) | Group averages rounded to 1.5 L at both visits on drug and 1.3 L at both visits on placebo. We cannot work out an exact effect. | 9 per group, 24 randomized. We matched the study ID after checking [the sponsor code](https://www.clinicaltrialsregister.eu/ctr-search/trial/2007-003916-74/ES). |

The four-week symptom score fell by 3.2 points relative to placebo (95% interval 0.4 to 6.0 points lower). Lower scores mean less burden from COPD. We would look for an independent trial that made symptoms its main outcome before putting much weight on that difference. The [larger trial](https://pubmed.ncbi.nlm.nih.gov/24836125/) asked about flare-ups. Our [earlier comparison](../matched_trials/README.md) includes a smaller positive study.

**Bisoprolol gained the first entry in our main comparison table.** The [PACE report](https://pubmed.ncbi.nlm.nih.gov/41579873/) followed 280 people with COPD for up to two years. Its main analysis compared pairs of people across groups on a series of heart and lung outcomes. The 6,763 comparisons came from those 280 people. There was no clear improvement in the combined endpoint or moderate or severe flares. Deaths were 15 vs 11. Investigators attributed none to the treatment. A [separate UK trial](https://pmc.ncbi.nlm.nih.gov/articles/PMC11322848/) recorded 2.03 vs 2.01 treated flares per year, rate ratio 0.97 (0.84 to 1.13). It provides context outside this set. A [small study in people with heart failure](https://pubmed.ncbi.nlm.nih.gov/19460848/) found worse airflow with bisoprolol. This review says nothing about stopping a heart medicine.

In total, four usable comparisons involved beta blockers, including two trials with active alternatives. [Atorvastatin](https://pubmed.ncbi.nlm.nih.gov/25716971/) improved a questionnaire score within one group. We couldn't verify the difference from placebo for that change in the abstract. We found no matched result for [verapamil](https://clinicaltrials.gov/study/NCT07866989). No trial match here for the six missing measurements that could change the model comparison.

## How much did this add?

| Step | Count |
|---|---:|
| Randomized records without a posted results table, including terminated studies | 1534 |
| At least one matched medicine name or alias | 220 |
| With a registry or PubMed link among those matches | 76 |
| Different papers linked automatically | 119 |
| Trial records chosen for a closer look, with or without links | 14 |
| With a usable comparison for this review | 7 |
| Of these, comparisons whose source we found outside the automatic links | 1 |
| Different medicines in the usable comparisons | 3 |
| Medicines with at least one comparison in our main tables | 78 → 79 |
| Of the 11 medicines on our lab test list, how many gained a usable comparison? | 0 |

The [selection plan](PLAN.md) and [review list](review_set.csv) preceded the new outcome extraction. We had already seen trial metadata and some familiar results. This targeted review can find missing evidence. It cannot estimate which model is most accurate. There are more matches than we reviewed. We treated trial results as clinical context only. A publication cannot fill a missing measurement of gene activity or cell growth.

We count a study once if we can identify the treatment and control, match the population to the question and compare an outcome at the same time. For bone health we also include bone density in postmenopausal women, separately from fracture prevention. In COPD we distinguish airflow and exercise measures from symptoms, flares and admissions. For Alzheimer’s we separate symptom relief from prevention and decline. A study can include several medicines or measure more than one outcome. Each record gets one label for the most relevant comparison. We kept mixtures, other patient groups, short drug-level tests, uncertain links and incomplete reports out of the count.

A first comparison means the drug was absent from the [earlier main tables](../active_comparisons/medicines.csv), including the most recent review of active treatments. We track narrower measurements separately. We do not imply that the paper, patients or result are new. Absence here means we could not verify a comparison within this search. These studies do not justify changing treatment.

## Check a decision

* [Every reviewed trial](trials.csv) includes the study link, group sizes where available, follow-up, harms, uncertainty and sources. [Decisions by drug](medicines.csv) distinguish aliases. [Coverage by list](coverage.csv) counts each medicine once per list. [Unresolved list differences](differences.csv) still need lab measurements.
* [Search log](directory.csv) · [Name matches](matches.csv) · [Automatic paper links](links.csv) · [Manual review](adjudication.csv) · [Checksums](SHA256SUMS)
* [ClinicalTrials.gov](https://clinicaltrials.gov/data-api/about-api) release 2026-12-17T10:00:07. See [query fields and filter](registry.py). One condition per search, 1,000 studies per page, following each next page token. The compressed archive keeps the search labels, study identifiers, dates, intervention names, result or derived publication IDs, PubMed accession links and input hashes. Search digests use sorted compact UTF-8 JSON with one final newline. Detail hashes use the same convention. PubMed digests cover the serialized XML record.
* We used the [existing name search](../other_trials/search.py) with known collisions removed. For every matched record we checked result and derived citations and searched PubMed by trial ID with the [secondary identifier field](https://pubmed.ncbi.nlm.nih.gov/help/#si). We verified the accession in the article, then checked the subset manually using registration numbers, sponsors, titles and study design. An automatic link can point to a methods paper or a secondary analysis. We kept those links separate from the article used.
* To replay offline, run these commands in this directory. The checks cover the stored search, trial counts, links, aliases and report. The clinical readings are manual inputs and need human review against the sources.

```sh
sha256sum -c SHA256SUMS
python3 -B compare.py --check
python3 -B -m unittest test_reports
```
