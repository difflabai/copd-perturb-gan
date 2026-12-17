# Did simvastatin prevent COPD flare-ups?

**We would put other COPD leads ahead of simvastatin.** A small trial found fewer flare-ups. A study four times as large found almost the same rate with simvastatin and placebo. The combined result is too uncertain to establish a benefit.

![Annual flare-up rates with simvastatin and placebo were 1.36 and 1.39 in STATCOPE, and 1.45 and 1.90 in Austria.](../../../docs/matched-trials.svg)

Simvastatin was seventh in one [ParticleGAN top ten](picks.csv) and outside the other. Replacing generated cells with measured ones gave the same two results. Averaging the starting examples picked it once too. Our lab comparison lacks both gene tests in range. We could check what happened to people without waiting for those measurements.

## How we made the numbers comparable

**We matched the treatment a flare-up required.** The larger trial called some flare-ups managed at home “mild.” The Austrian trial called those requiring systemic steroids or antibiotics “moderate” unless the person needed hospital care. Comparing only rows called “moderate” would compare different events. We used each study’s total rate of flare-ups requiring steroids or antibiotics. Both compared daily simvastatin at the same study dose with placebo.

| What we checked | Larger trial in the US and Canada | Smaller trial in Austria |
|---|---:|---:|
| People assigned to drug / placebo | 433 / 452 | 105 / 104 |
| Average flare-ups per person per year | 1.36 / 1.39 | 1.45 / 1.90 |
| Rate ratio, 95% interval | 0.98 (0.83 to 1.15), approximate | 0.77 (0.60 to 0.99), reported |
| Median days to first flare-up | 223 / 231 | 341 / 140 |
| Did not finish, as reported | 47 / 55 | 39 / 29 |
| Deaths reported in the papers | 28 / 30 | 6 / 7 |

The larger [STATCOPE study](https://pmc.ncbi.nlm.nih.gov/articles/PMC4375247/) enrolled people with moderate to very severe COPD, at least ten pack-years of smoking and increased flare-up risk. It required at least two new or worse symptoms for at least three days. It stopped early for futility. The [registry](https://clinicaltrials.gov/study/NCT01061671?tab=results) covers up to 37 months, with 430 and 447 people contributing rate data. The [Austrian trial](https://pubmed.ncbi.nlm.nih.gov/33574076/) ran for a year at one center. Of 209 participants, 38 currently smoked and 171 formerly smoked. Its larger number of withdrawals on simvastatin complicates interpretation. It found no clear advantage in lung function, walking distance or quality of life. Withdrawal and death counts can overlap.

**How much did combining help?** If the effect was the same in both trials, our estimated rate ratio is **0.91** (approximate 95% interval **0.80 to 1.04**). That allows about 20% fewer to 4% more treated flare-ups. The larger trial accounts for 71% of the weight. If the effect varied between trials, the interval widens dramatically. We have just two studies. The difference between their estimates is itself uncertain. Time to first event is a different question. The Austrian trial favored simvastatin on that measure, but the larger trial did not confirm it.

## Fewer events can still mean as many people affected

We found a separate way to compare [serious flare-ups in STATCOPE](serious.csv). The registry reports **155 events among 96 of 433 people** on simvastatin versus **187 events among 97 of 452** on placebo. That is 22.2% versus 21.5% with at least one reported serious flare-up. Dividing event counts by the number of people would give 35.8 and 41.4 events per 100 assigned. Those figures cannot tell us what percentage of people had an event. The annual hospitalization rate was 0.31 per person in both groups. Across all causes, 178 and 190 people had serious events. These are separate records and denominators.

The next useful result would be a replicated reduction in treated flare-ups with comparable follow-up and tolerable harms. This analysis concerns COPD prevention of flare-ups. It does not address treatment for cardiovascular reasons or establish recovery of lung tissue.

[Check every calculation](REPLAY.md) · [Published input](published.csv) · [Registry measures](statcope.csv) · [Participants](participants.csv) · [Combined estimates](combined.csv) · [Back to the search](https://difflabai.github.io/copd-perturb-gan/#matched-trials)
