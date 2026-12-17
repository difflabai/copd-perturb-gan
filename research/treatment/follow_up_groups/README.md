# Does the losartan hospital signal hold up?

**The survey can’t confirm a benefit from losartan.** We found 321 people to compare. Only 21 had a hospital stay linked to a lung condition. The answer depended heavily on how we weighted them.

![Lung-related hospital stays. 11 of 183 on losartan and 10 of 138 on other medicines.](../../../docs/follow-up-groups.svg)

## Did the survey support the trial finding?

Only weakly. [Two trials](../trial_events/README.md) found fewer serious flare-ups recorded on losartan than on placebo. The survey used a different outcome and compared with other blood pressure medicines. It did not establish that a flare caused an admission.

| Year-two outcome | Losartan | Other medicines | Adjusted difference per 100 people (95% interval) |
|---|---:|---:|---:|
| Hospital stay linked to a COPD, emphysema or chronic bronchitis code | 11 / 183 | 10 / 138 | −5.1 (−9.6 to −0.7) |
| Either a hospital stay or an emergency visit linked to these codes | 19 / 183 | 10 / 138 | −1.9 (−7.5 to +3.8) |
| Hospital stay for any reason | 51 / 183 | 37 / 138 | +13.0 (+4.3 to +21.7) |

**The raw gap for lung admissions was 1.2 fewer per 100.** It grew to 5.3 with survey weights alone and 5.1 after also balancing measured differences. Starting with equal weights and then balancing gave just 0.7 fewer per 100. One person accounted for 34% of the weighted admissions in the losartan group. The 11 people with admissions carried the statistical weight of about four equally weighted events. The individual interval in the table looks favorable. After accounting for all ten planned comparisons, the evidence was inconclusive (adjusted p = 0.23).

**We also checked for a downside.** For hospital stays for any reason, the raw gap was 1.1 more per 100. Survey weighting alone gave 0.6 more. Balancing the measured differences pushed that to 13.0 more. The gap remained positive in every check that removed one starting year. The adjusted gap against lisinopril was in the other direction, −6.2 (−14.1 to +1.7). These were secondary checks with overlapping people. They do not establish harm or benefit.

## What was gained and lost?

We started with 205 people on losartan and 149 on one of seven alternatives. The earlier [stair question](../daily_function/README.md) required normal stair ability at the outset. Removing this requirement increased the number on valsartan from 31 to 75. Combining the alternatives brought that to 149. None of the seven reached 100 on its own. We followed 183 and 138 people through all five interviews. These adults were at least 40, with high blood pressure and a report of chronic bronchitis or emphysema. Of them, 96 and 75 reported emphysema. Only 125 and 114 had a usable current smoking response in interview two. Of these, 29 and 28 reported smoking. Past exposure, quitting dates and lung function remain uncertain.

When we left out valsartan, irbesartan or olmesartan, too few people with an event remained for a reliable estimate. We could not estimate the primary comparison separately for either time period or among sustained users. Against lisinopril, the adjusted gap in linked hospital stays was −2.5 per 100 (−7.6 to +2.5). The next useful data would be independently recorded COPD admissions, smoking history and measured severity with comparable follow-up. We would keep this as a research question. The survey does not confirm prevention or lung repair.

## How to read the differences

A positive number means more people on the first medicine had the problem. The charts show the people counted in the survey. Adjusted percentages give more weight to people whose histories look similar across treatment groups. The intervals account for the survey design. The intervals are for individual comparisons. We also checked how often a difference this large might appear across all 10 main comparisons. Only 2 had enough people, events and overlap to estimate a difference. None of the combined groups met all our criteria. A missing result tells us we do not have enough information.

We used public [MEPS survey records](https://meps.ahrq.gov/mepsweb/data_stats/download_data/pufs/h257/h257doc.shtml) from 16 panels starting in 2008 through 2023. People were already taking medicines when the study started. [Prescription purchases](https://meps.ahrq.gov/mepsweb/data_stats/download_data/pufs/h248a/h248adoc.shtml) can miss nonprescription use or have masked names. We cannot tell exactly how much medicine anyone took, why they took it, how long they continued or which side effects they had. Differences in prior health, care, timing and loss to follow-up can change the estimate. These comparisons do not justify changing treatment, replace a missing lab result or test whether ParticleGAN predicts benefit.

## Audit the comparison

* [Selection and decision rules](https://github.com/difflabai/copd-perturb-gan/blob/785767ea3ac3b6a9c322c876cf0988b9f70573f0/research/treatment/follow_up_groups/PLAN.md) · [Group counts committed before outcomes](https://github.com/difflabai/copd-perturb-gan/blob/8ae60d16a89e5179dedc8f97b5717b78eef19302/research/treatment/follow_up_groups/groups.csv) · [All main comparisons](results.csv) · [Planned checks](checks.csv)
* [Weight sensitivity](weighting.csv) · [Leave-one-out ranges](sensitivity.csv). We added these checks after seeing the results. They include balancing after equal starting weights and limiting weights to the 95th percentile within each group. We refit after removing whole survey panels or sampling clusters. We report only ranges and skip removals with fewer than ten events or nonevents on either side or poor overlap. These checks are descriptive.
* [Replay and source checks](REPLAY.md) · [Adjusted comparison code](effects.py) · [Study population](baseline.py) · [Outcome fields](followup.py)
