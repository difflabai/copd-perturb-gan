# Reproduce the clinical cross-check

[Findings](README.md) · [Plan made before linking](PLAN.md) · [Input hashes](SHA256SUMS) · [Per-medicine links](LINKS.md)

This is an exploratory audit of public aggregate data. Some results were known before the plan. We added a comparison of two blood references and a pomalidomide sensitivity check after the plan. None of these analyses changes a [lab decision](../common_levels/current.csv).

## From an ingredient to a registered study

We used the [existing snapshot](../trial_effects/REPLAY.md) processed on 11 December 2026. Open Targets 26.09 links ChEMBL medicines to ClinicalTrials.gov records. We used the exact disease term for each project, phases 2, 2/3, 3 and 4, and the compound's parent ID. We counted a trial once per drug and disease even if several forms or protein targets matched. One study can appear under multiple drugs. The mapping excludes studies with a different disease term, incomplete links or a different trial identifier.

| Search | Medicines | All distinct linked studies | Randomized parallel studies with posted results | Medicines with such a study | Of those, open in the lab |
|---|---:|---:|---:|---:|---:|
| COPD | 529 | 327 | 107 | 13 | 12 |
| Osteoporosis | 329 | 17 | 3 | 3 | 3 |
| Alzheimer’s | 193 | 111 | 28 | 14 | 13 |

[Protocol matches](protocols.csv) include all designs. The included flag requires randomization, parallel assignment and posted results. [Counts by medicine](matched.csv) separate a match from a review. [All medicines](../common_levels/current.csv) include ones with no links. Of [98 proposed follow-ups across projects](../common_levels/README.md), only five had links passing these filters. We reviewed all six studies for those five. The additional cases on the findings page illustrate gaps and hazards. We did not systematically review every result in the registry. An ingredient can occur in both arms, within combinations or as a background therapy. Trials can address other symptoms, include a different population or have no placebo.

## What we compared

[Sources](sources.csv) pin downloaded results and eligibility by hash. [Outcome inventory](outcomes.csv) lists all measurements for those records. [Selection](extract.csv) identifies the arm IDs, measurement, category and statistical comparison using one-based indices. [Values](values.csv) keep the group summaries. [Differences](effects.csv) use the study's specified analysis first, or compare independent arm means where appropriate. [Serious events](serious.csv) count participants affected using each group's reported denominator. Group counts can differ across outcomes, visits and safety reports. A reported adverse event is not proof of causality.

For two independent groups with change scores, subtract the comparator mean from the active mean. Write u and v for each arm's sample variance divided by its own sample size. The standard error is √(u + v). Use a two-sided 95% Student interval with (u + v)² / (u²/(n₁ − 1) + v²/(n₂ − 1)) degrees of freedom. These are unadjusted descriptive intervals. We retain study p values, even when our calculation from rounded summaries differs. We neither pooled studies nor adjusted for multiple comparisons. An empty effect means no commensurate estimate was available.

## Different records

- [Ivacaftor publication](https://pmc.ncbi.nlm.nih.gov/articles/PMC12091003/) and [registry](https://clinicaltrials.gov/study/NCT03085485?tab=results). The paper reports a change of −1.5 vs −0.4 percentage points in pre-bronchodilator lung function in 19 and 10 people. The registry gives +1.5 vs −0.4 with 29 and 10 in the group headers and describes post-bronchodilator measurement. Do not pool the two. The registry-only differences in the CSV are sensitivity checks. The mucus clearance summary lacks paired changes. The paper reports one serious event vs none, whereas the registry serious-event counts are 6 and 1 and the registry mortality fields repeat both counts for any adverse event. We flagged the discrepancy and did not interpret the registry counts or derive a mortality effect.
- [GLOW1](https://pubmed.ncbi.nlm.nih.gov/22151296/) reports 822 randomized. The [registry](https://clinicaltrials.gov/study/NCT01005901?tab=results) lists 1,324 enrolled and rounded values. We use the published differences and keep the outcome-specific sample sizes.
- For the multi-arm [acute study](https://clinicaltrials.gov/study/NCT01332097?tab=results), compare C with the combined placebo arms B, E, G and I. Do not treat the other experimental arms as prednisone.
- The [previous placebo review](../trial_effects/adjudicated.csv) supplies the original budesonide, glycopyrronium and roflumilast decisions.

[Separate study of lung cells and reproduction steps](AIRWAY.md)

## Blood data and ParticleGAN

[Both sources](alternatives.csv) were available for 236 medicine and disease combinations. We replayed the [original exposure rule](../coverage/README.md) with the Sutherland and e-Drug3D records from [enrollment](../extended/enrolled.csv) and at every change of eligible levels between them. Use the highest observed level no higher than the estimated unbound peak, then the highest no more than half the first. The "pair_at" column shows where this is possible. Of 236, 69 have two levels under both estimates, 10 only under the first and five only under the second. No combination passes the full lab rule under either estimate. Gene and growth classifications over these ranges agree with those using the stored ParticleGAN 0.18.1 disease pattern. The same cells underlie both patterns. This provides a sensitivity check, not independent replication. Records can describe different patient groups, routes and sampling schedules. The range between two sources is a stress test, not a confidence interval.

[Pomalidomide](pomalidomide.csv) was a separate check prompted by the very high first estimate. The original reference gives a total of 103 µM and free peak of 90.64 µM. In [prescribing information, section 12.3](https://www.accessdata.fda.gov/drugsatfda_docs/label/2025/204026s034lbl.pdf#page=21), the reported group peaks are 75 and 53.1 ng/mL. Divide by 273.248 g/mol for µM and multiply by 0.56 through 0.88 for the range left after binding. That yields roughly 0.154–0.242 µM in multiple myeloma and 0.109–0.171 µM in Kaposi sarcoma. We cannot explain the discrepancy from these data. We tested every change of eligible pair in both ranges. Each fell short for gene activity.

## Rebuild

Use the three main branches containing this study and the [shared environment](../extended/REPLAY.md). We used Python 3.11, numpy 1.26.4, pandas 1.5.3, scipy 1.16 and h5py. The basic checks run from this directory with the committed aggregates. The site check expects the same checkout's public downloads.

```sh
sha256sum -c SHA256SUMS
python -B mapping.py --check
python -B effects.py --check
python -B exposures.py --check
python -B links.py --check
python -B test_overlap.py
```

For full replay, export LUNG, BONE, NEURON, TARGETS and TRIALS and keep the [original protocol snapshot](../trial_effects/REPLAY.md). Set CACHE to a separate writable directory. Skip the fetch if the pinned files are present. Fetching [today's records](https://clinicaltrials.gov/data-api/api) cannot recreate an earlier version that changed. The check stops at a hash mismatch. The original API responses are summarized and transformed here. See [ClinicalTrials.gov terms](https://clinicaltrials.gov/terms-conditions).

```sh
python -B mapping.py --archive --check
python -B mapping.py --fetch "$CACHE" --check
python -B clinical.py "$CACHE" --check
```

Remove the check flag to regenerate the files in a scratch copy, starting with protocol linkage, then the clinical extraction, effects, blood estimates and links. The hand-reviewed files are the outcome selection and the brief plain-language notes. The [study plan](PLAN.md) and input checksums preserve the timing of the work.
