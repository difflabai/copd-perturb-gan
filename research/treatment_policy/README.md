# Can baseline respiratory quality of life guide an oral-rinse trial in COPD?

**None of the learned rules showed a reliable improvement over both uniform treatment choices in both halves of the trial.** CLIMB randomized 44 symptomatic people with a smoking history to twice-daily 0.12% chlorhexidine or a placebo rinse for eight weeks. Median exposure was 50 pack-years in both arms. All four withdrawals were in the active arm. [CLIMB randomized trial](https://doi.org/10.1136/bmjopen-2021-050271) · [Public participant records](https://doi.org/10.5061/dryad.m0cfxpp37)

The primary outcome was at least a four-point improvement on the St George’s Respiratory Questionnaire (SGRQ) at eight weeks, a secondary trial endpoint. Across the trial, 10/24 assigned chlorhexidine and 5/20 assigned placebo had a documented response. Follow-up for this endpoint was missing for 4 and 0 participants, respectively. A missing outcome contributes zero to documented response. [Randomized counts and missingness](evaluation_counts.csv)

## What happened when the model chose treatment

We learned how to choose between the two arms using half of the randomized participants, then estimated outcomes for that rule in the other half. We repeated the analysis in the opposite direction. In test A, the development median for baseline SGRQ was 45.835. In test B it was 42.585. Each rule used the same baseline split to select an action for everyone at or below the cut and an action for everyone above it. In the table, “all” means offer the active intervention to both groups and “none” means offer the comparator to both groups.

| Rule | Active offer in test A | Documented response in A (n=22) | Active offer in test B | Documented response in B (n=22) |
| --- | --- | ---: | --- | ---: |
| Uniform comparator | none | 35.2% | none | 19.7% |
| Uniform intervention | all | 29.4% | all | 49.9% |
| Training response rates by group | all | 29.4% | lower only | 44.2% |
| Unified v17 primary | all | 29.4% | none | 19.7% |
| Unified v17 challenger | all | 29.4% | none | 19.7% |

Response estimates use the randomized outcome of the selected arm in each baseline group, weighted by that group’s share of the test population. A participant contributes an observed outcome for their assigned arm only. Each half serves once as a test population. These are internal estimates from one trial. [Frozen action probabilities](frozen_rules.csv) · [All rules, treatment shares and comparisons](policy_values.csv)

| Primary model gain in documented responders per 100 | Test A (simultaneous 95% limits) | Test B (simultaneous 95% limits) |
| --- | ---: | ---: |
| Compared with uniform intervention | +0.0 (+0.0 to +0.0) | −30.2 (−92.3 to +77.2) |
| Compared with uniform comparator | −5.9 (−84.0 to +85.4) | +0.0 (+0.0 to +0.0) |

Identical choices have exactly zero difference. The smallest baseline-by-arm test cell contained 2 participants. The limits allow for sampling uncertainty in all eight arm-by-baseline cells across the two tests. The downloadable contrasts also allow all possible response outcomes for missing follow-up. [Counts](evaluation_counts.csv) · [Confidence limits and missing-outcome ranges](policy_values.csv)

Requiring a predicted advantage greater than five percentage points gave primary-model active offers of 100.0% in A and 0.0% in B. Across all four possible action patterns, choosing the best one after seeing outcomes would add 0.0 and 0.0 documented responders per 100 over the better uniform policy in A and B. Those retrospective maxima describe these samples. [Rule comparison and decision criterion](decision.json)

The better uniform option changed between test populations. Even if treatment choices had been selected after seeing the held-out results, neither baseline division offered a higher documented response than the better uniform option in that half. The split-to-split variation and the four withdrawals on active treatment limit the case for selecting participants by SGRQ. [Held-out counts](evaluation_counts.csv)

## Additional patient outcome

The additional outcome was improvement in the breathlessness, cough and sputum diary score at eight weeks. Positive differences favor the first option. The primary model’s estimated gain over uniform intervention was +0.0 BCSS points in test A and −0.6 in test B among available observations standardized to each test population. Comparing uniform intervention with uniform comparator on the same outcome gave −0.3 and +0.6 BCSS points.

7 of 44 participants lacked this additional outcome. Allowing every missing outcome to range over its permitted scale puts the primary-model differences from uniform intervention at +0.0 to +0.0 BCSS points in A and −5.7 to +4.7 in B. These ranges quantify missingness in the sample. [Additional outcome counts](secondary_counts.csv) · [All additional outcome comparisons](secondary_values.csv)

## What an independent trial could establish

The pilot’s primary biological endpoint showed no significant improvement. In a separate 101-person randomized trial, professional dental cleaning yielded a median one-per-year reduction in exacerbations versus zero in controls. The unadjusted full-sample comparison had P=0.207, and an adjusted model favored cleaning. That intervention and outcome differ from oral rinse and SGRQ. A confirmatory rinse trial could make respiratory quality of life primary, record symptoms and oral adverse events, and retain follow-up after stopping the rinse. The baseline score has no established role in selecting recipients. [CLIMB](https://doi.org/10.1136/bmjopen-2021-050271) · [Randomized dental-cleaning trial, Tables 2 and 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC8629912/) · [BCSS interpretation](https://pubmed.ncbi.nlm.nih.gov/14665499/)

For a new, equally randomized trial of the two fixed interventions, a comparator documented-response rate of 25.0% and a hypothetical 10-point absolute gain require 350 participants per arm for at least 80% power on our grid. A 15-point gain requires 170 per arm. These are illustrative scenarios for the overall treatment effect using a two-sided 5% Fisher exact test. They assume the stated rates, including follow-up losses. Testing the incremental value of offering treatment by baseline score would require a separate design and an independent population. [Planning assumptions and exact power](decision.json)

## Reproduction

In a Python 3.11 environment, run the following commands from the repository root. The published fits used CPU execution with PyTorch 2.14.1+cu130.

```bash
python -m pip install -r research/participant_outcomes/requirements.txt
python -B research/replay_treatment.py
```

For an offline copy of a source, set `PARTICIPANT_SOURCE_CACHE` to the directory containing the publisher’s original file. The earlier rehabilitation study expects `lung.sav` with SHA-256 `1258dfd3b71c761e674186a20c67c2c55f8ff1269fe4a2dd229adfbf9bc5ef49`. The oral-rinse analysis uses the separate CLIMB source. During verification the Mendeley download returned a service error, so the integrated replay used a previously downloaded, checksum-verified rehabilitation file. [Rehabilitation dataset](https://doi.org/10.17632/xxfn9py9s8.1) · [CLIMB dataset](https://doi.org/10.5061/dryad.m0cfxpp37)

The integrated replay reconstructs development counts from the checksummed public records, verifies the eight saved fits, and regenerates every treatment choice and comparison. To retrain one fit, run `python -B research/treatment_policy/learn.py fit 0 primary 22`. The two halves, primary and challenger settings, and seeds 22 and 251 all use ParticleGAN 0.16.2 with the shared ALZ Unified v17 formulation and 3,000 updates. [Protocol](PROTOCOL.md) · [Shared formulation](../patient_outcomes/formulation.json) · [Saved models](fits/)
