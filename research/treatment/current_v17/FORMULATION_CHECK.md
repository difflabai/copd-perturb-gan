# Would the new search have kept glycopyrronium?

**No. Glycopyrronium ranked 21st of 25 for four places.** We kept revefenacin this time. That brought our count to two favorable results in four picks, tied with using the measured lung data directly or simply choosing the biggest trials.

![Glycopyrronium ranked 21 of 25 with ParticleGAN v17 and 22 with v21. Of the five main methods, only trial size picked it.](../../../docs/formulation-check.svg)

**What we’d do.** Keep glycopyrronium in the comparison. [Four trials of the same powder inhaler at 26 weeks](MATCHED_EVIDENCE.md) tell us more about breathing and everyday life than its gene score. Check hospital stays and harms alongside symptoms. No evidence here shows repair of smoking damage.

## What did the four picks show?

Revefenacin and tiotropium passed the survey test. Umeclidinium missed it in this trial. Tadalafil was unresolved and needs a closer look at the reported deaths and their timing. [The trial review](RANK_TRANSFER.md) explains why a flag alone cannot attribute a death to treatment.

Glycopyrronium illustrates a problem with the one-trial rule. Its [selected study](https://clinicaltrials.gov/study/NCT01202188?tab=results) was unresolved for this test. [Six other results](PREFERENCES.md) favored it. The same medicine can do better on one schedule, or against one comparator, than another. We kept that missing result in the count.

## Did matching the Alzheimer’s settings help?

We used [ParticleGAN 0.19.1](RELEASE.md) for both runs. **v17 and v21 are settings inside the same release.** ParticleGAN estimated the gene pattern in tissue. We asked Google’s [CellGemma](SECOND_GENE.md) how each drug might change it. We ranked drugs higher when the prediction pointed away from the disease pattern. This could also reward undoing a useful response to damage.

For the first two controls we used the observed tissue directly or after reducing it to fewer dimensions. Both still use CellGemma. The last row uses only the size of the selected trial. That rule favors medicines that are already well studied. It cannot find a drug without a trial.

| Starting point | Picks in order | Favorable | Missed test | Unclear | Flagged |
| --- | --- | ---: | ---: | ---: | ---: |
| ParticleGAN v17 | umeclidinium, tadalafil, revefenacin, tiotropium | 2 | 1 | 1 | 1 |
| ParticleGAN v21 | tiotropium, tadalafil, umeclidinium, aclidinium | 1 | 2 | 1 | 1 |
| Measured tissue | ensifentrine, tadalafil, revefenacin, tiotropium | 2 | 1 | 1 | 1 |
| Compressed tissue | tiotropium, tadalafil, umeclidinium, aclidinium | 1 | 2 | 1 | 1 |
| Trial size | aclidinium, glycopyrronium, tiotropium, formoterol | 2 | 1 | 1 | 0 |

We used [one result per medicine](preferences/parents.csv) from its largest eligible trial, with the updated checks. A miss means the selected result did not clear our test. **Flagged** means we found a concern to check, including more people leaving because of adverse events. A flag can overlap a favorable result. We assigned these flags ourselves. They say nothing about a regulator’s review status.

**Changing the question and the score separately.** Changing only the question put revefenacin on the list but lost tiotropium. Changing only the scoring profile kept the old list. We needed both changes to retain both drugs. Neither reading of the additional scores rescued glycopyrronium. Using only the first gene put it 20th. Subtracting the response in reference tissue put it 13th.

**Blood pressure medicines.** One of 15 choices switched. With v17 the model favors losartan over lisinopril, the opposite of the v21 prediction recorded before we compared hospital stays. The clinical answer is still uncertain. We kept the [original prediction and patient comparison](BLOOD_PRESSURE.md) in place.

## How strong is the comparison?

These trials were already known. We saved the [plan](https://github.com/difflabai/copd-perturb-gan/tree/375c052ce5ac7917aa323c54d70fcd5c7f200f45/research/treatment/current_v17/FORMULATION_CHECK_PLAN.md) before training and the [predictions](https://github.com/difflabai/copd-perturb-gan/tree/d458a62350f002f0440d68e156e5a7bb79e1efea/research/treatment/current_v17/formulation_check) before joining outcomes. No result passed the [decision rule](FORMULATION_CHECK_PLAN.md) for a distinct advantage over both the measured data and the simpler choices.

| Input | Favorable originally | After checks | Favorable in two or more trials | Correct across families | Within a family |
| --- | ---: | ---: | ---: | ---: | ---: |
| ParticleGAN v17 | 1 | 2 | 2 | 12/18 | 2/6 |
| ParticleGAN v21 | 0 | 1 | 2 | 12/18 | 2/6 |
| Measured tissue | 1 | 2 | 2 | 10/18 | 4/6 |
| Compressed tissue | 0 | 1 | 2 | 13/18 | 3/6 |
| Trial size | 0 | 2 | 4 | 14/18 | 4/6 |
| Only the question changed | 1 | 1 | 1 | 12/18 | 2/6 |
| Only the scoring changed | 0 | 1 | 2 | 12/18 | 2/6 |

Each of the first three result columns counts drugs among 4 picks. The last two columns compare all pairs where one drug passed and one missed the selected test. They share drugs and trials. v17 beat the measured data across families in 10 of 12 checks leaving one family out. It never beat v21 on this check, and trial size alone got more pairs right overall.

[All rankings](formulation_check/ranks.csv) · [All shortlists](formulation_check/summary.csv) · [Family checks](formulation_check/drop_family.csv) · [Blood pressure choices](formulation_check/choices.csv)

## Did the tissue estimates improve?

We refit six whole-lung models. Between the two questions only 4 and 2 genes changed membership in the two 1,000-gene lists. The entries at 892 and 872 positions changed. These measurements came from mixed lung tissue. Neither cell composition nor smoking history can be separated completely by this test. All 33 new questions, including blanks, gave the same recorded predictions on repeat. These questions used drug names and structures at a nominal 1 µM. We subtracted the blank, used the first two prediction positions and balanced increases and decreases. A prompt concentration is no evidence of exposure in people.

| Tissue | Setting | 750 steps | 1,500 | 3,000 | Measured average |
| --- | --- | ---: | ---: | ---: | ---: |
| Lung | v17 | 1.006 | 0.980 | 0.975 | 0.880 |
| Lung | v21 | 0.945 | 0.942 | 0.905 | 0.880 |

Lower means closer to the difference observed in the held-out donors. We averaged predictions from two starts before measuring distance, then averaged distances over held groups. Only compare errors for the same tissue. **The training donors’ average was closer than either model at 3,000 steps.** Extra runs do not add people.

[Donors and distances](formulation_check/held.csv) · [Training curves](formulation_check/curve.csv) · [Question changes](formulation_check/prompts.csv) · [Repeat checks](formulation_check/diagnostics.csv)

## Repeat the checks

Use the [release environment](RELEASE.md) from this directory. Replay the saved predictions offline.

```sh
python -B formulation_infer.py --saved
python -B formulation_rank.py --check
python -B formulation_eval.py --check
python -B -m unittest test_formulation_check
```

To verify the saved fits and rerun CellGemma use the original lung data and lung profile cache as `$SOURCE` and `$CACHE`, a local copy of [the same CellGemma weights](https://huggingface.co/google/cellgemma-e4b/tree/6212145e0131d3744171739ea5232afc6aaa7c76) as `$GEMMA` and the released 0.19.1 wheel as `$WHEEL`. Retain the original training partitions. Access to the model and source data is separate from the public aggregate results.

```sh
python -B formulation_profiles.py "$SOURCE" "$CACHE" --wheel "$WHEEL" --check
python -B formulation_infer.py "$GEMMA" --wheel "$WHEEL" --prepare --check
python -B formulation_infer.py "$GEMMA" --wheel "$WHEEL" --check
```
