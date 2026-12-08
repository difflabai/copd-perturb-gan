# Do individualized walking targets translate into more daily activity or fewer symptoms?

In the six-month INTAR-Step randomized trial, adding a pedometer and an individualized target to encouragement increased measured daily steps relative to encouragement alone. The estimated between-arm shift was **+640 steps/day** (95% CI +21 to +1,060). The primary outcome was target attainment: 20/38 with the program and 12/35 with encouragement reached their target, a difference of 18.3 percentage points (95% score interval −4.3 to +38.4; the authors' Fisher p = 0.157). The trial estimated a zero-point difference in change on the COPD Assessment Test (CAT, 95% CI −3 to +1). No reported adverse event was attributed to the intervention. [Trial, tables 2–4](https://doi.org/10.2147/COPD.S550846) · [Randomized comparison and missing-outcome bounds](trial_review.csv)

The comparator matters when choosing the program. In a separate 152-person trial, adding weekly pedometer targets to an eight-week supervised pulmonary rehabilitation program did not improve the primary measure of time spent in moderate-intensity activity. INTAR-Step tested the addition to encouragement alone. [Randomized pulmonary rehabilitation comparison](https://pubmed.ncbi.nlm.nih.gov/27911566/)

## What the targets asked people to do

The target incorporated current steps and a reference value based on age, breathlessness and inspiratory capacity. Among the 24 treated participants with exact, paired public records, **seven were assigned their existing step count**. One maintained or exceeded that target at six months, and none gained 600 steps/day. These seven started at a median of 5,382 steps/day, compared with 2,571 among the 17 given an increase. Ten of those 17 gained at least 600. This comparison cannot establish what a higher target would do for a person assigned maintenance. The distinction matters when a program counts success at the prescribed target as evidence of increased activity. [Baseline and target](baseline.csv) · [Measured outcomes by target](clinical_outcomes.csv) · [Trial data and variable definitions](https://doi.org/10.5061/dryad.v41ns1s6c)

Of the 24, 12 reached their assigned target, 10 gained at least 600 steps/day, and six gained at least 1,100. Nine both reached their target and gained at least 600. None of the ten gainers also improved their CAT score by at least two points. Five had a CAT score at least two points worse, and two improved on a separate breathlessness scale (mMRC). The records cannot attribute anyone’s worsening symptoms to walking. The step cutoffs come from rehabilitation studies, and two points is an established CAT change threshold. [Paired six-month records](six_months.csv) · [Step-count study](https://doi.org/10.1371/journal.pone.0154587) · [CAT change study](https://pubmed.ncbi.nlm.nih.gov/24621681/)

![Measured daily steps and COPD Assessment Test change for the 24 treated participants with exact pairs](walking_and_symptoms.png)

## Could the model prioritize a progress review?

We trained 16 ParticleGAN fits using baseline steps, the prescribed increase and six-month change. Each of four folds reserved six whole people. For each held person we estimated the probability of gaining fewer than 600 daily steps. This retrospective comparison uses the exact training and prediction records in the same treated cohort. The four-fold procedure, comparator rules and operating threshold were committed in advance; individual predictions were pushed before evaluation. [Protocol](PROTOCOL.md) · [Frozen individual predictions](forecasts.csv)

| Rule for eight review appointments | Observed shortfalls found, out of 14 | Mean absolute change error, steps/day |
| --- | ---: | ---: |
| Smallest prescribed increase first, forecast the assigned target | 7 | 1,015 |
| ParticleGAN, final two-seed ensemble | 6.4 | 1,572 |
| Logistic risk ranking and ridge change estimate | 5 | 1,171 |
| Equal priority, predict no change | 4.7 | 1,138 |
| Lower baseline steps first | 4 | — |
| Three nearest measured training profiles | 4 | 1,288 |

Ties share appointments. The model found 0.6 fewer shortfalls than the target-increase rule (paired participant-bootstrap 95% interval, 3 fewer to 1.1 more). Its mean squared probability error was 0.420, versus 0.223 for logistic regression. The primary test required two additional shortfalls over every simpler comparator with a positive lower bound for each. Fresh draws exchanged no appointment weight. The data favor checking what the assigned target asked for and recording symptoms directly. Whether an extra coaching visit helps remains unmeasured. [All model outputs](model_results.csv) · [Paired comparisons conditional on frozen fits](paired_yields.csv) · [Independent draws](fresh_inference.csv)

## How far the records reach

The five-site Japanese trial randomized 41 and 39 people; 38 and 35 contributed final activity outcomes. Seventy-six of 80 participants were men. In the 24 modeled records, smoking exposure ranged from 15 to 114 pack-years and baseline FEV₁ from 28.6% to 91.4% predicted. Cessation status was unavailable in the paired tables. Dryad's complete download was unavailable in this run. Its public previews supplied 24 usable baseline and final pairs, all treated, plus final step counts for all 38 measured treated participants. The ordered preview is a convenience sample. The authors removed the intermediate-visit file from the current release; we used the two current visits. [Source and access path](source.py) · [Dryad release and change log](https://doi.org/10.5061/dryad.v41ns1s6c)

The other 14 measured treated participants include eight who reached their assigned target. At most **nine of all 38** can have both gained 600 steps/day and improved CAT by two points. The published median gain was only 350 steps/day, so at most 19 of 38 gained 600. Ten known gainers lacked the CAT improvement. The lower bound is zero. If both outcomes were present in all three missing treated participants, the upper bound becomes 12 of 41. This bound does not depend on reading the figure. [Calculation](trial_review.csv)

We checked whether Figure 3 could recover gain counts in both arms. It draws paired trajectories, but several overlap. Automated line detection found distinct candidate segments within 143 steps at both endpoints for all 24 exact pairs; apparent gain errors reached 142 steps. The candidate list contains more lines than participants. We therefore used a linear program to bound counts using nine central image slices, allowing overlapping paths and 200- or 300-step error. Both margins, combined with the published quartiles and medians, allow **11–19 of 38** treated and **8–17 of 35** control participants to have gained 600. The corresponding randomized-denominator bounds are 11–22 of 41 and 8–21 of 39. These ranges depend on the straight-line rendering and chosen error allowances. They leave the between-arm difference in the fraction of individual gainers unresolved. [Digitization check](plot_validation.csv) · [Bounds](trial_gain_bounds.csv) · [Published figure](https://pmc-oa-opendata.s3.amazonaws.com/PMC12746748.1/COPD-20-4103-g0003.jpg)

## Reproduce

The model uses the current PyPI release, ParticleGAN 0.16.2, and the identical ALZ Unified v17 specification. Both variants reproduced identical arrays at matched fold and seed. The 16 fits reproduced from scratch. Run from this directory with the project environment and Poppler's `pdfimages`. These commands compare regenerated artifacts with the archive.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
cache=/tmp/copd-activity-targets
python -B source.py "$cache"
python -B fit_targets.py --jobs 8
python -B forecast.py
python -B score.py
python -B replay.py
python -B figure.py "$cache"
python -B bounds.py "$cache"
python -B trial.py "$cache"
```
