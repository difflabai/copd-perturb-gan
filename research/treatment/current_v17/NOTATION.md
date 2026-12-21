# Can we trust the first four COPD picks?

**Only one of four kept its place on the shortlist.** Tiotropium went from first to last when we rewrote the same 25 molecules. **Revefenacin**, the only medicine to pass our [breathing questionnaire test](SECOND_GENE.md), missed all three lists. We would not choose what to study next from this ranking alone.

![Among 25 drugs, tiotropium ranked first, second and last under three equivalent spellings. Only umeclidinium stayed in the top four. Revefenacin ranked fifth, 16th and 14th.](../../../docs/notation.svg)

Using more precise arithmetic [didn’t fix the dose comparison](PRECISION.md). The same drug still changed rank.

## What went wrong?

A molecule can be written as text in more than one way. We checked the atoms, connections, charges and stereochemistry. We kept names, concentration, tissue and even the length in model tokens fixed. We gave the standard text and two rewrites to Google’s CellGemma with the same [ParticleGAN tissue profiles](RELEASE.md). Every repeat of the same prompt matched exactly. Changing the text changed the ranking of **all 25 drugs**.

* **Tiotropium** fell to 24th even when we changed only its own spelling. Our original [trial comparison](https://clinicaltrials.gov/study/NCT00528996?tab=results) lacked a usable statistical test. A model rank cannot resolve that gap.
* **Umeclidinium** stayed on all three lists. It missed the test for this specific trial. [Adding it to another inhaler](COMPARATORS.md) is a separate comparison.
* **Revefenacin** went from fifth to 16th or 14th. In the [three trials at the marketed strength](REVEFENACIN.md) more people assessed reported an improvement. Missing questionnaires limit the result.

## Did ParticleGAN cause the problem?

We ran **220 prompts twice** across 27 drugs from two overlapping searches and four tissue inputs, including blanks. This issue also affected the measured tissue and the compressed version of it. Each method could pick four drugs. The trial labels were known, and 16 of 25 were unresolved.

| Input to CellGemma | Picks shared by all spellings | Passes with usual text, A, B | Passes when averaging all three |
| --- | ---: | ---: | ---: |
| ParticleGAN | 1 | 0, 0, 0 | 0 |
| Measured | 0 | 1, 0, 0 | 0 |
| Compressed | 1 | 0, 0, 0 | 0 |

Averaging gave revefenacin 11th place with ParticleGAN. For a separate group of 17 drugs with [other trial outcomes](TRIALS.md), the original four ParticleGAN picks all passed. Text A found three passes, text B found two and averaging found just one. More prompts can make a choice worse. These are checks on a development set, with one new spelling per drug in each rewrite.

## Can we prevent this error?

A database can describe the same molecule starting from a different atom. Before calling CellGemma, [the new input check](notation_normalize.py) converts equivalent descriptions to a fixed form using RDKit 2025.09.6. It requires a separately verified reference and a full matching InChIKey, including stereochemistry. A salt, different charge, changed stereochemistry or unverified structure is not silently substituted. Supply the verified name and concentration separately. Do not use the check to collapse prodrugs, metabolites or distinct products.

We rebuilt all **324** input templates from the three spellings across all four profiles. [Every normalized input matched its original hash](notation/normalized.csv). The original inputs were already standardized. This gives us repeatable comparisons when we import the same drug from different sources. It does not make the model recognize equivalent molecules on its own. An identical prompt is not independent evidence.

## How to check the result

The [plan](NOTATION_PLAN.md), [three versions per molecule](notation/panel.csv) and [frozen orders](https://github.com/difflabai/copd-perturb-gan/blob/3e0ef93426791b19aaccf19ad09e0f9a83035b72/research/treatment/current_v17/notation/order.csv) describe the comparison. The test uses previously graded studies. We never chose a spelling because of its clinical result. [Every change](notation/swaps.csv) · [Individual ranks](notation/ranges.csv) · [All methods](notation/summary.csv) · [Safety flags and missing outcomes](notation/picks.csv) · [Differences allowing for unknowns](notation/paired.csv)

Use the [verified environment](RELEASE.md) and the frozen [CellGemma comparison](SECOND_GENE_PLAN.md). From this directory, run the archive checks with one thread per numerical library.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
python -B notation_panel.py --check
python -B notation_normalize.py --check
python -B notation_infer.py --check
python -B notation_rank.py --check
python -B notation_eval.py --check
python -B -m unittest test_notation
```

To repeat inference, supply the pinned local snapshot as the positional argument to the panel, normalization and inference commands. Add `--wheel "$W"` to the panel and inference commands. Use the [recorded numerical setup](notation/predictions.json) for exact agreement. The 1 µM comparison holds concentration fixed. It says nothing about exposure in patients.
