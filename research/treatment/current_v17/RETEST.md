# Would we spend twenty retests differently for COPD?

**ParticleGAN found 11 repeat signals in 20 choices. A simpler search found 12.** Acyclovir was the one ParticleGAN pick inside our blood exposure limit. It passed on both plates at 10 µM. The effect disappeared at all six lower concentrations.

![COPD repeat RNA hits in 20 choices. ParticleGAN 11, first reading 9 and fresh mixtures 12.](../../../docs/retest-picks.svg)

## What does this change for treatment?

**Acyclovir warrants a measurement check only.** The RNA scores were 0.077 and 0.110. At the same 10 µM level, the median cell count on five separate image plates was 87% of control. Two plates fell below 80%. The earlier growth panel had no nearby reading. In a [separate test of airway growth](../second_donor/PLAN.md) at 5 µM, neither donor showed increased growth. Replication at a second level in airway cells with preserved cell number and improved function, such as better mucus transport, would change the decision. We cannot infer easier breathing or slower loss of lung function here.

| Other candidate | Why it stopped |
| --- | --- |
| Mirtazapine | Both readings cleared at 0.0285 µM. The other levels fell short and we lack counts there. [BETTER-B](https://pubmed.ncbi.nlm.nih.gov/39265600/) found no benefit for severe breathlessness at day 56. |
| Bortezomib | The RNA signal held on three plates at 0.04 µM. Median cell count at 0.0412 µM was 8% of control and growth at 0.0391 µM was 42% across the panel. |
| Pantoprazole | The first and pooled follow-up passed. One plate scored 0.042, below 0.05. |

[Other concentrations for the consistent signals](retest/other_amounts.csv) · [Every compound, including missing results](retest/observed.csv.gz) · [The separate two-concentration decision](PLATES.md)

## Where do the candidates drop out?

We gave each compound one chance at a repeat measurement. We used the highest repeated concentration at or below the estimated free blood peak when available, otherwise the highest repeated concentration up to 10 µM. 274 were above the limit and 2,814 lacked a usable estimate. This larger set includes research compounds. Extra plates do not add patients or establish that a compound is available as a medicine.

| What we required | All concentrations chosen | Within the blood limit |
| --- | ---: | ---: |
| One compound, at least two plates | 3,310 | 222 |
| Follow-up RNA signal | 385 | 22 |
| First plate passed too | 107 | 4 |
| Every individual plate passed as well | 78 | 3 |
| Plus the blood limit and a clear growth check | 0 | 0 |

**An extra way to check low growth.** We found [cell counts from images](retest/count_check.csv.gz) for 668 compounds at a concentration within a factor of two. For 455 the older growth reading was missing. Of those, 87 raised a warning. Restricting those gaps to concentrations within 1% left **364 comparisons with 81 warnings**. We required at least two plates, a median count below 80% of the solvent control and a majority below 80%. The images are of A549 cells at 48 hours. Low numbers can mean slower growth or loss of cells. An unremarkable count cannot establish safety. We kept this [additional check](RETEST_COUNTS.md) separate and left all predictions fixed.

## How well did we choose twenty retests?

We asked which first measurements in A549 lung cells against the [lung difference in former smokers](LUNG.md) would predict a signal on other plates at 24 hours. We looked for a change in gene activity opposite the reference pattern. A hit requires the score of the average follow-up profile to exceed [0.05](repeated/cutoffs.csv). The first reading need not pass for us to request a repeat. This is a retrospective test on previously studied data.

| How we chose | Later hits in 20 |
| --- | ---: |
| Random choices, expected | 2.33 |
| First reading alone | 9 |
| Generated profile alone | 10 |
| First reading with solvent removed | 10 |
| Best starting mixture | 10 |
| Fresh random mixtures | 12 |
| Local changes to starting mixtures | 9 |
| ParticleGAN, count hits first | 11 |
| ParticleGAN, optimize overall ordering | 11 |
| ParticleGAN, optimize precision across the list | 11 |
| ParticleGAN without the ten full RNA inputs | 8 |
| ParticleGAN without the generated score | 7 |
| Always use the ParticleGAN proposal | 11 |

With five picks per group, ParticleGAN found 1, 3, 2 and 5 hits. 11 passed twice and 10 held on every plate. Two of the 11 carried a growth warning. Nine lacked that check. The two training seeds found 11 and 9 hits separately. A proposal displaced the starting choice in 4 of eight full-data fits. All 56 runs across training sizes and variants reached 1,200 steps.

**Data check.** Using a quarter, half and all training families gave 5, 8 and 11 hits. Given a hit and a miss in different families in the same group, the model put the hit first 62.2%, 64.5% and 66.2% of the time. More training helped. Dropping the generated score cost four hits in this run. The two seeds disagreed on whether the combined score beat the first reading, and fresh mixtures found more.

**How much could the answer move?** The full model ordered 66.2% of such pairs correctly. The 95% ranges were 63.1–69.5% by family and 58.7–71.0% by series. Its margin over the first reading ranged from −0.4 to +3.2 percentage points by family and −0.9 to +3.6 by series. The gain in hits ranged from −2 to +7 by family. Mean within-group rank correlation with the numerical result was 0.19. We resampled 2,000 times for each type of group and chose five again with predictions fixed. This leaves out variability in training. The [predefined test for a win](RETEST_PLAN.md) required two extra hits, gains for both seeds and a positive lower bound for ordering by both resamplings against each benchmark. [It did not pass](retest/decision.json).

[All methods and ranges](retest/summary.csv) · [Each group](retest/held_groups.csv) · [Every pick](retest/selected.csv.gz) · [Weights](retest/weights.csv) · [Model runs](retest/training.csv)

## How we separated data from implementation

1. **Hold out new experiments and drug families.** We kept 8,473 compound and plate measurements across 80 experimental series and 1,411 chemical families. We excluded [207 compounds](retest/excluded.csv) lacking a verified structure. For each of four test groups we excluded all its series and all its chemical families from training. We repeated those exclusions during training. A plate in the same series can share conditions with the first, so this tests repeatability within the study. Plate order follows a fixed hash. Follow-up here refers to a separate plate, regardless of time.
2. **Use all 978 measured genes.** Ten predictors use the full first profile. The remaining six use the direct, compressed, generated and solvent-adjusted readings, chemistry, and a fit using concentration and first score. The shared donor profiles are fixed. Each method ranks a known list. We use the other queries' scores to calculate percentiles without revealing their outcomes. No method sees a held family's later measurements in fitting.
3. **Make the search compete.** We ran ParticleGAN 0.19.0 Unified v21. We ranked 64 mixtures of the 16 inputs in training, learned from the best 24 and tried 24 new proposals per seed. Each must beat the starting winner on training data to replace it. We averaged the retained weights for seeds 22 and 251. Fresh and local mixtures got the same budget.
4. **Check the code with a known answer.** In a [shared artificial test](retest/synthetic.csv), an exact rule found 20 hits, the learned choice found 13 and averaging the 24 examples found 15. Shuffling training labels alone left four hits and the input scores still carry the planted pattern in the test set. With the test labels independently [shuffled 1,024 times](retest/synthetic_null.csv), the learned choice averaged 1.99 hits and 50.1% correct ordering. This checks the scoring code. All three projects reuse this one artificial example.

[Study locked](https://github.com/difflabai/copd-perturb-gan/commit/51a8bd5a27ba95f26b586ce1363f2bfed27c342f) · [Input record](https://github.com/difflabai/copd-perturb-gan/commit/824dbaa51c482725ea8497dc6bb5ea282238f777) · [Picks before evaluation](https://github.com/difflabai/copd-perturb-gan/commit/3a5876b0cbf55cc9c6229767e5457c623935e9fb) · [Results](https://github.com/difflabai/copd-perturb-gan/commit/ef0b5b5ea5e99e00f62107e36dabbe3f7f018cc9) · [Additional count plan](https://github.com/difflabai/copd-perturb-gan/commit/2fac35f0d1bd2f0a610729f2b3d2d1455ac61652)

## Reproduce the comparison

Use the [project environment](../README.md). Set LUNG, BONE and NEURON to the three checkouts. Run from this directory. For the full replay set LINCS to the [LINCS dictionary folder](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/lincs/REPLAY.md), IM to the [image archive](../image_counts/REPLAY.md), LISTED and WIDE to the [original](../individual_wells/REPLAY.md) and [additional](../wider_plates/REPLAY.md) well caches and XR to a private working directory. The first block runs from tracked inputs.

```bash
export PYTHONPATH="..:../trial_effects:$LUNG/research/treatment:$LUNG/research/treatment/trial_effects"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
python -B retest_control.py --check
python -B retest_null.py --check
python -B retest_chart.py --check
python -B -m unittest test_retest

python -B retest_roster.py "$LINCS/compoundinfo_beta.txt" --check
python -B retest_reads.py "$LISTED" "$WIDE" "$XR"
python -B retest_reads.py "$LISTED" "$WIDE" "$XR" --check
python -B retest_fit.py "$XR" --check
python -B retest_eval.py "$XR" --check
python -B retest_counts.py --check
```

For a fresh model comparison, add `--refit` to both the fit and artificial control checks. Each verifies its saved proposals.
