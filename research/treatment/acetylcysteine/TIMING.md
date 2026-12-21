# Would we pursue acetylcysteine for repeat COPD flare-ups?

**Yes, for a study of repeat attacks that need extra treatment.** We used dates in a [two-year trial in China](https://www.nature.com/articles/s41467-024-51079-1) to narrow the number of moderate flare-ups after a first treated attack. With matching dates, we found **3.9 to 16.6 fewer repeat moderate attacks per 100 people** on acetylcysteine (NAC) than on placebo. This counts episodes. It cannot tell us how many people benefited.

![Ranges under the main total and a conflicting subtotal are 3.9 to 16.6 and 1.7 to 14.5 fewer moderate attacks after the first treated attack per 100 people, assuming matching dates.](../../../docs/episode-ranges.svg)

**Why we’d stop short of a treatment recommendation.** The study found no clear benefit on either primary outcome, total flare-ups or lung function. The difference in moderate or severe attacks was a secondary result. The ranges above describe what fits the published counts, conditional on follow-up and dates. They omit random error, dropouts and differences in observation time. We cannot rule out chance, unequal observation or a different result in another trial.

## Which attacks changed?

The trial counted a flare-up as severe if it required admission. Moderate attacks required outpatient or emergency care to step up treatment, or antibiotics or systemic steroids at home. We count a moderate attack as a repeat if it follows an earlier moderate **or** severe attack during the study. The earlier attack can be a hospitalization. We use all 924 analyzed participants as denominators, including those with no flare-ups.

| Observed over follow-up | NAC, 464 people | Placebo, 460 people |
| --- | ---: | ---: |
| Treated attacks, main count | 247 | 314 |
| People with a treated attack | 136 | 154 |
| Treated attacks after the first | 111 | 160 |
| Hospitalized attacks | 51 | 53 |
| People with a hospitalized attack | 41 | 41 |
| People whose first treated attack could have required admission | 0–31 | 1–29 |
| **Moderate attacks after a first treated attack** | **60–91** | **108–136** |

The last two rows use exact dates. We did not have a shared person identifier. We did not assume that rows lined up between the [two first-event tables](https://pmc-oa-opendata.s3.amazonaws.com/PMC11442465.1/41467_2024_51079_MOESM4_ESM.xlsx).

## What the dates tell us

Suppose the first treated attack sends someone to hospital. Its date must then appear in both the first treated and first severe tables if both use the same clock. If six first treated attacks and two first hospitalizations were recorded on one day, at most two can be the same attack. This gives us an upper limit without connecting people across tables.

For a lower limit we count how many earlier treated attacks could still precede a first hospitalization. We subtract earlier first admissions and people whose follow-up ended without admission after their first treated attack. When today’s first admissions outnumber those remaining, the excess must have started with a severe episode. We assume two different attacks in one person cannot start on the same day. Removing that assumption still leaves at least **3.6 fewer** per 100 using the main total and **1.5 fewer** with the other subtotal.

The calculation assumes common follow-up within each arm, one severity per attack and consistent censoring. Within each day, anyone with no treated attack by the end of observation must also have had no severe attack. We verified that those counts fit. We also checked that today’s first treated attacks plus the remaining earlier ones can cover all first hospitalizations and endings of follow-up recorded today.

Subtract severe episodes and people with a treated episode from total treated episodes, then add the number with a severe first episode. In the NAC group that gives 247 − 51 − 136 + (0 to 31), or 60 to 91. In placebo it gives 314 − 53 − 154 + (1 to 29), or 108 to 136. Comparing 91/464 with 108/460 gives the smallest gap. Comparing 60/464 with 136/460 gives the largest.

## What could change the answer?

The [main count](https://www.nature.com/articles/s41467-024-51079-1/figures/4) is 247 treated episodes with NAC. The two groups split by baseline medication add to **257**. We kept the other totals unchanged in that sensitivity check. Its repeat moderate count could be 70–101 with matching dates.

| Assumptions | Main count, per 100 | Other subtotal, per 100 |
| --- | ---: | ---: |
| Counts alone | 1.5–19.2 fewer | 17.1 fewer to 0.7 more |
| Same episode, same date | 3.9–16.6 fewer | 1.7–14.5 fewer |
| Dates can differ by up to two days | 3.0–17.5 fewer | 0.8–15.3 fewer |
| Dates can differ by up to seven days | 2.1–18.6 fewer | 16.4 fewer to 0.015 more |

**Five days is where the wider check first includes zero with the other subtotal.** In this check we allow the placebo group to have zero severe first attacks. To erase the gap under the 257 total, at least 38 of the 41 first hospitalizations on NAC would need to be first treated attacks too. At most 31 have matching dates. Seven additional matches are possible if dates can differ by five days. The published total would require 48 matches, more than the 41 available. These are conservative limits on what we can exclude. A wider range containing zero does not establish that any particular patient history occurred.

For the wider checks, count as many overlapping dates as possible within the window while ignoring the remaining censoring constraints. This can only widen the range. We also kept both conflicting totals for **all** flare-ups. The ranges for repeat mild events include zero under either total. They give no clear direction.

## Is it worth another trial?

The [investigators](https://pmc-oa-opendata.s3.amazonaws.com/PMC11442465.1/PMC11442465.1.pdf) studied oral NAC 600 mg twice daily in mild to moderate COPD. The adjusted rate of moderate or severe attacks was 0.34 versus 0.45 per person-year, rate ratio 0.76 (95% interval 0.64–0.90). That is a different question from our counts over observed follow-up. Hospitalizations were similar. Mean treatment duration was 616 versus 608 days. There were 40 versus 31 serious adverse events and three versus five deaths. Of 968 randomized participants, 924 entered this analysis and 656 completed two years.

There were 524 current, 244 former and 156 never smokers. Only 137 reported COPD medication at baseline. We would test the number of repeat treated attacks over a common observation period among people with a previous flare-up receiving maintenance inhalers. We would track smoking and cessation, adherence, deaths, missing follow-up, admissions, breathing and everyday activity. The [history analysis](README.md#which-population-deserves-a-closer-look) and [PANTHEON trial analysis](pantheon/README.md) support asking the question. Neither identifies who benefits. No model supplied missing outcomes.

A [new model comparison](CONDITIONAL.md) found a limit on predicting the first treated attack from treatment assignment alone. It cannot fill in the missing repeat events.

## Reproduce the bounds

The [plan](https://github.com/difflabai/copd-perturb-gan/commit/b10b26f069b25b616c09bc63a786e51fe318a6e8) documents what we had already seen. The [code](timing.py) uses two independent calculations, cumulative counts and an integer allocation across days. The [tests](test_timing.py) include exhaustive small cases. [Daily overlap limits](timing.csv) · [All ranges](episode_ranges.csv) · [Tipping points](tipping.csv) · [Questions for the investigators](CLARIFICATION.md).

Use the [research environment](../requirements.txt). From this folder set `NAC` to a private cache for the source workbook. No individual records are written to the report.

```sh
export NAC="$(mktemp -d)"
python -B timing.py
python -B -m unittest test_timing
```
