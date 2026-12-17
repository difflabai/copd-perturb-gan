# Can a model tell us which COPD results will repeat?

**Keep checking the first positives.** The full pattern cut average prediction error by 5.3%. It still missed one of the two repeats among ten picks in our first comparison. Neither ParticleGAN run beat ranking by the first reading when we varied the order of the lab plates.

![Ten picks kept 99.9% of repeated signals by first reading, 66.8% by full pattern and 66.8% and 65.7% by ParticleGAN.](../../../docs/repeat-pattern.svg)

[Look up a drug](https://difflabai.github.io/copd-perturb-gan/#repeat-pattern) · [First and second readings](held.csv.gz) · [Every retest budget](orders.csv) · [Reproduce](REPLAY.md)

## What do the lab measurements tell us?

We hid the second reading for 376 drugs in lung cancer cells at 10 µM, a common lab concentration. A positive means the gene changes went far enough against the disease pattern. A repeat requires two positives on separate plates at the same level. We chose which plates came first using their IDs, before comparing predictions.

* Of 6 first positives, **2 repeated**. Crizotinib and midostaurin repeated at 10 µM. Both had a growth warning and neither was covered by the earlier blood estimate.
* In the ten strongest first readings we caught 2 of 2. The full pattern caught 1 of 2 and each ParticleGAN run caught 1 of 2. At the highest tested level with a repeat inside the blood estimate, no first reading was positive in this fixed order among the 125 eligible drugs.
* We have one positive reading for bupropion at 0.041 µM and one for caffeine at 2.31 µM. Neither has a second usable plate or a growth check near that level. No result here shows that someone with COPD could breathe more easily.

The blood check uses the [earlier lower estimate](../equal_repeats/README.md) of the peak amount of unbound drug. It cannot establish exposure in the relevant tissue. For the cell label check we used all eligible plates, including drugs outside the prediction comparison. Out of 253 medicines with a level in range, 201 had both selected levels. Only 96 had at least two plates at both. None had two positive readings at each. There were 579 single-plate observations across 175 medicines in range. Only two cleared the cutoff. Both full-pattern forecasts were below it. A forecast cannot resolve either case. Caffeine fell short in the original two-level comparison and bupropion still lacks data. [What happened to the other samples?](../flagged_samples/README.md)

## What if a different plate comes first?

10 of 376 drugs had at least one qualifying pair somewhere at 10 µM. The pair we actually see matters. In 5,000 replays, we saw **1.26 repeat signals per round on average**. We varied the order of the same plates for all methods and counted how many of these repeat signals each list of ten kept, across all rounds. This is the percentage in the chart. The denominator is the number of repeats across rounds. It is usually much smaller than the number of selections. Restricting retests to the stronger half of all first positives kept only 54.3% by first reading. [See rules added after the first comparison](FOLLOWUP.md).

## Predicting a number and choosing ten drugs are different jobs

Only the lung forecast met the planned improvement rule. With the full gene pattern the average squared error fell by 5.25% (95% interval for the reduction in error units × 1,000 from 0.042 to 0.174, family sign test p = 0.00186). The gain was 4.8% at levels within the blood estimate. It remained positive when we tested each half of the plates separately and when we left out any one test plate. Using only measured inputs also worked well. We can study this as a way to estimate a second score. It missed too many repeat hits to drop a test.

The first two columns show mean squared error multiplied by 1,000 for readability. Lower is better. The two right columns show repeats found by a list of ten at 10 µM. Higher is better.

| How we chose | Error at 10 µM | Error in range | Of 2 repeats | Share kept across orders |
|---|---:|---:|---:|---:|
| First score | 3.032 | 2.734 | 2 | 99.9% |
| First score and level | 2.096 | 1.769 | 2 | 99.3% |
| Reference with measured inputs | 2.110 | 1.776 | 2 | 98.9% |
| Reference | 2.058 | 1.750 | 2 | 92.8% |
| Full pattern | 1.950 | 1.666 | 1 | 66.8% |
| Full pattern with measured inputs | 1.944 | 1.669 | 2 | 67.5% |
| Swap the pattern | 2.315 | 1.822 | 0 | 24.7% |
| Regression on 16 forecasts | 2.073 | 1.714 | 1 | 59.8% |
| ParticleGAN · run 1 | 2.074 | 1.756 | 1 | 66.8% |
| ParticleGAN · run 2 | 2.114 | 1.732 | 1 | 65.7% |

* [Plan](PLAN.md) and [frozen forecasts](lock.json). We used 316 drug families, 12,646 ordered pairs at 10 µM and, separately, 465 drug levels within the blood estimate. We held out the drug families **and** the lab plates for each new forecast. That leaves fewer drugs than in our [earlier study](../repeat_value/README.md). Drug family intervals cannot capture all shared plate or archive effects. These are existing data, with no new donors or independent clinical tests.
* The reference uses concentration, first measured score, that score adjusted for solvent where possible, and a score based on the ParticleGAN disease pattern. The full model adds information from the pattern across 978 genes. The measured variants omit the generated disease score. Swapping patterns between drugs keeps the original summary scores. It was possible for over 99% by weight at 10 µM.
* ParticleGAN 0.18.1 used the same ALZ formulation to propose combinations of 16 predictions. Neither run improved on the reference in the main error test. With 25%, 50%, 75% and 100% of development families, full-pattern errors at 10 µM were 1.930, 1.939, 1.938, 1.950. [Training choices](settings.csv) · [Error comparisons](contrasts.csv) · [Leave out a plate](omit.csv) · [Check specific cell labels](specific.csv).

No missing result has been replaced with a forecast. Our original treatment decisions stand.
