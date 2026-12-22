# Who left the study? The numbers behind the report

[What changed for the drugs](COMPLETION.md) · [How to reproduce this](COMPLETION_METHODS.md) · [All trial decisions](completion/review_queue.csv)

Of 103 fixed comparisons, 79 had usable registry counts. Published reports added 2. That left 22 without a comparable answer. A blank entry never counts as zero.

Reason for missing counts | Trials
--- | ---
No separate adverse-event reason | 14
Unmatched comparison | 7
No starters | 1

## Where the earlier flags missed a difference

Our earlier flags came from deaths, serious events or a recorded concern. Here we count trials with extra exits attributed to adverse events in the first group. The second set of rows requires even the low end of the 95% interval to reach the cutoff. These are prompts to look closer, including when the difference is uncertain.

Measure per 100 | Cutoff | Reached it | Flagged earlier | Missed
--- | --- | --- | --- | ---
Estimate | 1 | 16 | 9 | 7
Estimate | 2 | 5 | 4 | 1
Estimate | 5 | 0 | 0 | 0
Lower limit | 1 | 0 | 0 | 0
Lower limit | 2 | 0 | 0 | 0
Lower limit | 5 | 0 | 0 | 0

Trial | First drug | Extra exits per 100 (95% interval) | Missing earlier counts
--- | --- | --- | ---
[NCT02238483](https://clinicaltrials.gov/study/NCT02238483?tab=results) | AZD7624 | +3.62 (−2.55 to +10.20) | deaths

These are the comparisons newly flagged at two. A missing earlier count means that part of our rule could not fire. A dash in the last column means both numeric inputs were present. Check the [exact groups and periods](completion/outcomes.csv), [coverage with both inputs](completion/screen.csv), [registry-only comparison](completion/coverage.csv) and [additional sources](completion/published.csv).

## What happened to the original picks?

Each slot keeps the original drug and comparator. We counted it only if the earlier benefit rule passed and the upper limit for extra exits was below the cutoff. A failed benefit test or a lower limit at least as high as the cutoff is a miss. Other cases are unresolved. These checks do not account for all harms.

Selection | Slots | Earlier signals | Both at 1 | Both at 2 | Both at 5 | Unresolved at 2
--- | --- | --- | --- | --- | --- | ---
ParticleGAN | 3 | 3 | 2 | 3 | 3 | 0
Measured tissue | 3 | 2 | 1 | 2 | 2 | 1
Compressed tissue | 3 | 3 | 2 | 3 | 3 | 0
Largest trials | 3 | 3 | 2 | 3 | 3 | 0

See [every pick and trial](completion/picks.csv) and [how often two lists choose the same drug in the same trial](completion/overlap.csv).

## Can serious events tell us how many people will leave?

Each method estimates the difference between groups in people leaving per 100. Error is the mean absolute distance from the recorded difference, averaged first within each drug group. Smaller is better. Missed and false calls count trials at two extra exits per 100. A positive error gap favors the comparison method. The ranges resample drug groups with predictions fixed.

The full test held out 28 groups covering 59 trials. 5 trials reached two extra exits per 100. ParticleGAN did not meet the rule for further testing.

Method | Error | Missed | False calls | ParticleGAN error minus this error (95% interval)
--- | --- | --- | --- | ---
ParticleGAN | 1.657 | 4 | 2 | —
Guess zero | 1.639 | 5 | 0 | +0.018 (−0.211 to +0.295)
Nearby measured trials | 1.675 | 3 | 2 | −0.018 (−0.095 to +0.063)
Line through zero | 1.669 | 3 | 2 | −0.012 (−0.115 to +0.094)
Copy serious events | 3.120 | 2 | 9 | −1.464 (−2.260 to −0.728)
Line through generated data | 1.637 | 5 | 2 | +0.020 (−0.037 to +0.080)
ParticleGAN without added noise | 1.680 | 3 | 2 | −0.023 (−0.123 to +0.080)
Break training pairs | 1.678 | 5 | 0 | −0.022 (−0.245 to +0.237)
ParticleGAN seed 22 | 1.659 | 3 | 2 | −0.002 (−0.019 to +0.013)
ParticleGAN seed 251 | 1.654 | 5 | 2 | +0.002 (−0.013 to +0.019)
ParticleGAN at 750 steps | 1.646 | 3 | 2 | +0.011 (−0.004 to +0.027)
ParticleGAN at 1,500 steps | 1.645 | 3 | 2 | +0.012 (−0.021 to +0.048)

Test | Trials | Groups | ParticleGAN error | Lowest comparison error | Comparison
--- | --- | --- | --- | --- | ---
Half of training groups | 59 | 28 | 1.683 | 1.639 | Guess zero
All training groups | 59 | 28 | 1.657 | 1.637 | Line through generated data
Closer match in periods | 8 | 4 | 1.694 | 1.578 | Line through zero
Other periods | 51 | 27 | 1.694 | 1.662 | Guess zero
Inside training range | 56 | 27 | 1.599 | 1.596 | Line through generated data
Outside training range | 3 | 3 | 2.200 | 1.779 | Guess zero

The last four rows, where present, are subsets of the full test using the same predictions. Fewer than five drug groups gives too little information to judge performance. No observed large differences means we could not test the ability to catch them. See [the inputs](completion/pairs.csv), [estimates for each trial](completion/graded.csv), [all errors](completion/errors.csv) and [the effect of omitting each group from scoring](completion/omission.csv).

## Does matching group size help?

We also scored the same saved estimates where the serious-event and starting counts match in both groups. Equal numbers can still refer to different people or observation periods. This is an exploratory check made after inspecting the results.

Comparison | Trials | Groups | ParticleGAN error | Lowest comparison error | Comparison method | ParticleGAN misses
--- | --- | --- | --- | --- | --- | ---
All | 59 | 28 | 1.657 | 1.637 | Line through generated data | 4 of 5
Same group sizes | 33 | 18 | 2.048 | 1.974 | Guess zero | 3 of 4
Different sizes | 26 | 14 | 1.138 | 1.120 | Nearby measured trials | 1 of 1

[Group sizes and results for every method](completion/group_sizes.csv) · [Source counts](completion/outcomes.csv)

## Additional reports checked separately

These cases were already known when we tested the saved models. Their measured totals count in the trial review above. They never enter training or the main model score. All columns after the drug show differences per 100.

Trial | Drug | Serious events | Observed exits | ParticleGAN | Line | Nearby trials
--- | --- | --- | --- | --- | --- | ---
[NCT02459080](https://clinicaltrials.gov/study/NCT02459080?tab=results) | revefenacin | −1.98 | −5.41 | −0.23 | −0.38 | −0.41
[NCT02512510](https://clinicaltrials.gov/study/NCT02512510?tab=results) | revefenacin | +2.02 | +1.22 | +0.23 | +0.38 | +0.41

See the [additional test plan](COMPLETION_ADDITIONS.md), [published counts and time periods](completion/published.csv) and [estimates by split](completion/extra_predictions.csv).
