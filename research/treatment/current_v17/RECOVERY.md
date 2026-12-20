# Did any pick help people breathe easier in two trials?

**No.** The only medicine to pass our statistical screen twice was dupilumab, an antibody outside the 25 small molecules we scored with CellGemma. Neither ranking based on drug targets picked it. And even that result depends on which analysis we use.

![18 drug records had another trial. One passed twice, eight missed at least one test and nine remain unclear.](../../../docs/recovery.svg)

We checked 81 trials covering **34 drug records**. We took the two largest eligible trials per drug where possible. In 8 of the 18 pairs, we could check both statistical tests. A single miss rules out two passes even when the other answer is unknown. A miss can mean too little information for a firm answer. A pass can be small, secondary or sensitive to how many questions the trial tested.

## What happened to the drugs?

**Revefenacin** was the one favorable result on both lists. The [two trials](https://www.accessdata.fda.gov/drugsatfda_docs/nda/2018/210598Orig1s000SumR.pdf#page=18) tested the same inhaled dose against placebo. More people reported a worthwhile improvement in each. Only the first cleared our statistical cutoff, and it lost that distinction after accounting for other tests. **Indacaterol** had a clear result in the second trial at a different dose. We could not score the first. We kept both results.

**Dupilumab** ranked 20th of 27 with ParticleGAN and 19th with measured tissue on the target list. In people with COPD and evidence of type 2 inflammation, the differences on a breathing questionnaire at one year were about 3.36 and 3.37 points in favor of treatment. Both are below our four-point screen. [BOREAS](https://pubmed.ncbi.nlm.nih.gov/37272521/) and the [final NOTUS results](https://www.clinicaltrialsregister.eu/ctr-search/trial/2018-001954-91/results) both cleared the unadjusted statistical cutoff. The [main NOTUS report](https://www.nejm.org/doi/full/10.1056/NEJMoa2401304) did not confirm this questionnaire result. Without the later analysis **zero** drugs pass twice. This does not assess the primary question of flare-ups. In NOTUS our check flagged 1.26 more deaths per 100 in the drug group. A raw difference alone cannot establish a cause.

Our next comparison should match the inhaler, dose, smoking history, disease severity and background care, and separately measure breathing, daily activity and repeat attacks.

## Could a missing result give ParticleGAN the win?

**No on the small molecule list.** The ranks show which drugs we chose with Google’s CellGemma using a tissue profile learned by [ParticleGAN 0.19.0](LABELS.md) or one measured directly. A dash means outside that shortlist. We kept [all original choices](EVERYDAY.md). No drug gets a replacement.

| Drug | ParticleGAN rank | Measured rank | Largest trial | Next largest |
|---|---:|---:|---|---|
| Tadalafil | 1 | 1 | Unclear | No repeat |
| Revefenacin | 2 | 3 | Pass | Miss |
| Umeclidinium | 3 | — | Miss | No repeat |
| Indacaterol | 4 | 2 | Unclear | Pass |
| Ensifentrine | — | 4 | Miss | Pass |

Three of four choices were shared, including both missing results. The two different picks both missed. Whatever we learn about the unknowns, the difference stays at **zero** on this test. Drug pairs with different targets and one pass and one miss were ordered correctly 6 out of 6 times by each ranking. They reuse the same drugs. On the separate target list neither method had a pass. Three results on ParticleGAN’s list and one on the measured list were unclear, so a two-pick advantage there is still possible.

[All drugs and trial IDs](recovery/pairs.csv) · [Doses, visits, effects and harms](recovery/trials.csv) · [Every shortlist](recovery/picks.csv) · [Only the choices that differ](recovery/different.csv)

## How much can we learn without a reported test?

We could place a range around **24 of 39** unclear results. Seven were available from the earlier analysis. We added 17 from the reported uncertainty for each arm. Of the 24, four favored treatment throughout the range, and 20 included no effect. Six had an upper end below our size screen. Three were the largest trials for their drug, for alvelestat, MK0873 and metoprolol. None changes the picks.

**Formoterol ranked last on both lists.** At week 24 the difference between the two reported means in [one trial](https://clinicaltrials.gov/study/NCT02343458?tab=results) was 4.7 points, with an approximate range of 1.8 to 7.6. In [the next](https://clinicaltrials.gov/study/NCT01854658?tab=results) it was 1.1 points, from −1.9 to 4.1. The other favorable estimates involved tiotropium, indacaterol and glycopyrronium. These are leads for finding a missing comparison, not four new passes.

Of 20 unclear largest trials, 10 drugs had another trial. Only two yielded an answer in the next one, favorable for indacaterol and inconclusive for icenticaftor.

**We checked the estimates against the trials.** Our screen agreed with the reported test on 26 of 38 comparable results. Our intervals missed 12 favorable tests and added no positives. We keep the trial’s own analysis wherever we have it. Every missing trial test stays unknown. These ranges help decide which records to look for next.

<details>
<summary>Methods, records and replay</summary>

* This [plan](https://github.com/difflabai/copd-perturb-gan/blob/650d775b66d8e68c7aacbad37521d6d64ebd80f1/research/treatment/current_v17/RECOVERY_PLAN.md) was fixed after the [first comparison](EVERYDAY_PLAN.md) and before this audit. It is a retrospective check. A pass requires a favorable nominal two-sided test below 0.05 or a 95% interval excluding zero difference or a ratio of one when the P value is missing. Trial designs, background care, outcomes and time periods can differ. We do not pool their effects. Only consistency by drug is tested. We require two larger effects, compatible treatments and populations, and a safety review for further consideration. No new use meets all those conditions here.
* Our [dependency review](recovery/links.csv) flagged 13 records for shared titles, links to other study IDs or language suggesting pooled or extended results. [Review notes](recovery_notes.csv) explain the decisions. One trial also reported pooled data. We used the individual trial result. We found no evidence that a chosen pair counted the same trial twice. Summary records cannot rule out overlap in patients.
* [Intervals](recovery/intervals.csv) put benefit on the positive side. We check crude 95% differences using Welch for means or Newcombe for the proportion of people. For separate standard errors, we show the widest approximate normal interval allowed by unknown correlation using their sum, and a zero-correlation alternative. For centered [95% limits on group means](recovery/arm_limits.csv), we use the larger half-width and the same approximation. These approximations cannot recover a trial’s exact adjustment, errors, loss to follow-up or P value. We see no flips of sign or size category where both are comparable. [Coverage](recovery/coverage.csv) separates missing information from an estimate that includes zero. See [registered fields](https://www.clinicaltrials.gov/policy/results-definitions) and [Cochrane on effect measures](https://www.cochrane.org/authors/handbooks-and-manuals/handbook/current/chapter-06).
* Our size threshold is four questionnaire points or five more responders per 100. The extra scenario only removes unknowns from the possible larger effects when the high end falls short. The [methods table](recovery/methods.csv) keeps the first, second and combined questions separate. The two-pass rule can be ruled out by a first miss even if no repeat exists. The observed-pair column instead leaves every absent repeat open. Safety gaps and flags cover both trials. [Paired comparisons](recovery/comparisons.csv) subtract shared slots, bound the effect of unresolved choices, and repeat the original 5,000 resamples of drugs grouped by shared targets. Bounds on the possible count and sampling uncertainty answer different questions. A zero-width difference in known hits can reflect identical picks.
* These data cannot establish patient benefit from an RNA score, tolerable harms, or repair of damage. [Summary data](recovery/summary.json) · [Original safety records](everyday/harms.csv) · [Trial sources](everyday/reports.csv).

Use the [original analysis environment and source directories](EVERYDAY.md). The first four commands only need the repository. The last two verify the original downloaded records against saved hashes.

```sh
python -B recovery.py --check
python -B recovery_pairs.py --check
python -B recovery_chart.py --check
python -B -m unittest test_recovery
python -B recovery_extract.py "$CACHE" --check
python -B recovery_links.py "$CACHE" "$PROTOCOLS" --check
```

</details>
