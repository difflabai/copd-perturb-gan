# Did more measurements give us a COPD lead?

**No. We found enough repeat measurements for 161 drugs, up from 124.** Only gemcitabine showed the gene change on every plate at two plausible concentrations. Growth fell sharply in other tests at nearby levels. We’d set it aside.

![Of 161 drugs, 14 passed on average, one held up on every plate at two levels, and none passed growth too.](../../../docs/repeat-levels.svg)

## Which results deserve a closer look?

| Drug | What looked interesting | Why we stopped |
| --- | --- | --- |
| [Gemcitabine](more_levels/external.csv) | All six combinations of four lower levels passed the gene check. | In PRISM, the corresponding cell readings were 8–13% of control. Near the lowest qualifying level, two other screens gave 66.5% and 65.1%. |
| Vildagliptin | Both averages passed at the selected levels. | One plate at the higher level went the other way. We also lack matched growth results. |
| Pioglitazone | Both averages passed at the selected levels. | Individual plates fell below the required change at both levels. Growth remains unknown. |
| Mirtazapine and flutamide | CellGemma placed both near the top. Later plates cleared the direct threshold. | The first reading went the other way at the lower level for each. |

Gemcitabine’s **selected** pair at 3.33 and 10 µM fell short. The four levels that worked in the wider search were 0.0285, 0.256, 0.769 and 2.31 µM. At 0.032 µM the [CTRP measurement](more_levels/external.csv) covered 549 cell lines and at 0.0316 µM the GDSC2 measurement covered 743. A strong gene signal in cells that stop growing can be misleading. Two other compounds, ifosfamide and fluorouracil, passed on average at a pair with two sources of growth support. Neither passed on every plate.

The [225-person BETTER-B trial](https://pubmed.ncbi.nlm.nih.gov/39265600/) in COPD or interstitial lung disease found no improvement in severe breathlessness with mirtazapine at day 56. More people reported adverse reactions. [Flutamide’s label](https://www.dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=0a905e25-42b6-4937-a689-f01a8f22e644) warns of severe liver injury. Neither signal justifies treatment here.

The next useful evidence would be a repeat in airways from people with smoking-related COPD, with measured local exposure, preserved viable cells and barrier function, and better mucus clearance. A patient study would need to show easier breathing, fewer flare-ups or slower loss of lung function with tolerable harms.

[Every selected pair](more_levels/chosen.csv) · [All alternatives](more_levels/every.csv.gz) · [Growth measurements](more_levels/external.csv) · [How often each check passed](more_levels/coverage.csv)

## What did we recover?

The first rule picked the two highest sufficiently different levels within a drug’s estimated free blood concentration. It did that **before** checking for repeats. A single reading at the higher level could prevent a comparison even if two lower levels had plenty of measurements.

We checked for repeats first in a [second analysis](MORE_LEVELS_PLAN.md). Using only the level, blood estimate and plate count, we kept the highest repeated level and the highest repeated level at most half that high. We preserved every original pair with enough measurements. That recovered **37 more drugs** for comparison. This was a check on existing data after seeing earlier results. We didn’t create new samples.

| Question | Count |
| --- | ---: |
| Drugs with two in-range levels before requiring repeats | 266 |
| Original pairs with repeat readings at both levels | 124 |
| Drugs with at least one in-range repeated level | 230 |
| Drugs with two qualifying levels after checking for repeats first | **161** |
| Passed both gene averages on that selected pair | 2 |
| Also passed on every plate and after solvent adjustment | 0 |
| Also cleared the growth check | **0** |

**What if we tried every available pair?** The chart at the top allows a drug to succeed on *any* pair. We found 922 in-range drug and concentration combinations with repeats among 230 drugs. From those we could make 2,377 pairs across 161 drugs. 14 drugs passed both averages. One passed every plate and solvent adjustment. No drug passed growth too. These comparisons overlap. Each drug counts once, even if many combinations succeed.

**How much is missing?** We had nearby growth measurements for both selected levels for 57 of 161 drugs. We required two distinct readings at or above 80% of control. 32 passed that check and 16 also had support from another screen. Allowing any pair raised those counts to 51 and 28. That is a coverage result, not a safety guarantee. Most growth data come from cancer cell lines. We used [PRISM](../wider_plates/PLAN.md) first and cross-checked [NCI and CTRP](../growth_panels/PLAN.md) and [Sanger GDSC](../growth_transfer/PLAN.md). We retained conflicting measurements and unknown values.

The blood estimates are screening limits. They don’t tell us the sustained unbound concentration in tissue or the free fraction in each lab. We kept the [parent identity and exposure rules](REPEAT_PLAN.md). We included research compounds and drugs outside the original product lists. The larger counts on this page do not replace the [original medicine decisions](../../../README.md).

## Does ParticleGAN help choose the next lab measurement?

**At one level we could test many more compounds.** The model and the direct average each found 2 repeat signals in ten. We still need to know whether the drug can reach that level and keep cells healthy.

We applied the [whole-lung difference between 111 people with COPD and 40 controls](LUNG.md), all former smokers to 24-hour drug measurements in A549 lung cells. We compared the average directly, the same compression without a generator, our [ParticleGAN 0.19.0 Unified v21 model](LABELS.md) and an equal mix. All used the same 765 genes. A larger score means gene activity shifted farther away from the reference disease or maturation pattern. Each drug got one chance at its highest repeated level up to 10 µM, even if it exceeded the exposure estimate.

Of 3,540 compounds, 390 passed the direct threshold on the remaining plates. Ten at random would find about 1.1. The top tenth includes 354 compounds. A rank correlation of 1 means the order repeats exactly, 0 means no consistent ordering.

| First-plate method | Hits in 10 | Hits in top tenth | Rank correlation | 95% range |
| --- | ---: | ---: | ---: | ---: |
| Direct average | 2 | 90 | 0.178 | 0.145–0.211 |
| Compressed average | 2 | 89 | 0.171 | 0.138–0.204 |
| ParticleGAN 0.19.0 | 2 | 88 | 0.172 | 0.139–0.205 |
| Direct + ParticleGAN | 2 | 89 | 0.176 | 0.143–0.209 |

The change in rank correlation for ParticleGAN versus the direct average was −0.007 (−0.016 to +0.002). We used 2,000 paired resamples of chemical groups, keeping the rankings fixed before resampling. The target is the direct score, which can favor the direct method. [Different targets and other thresholds](repeated/agreement.csv) are reported separately.

None of ParticleGAN’s first ten had a usable free blood estimate. Restricting the pool to 2,691 compounds with enough solvent controls changed the top ten and raised the count to nine repeats. All ten still lacked free blood estimates. Using the smoking-matched airway profile to predict the whole-lung result found zero in ten. Predicting its own airway score found one. These are different questions.

To avoid comparing a drug on an easy plate with one on a hard plate we also compared compounds at the same level on the same plates. Across 89,666 such comparisons in 225 groups (2,674 compounds), ParticleGAN got 55.2% of the order right, the direct average 54.8%. Each group’s weight was its number of compounds. Guessing gets 50%. The pairs reuse compounds. [Matched results](repeated/same_summary.csv) · [Every first choice](repeated/leaders.csv) · [Missing data and checks](repeated/support.csv)

## What if we haven’t measured the drug yet?

We gave [Google’s CellGemma](https://huggingface.co/google/cellgemma-e4b) the drug, exact chemical structure, concentration and starting cell patterns, including one from ParticleGAN. We used its probabilities for the first predicted gene going up or down, subtracting a blank. We scored the weaker of the two responses. An exact match here identifies a structure in the screen. It does not guarantee an available formulation or rule out overlap with CellGemma’s training data.

| Same drugs and concentrations | Drugs | Later positives | ParticleGAN on first plates, hits in 10 | CellGemma with ParticleGAN, hits in 10 |
| --- | ---: | ---: | ---: | ---: |
| [Original repeated pairs](repeated/cell_agreement.csv) | 123 | 5 | 0 | 2 |
| [After checking coverage first](more_levels/performance.csv) | 160 | 6 | 0 | 2 |

Here a hit only requires the direct score to clear the threshold at both levels on the other plates. It can fail the original plate or a growth check. The rank correlations after recovery were 0.188 (0.039 to 0.333) using first measurements and −0.069 (−0.209 to 0.089) with CellGemma.

Mirtazapine and flutamide placed third and sixth with CellGemma using the ParticleGAN profile. The direct and compressed versions also found two in ten. Among the 37 recovered pairs only gemcitabine met the later-plate threshold. It ranked 80th of 160 with CellGemma and 142nd with the first measured ParticleGAN score. One compound lacked an exact structure. Excluding all 16 choices that shared a plate across levels left the same two CellGemma hits in ten. [Every rank](more_levels/review.csv) · [All concentrations](more_levels/recovered.csv)

## Verify the numbers

We started with 19,732 drug and concentration combinations. After withholding development drugs and unresolved identities we had 15,244 combinations for 3,807 drugs, covering 36,732 drug, level and plate readings. The same physical plate can appear for several drugs. We used the same detection checks and hash order for every rule. First and later describe the split, not calendar order. Plates can share a cell line and lab. No extra patient or donor is implied.

We fixed the [thresholds](repeated/cutoffs.csv) on separate compounds. The original analysis has a [plan](https://github.com/difflabai/copd-perturb-gan/commit/d079bdb1d91e7180f0b984cfb8df3aed874308fd), [first-plate predictions](https://github.com/difflabai/copd-perturb-gan/commit/3f10c1da82ae66c72590c6be3b66bb4427d06d13), [CellGemma outputs](https://github.com/difflabai/copd-perturb-gan/commit/dd76da33e6a2ce69f9010d705a7fbfb04e296c26) and [results](https://github.com/difflabai/copd-perturb-gan/commit/0692764be2db48e70fe81d3a3d6a053d9745f487). The later [coverage plan](https://github.com/difflabai/copd-perturb-gan/commit/eb6ce2a8c1e62d606aa85a0022375f93f2c8112a) precedes the [recovered roster](https://github.com/difflabai/copd-perturb-gan/commit/d091fc3a72e8722349f011123417fc0a5743900f), [plate checks](https://github.com/difflabai/copd-perturb-gan/commit/2e237a54193c39eb245125a36e9f71e65d75bde4) and [additional model outputs](https://github.com/difflabai/copd-perturb-gan/commit/ef96146a6074564ab53de077997e5e5c61703d79). It is a sensitivity analysis, with the earlier results known.

Use the [project environment](../README.md) and set LUNG, BONE and NEURON to the three checkouts. For a full data replay, set LISTED and WIDE to the caches from [individual wells](../individual_wells/REPLAY.md) and [wider plates](../wider_plates/REPLAY.md), GEMMA to the [pinned local snapshot](https://huggingface.co/google/cellgemma-e4b/tree/6212145e0131d3744171739ea5232afc6aaa7c76) and CACHE to a private working directory outside the checkout. Run from this folder. The saved scores and measurements suffice for the checks before the blank line.

```sh
export PYTHONPATH="..:../trial_effects:$LUNG/research/treatment:$LUNG/research/treatment/trial_effects"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
python -B repeat_roster.py --check
python -B repeat_test.py --check
python -B repeat_checks.py --with-cell --check
python -B more_select.py --check
python -B more_checks.py --cell --check
python -B levels_chart.py --check
python -B -m unittest test_repeat_plates test_more_levels

python -B repeat_measures.py "$LISTED" "$WIDE" --check
python -B repeat_open.py "$LISTED" "$WIDE" --check
python -B repeat_cell.py "$GEMMA" "$CACHE/paired" --check
python -B more_cell.py "$GEMMA" --cache "$CACHE/recovered" --check
```

The last two commands rerun inference where needed on a fresh cache. The original and recovered comparisons share exact outputs when their inputs match. [Recorded settings](repeated/cell.json) · [Additional vectors](more_levels/cell.json)
