# Replay the three-way comparison

Use the [three project checkouts and Python environment](../mechanisms/REPLAY.md). Point `LUNG`, `BONE` and `NEURON` to the repository roots. The following replay reads the committed model scores, assays and draws. The joint graph uses the [neuronal training parents](https://github.com/difflabai/alz-perturb-gan/blob/research/treatment-focus/paper_watch/drug_screen/results/held_out_predictions.csv). No network request or GPU is needed to use the committed values.

```sh
cd "$LUNG/research/treatment/feedback"
unset PYTHONPATH
export MKL_CBWR=COMPATIBLE MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export LINCS="${LINCS:-$PWD}" BRIDGE="${BRIDGE:-$PWD}"
export TRIALS="${TRIALS:-$PWD}" MEDROOT="${MEDROOT:-$PWD}"
python -B membership.py
python -B -m unittest discover -v
python -B choose.py
python -B adjudicate_feedback.py
```

The cache variables are needed when importing the shared code. For the committed results they may point to empty directories. [Recreate the model inputs](../mechanisms/REPLAY.md) first to run fresh neural inference.

## Retraining and auditing

Run the following before choosing the settings to reproduce the proposal sets on the original environment. CPU math differences can change a trajectory. On a new platform keep that rerun separate from the reference. The code compares files by default. Append `--write` in an independent checkout to generate new files instead. The outcome comparison must come after all the selections.

```sh
for study in copd osteo alz
do
  python -B feedback_train.py "$study" --train
  python -B controller.py "$study"
done
python -B reproduce.py --extract
```

* [Membership](membership.csv) retains every study row with a shared chemical family key. Read the named target column to see the role of each row for that fit. Eligibility and overlap checks precede scoring.
* [Inputs and signed reward](fitness.py) use only the two source studies' outcome columns. For a given target the initial observations and frozen model scores are the only response information used at selection. The same compounds can play a training role for other decisions. Scientific interpretation remains retrospective.
* [Primary generator](feedback_train.py) and [controller configuration](controller.py) both use the released library. The input hashes cover row-ordered little-endian float64 settings before conversion to float32. An absent set after a retry has an explicit record in `draws/`. [Failure analysis](NUMERICS.md).
* [Selection](choose.py) records the settings and scores of every candidate in `history.csv.gz`, the source panel counts and the diversity of three-slot selections per source. The exact five target IDs are in the three `research/rounds/2026-12-13-feedback` directories. In `settings.csv`, w1 through w14 follow the [RNA order](../mechanisms/SEARCH.md), w15 is the initial measurement except for the previous RNA rule, and w16 weights similarity to prior selections.
* [Outcome comparison](adjudicate_feedback.py) records every measured result, choices, yields, overlaps and differences. For each pair, remove each observed hit family in turn with no replacement and compute the range of changed differences. Give one shared random sign to each family's paired difference and enumerate all sign combinations to show the two-sided tail. This describes sensitivity to concentration in a few families. Neither exchangeability nor a random sample of drug families is guaranteed. The uniform reference uses the hypergeometric distribution of five distinct compounds. Missing outcomes receive no success credit, with separate upper bounds. No multiplicity correction or clinical interpretation.

## Numerical checks and resampling

To check the [independent implementation](standalone.py) against its own saved inputs and results, run the following. The standalone CPU retraining command is optional and depends on the [linked arithmetic](NUMERICS.md).

```sh
python -B compare_runs.py
python -B stability_yield.py
python -B robustness.py
python -B frequency.py
python -B graph.py
python -B standalone.py "$BONE/research/treatment/feedback/standalone/reference-22.json" --train
```

`compare_runs.py` checks ordered inputs, hashes and selected IDs with no later target responses. `stability_yield.py` is a separate join. To create both sets of results from new runs, retain the original ordering and do not overwrite historical inputs. Each project has local decisions under `standalone/` and `stability/`. [Resampling](robustness.py) first replicates the control choices at 22 and 251. It then saves all new draws' selections as integer slots in `stability/picks.csv.gz`, with their per-task map in `stability/lookup.csv`. The shuffles permute source labels in blocks within each study, stage and family size. A seed offset of 27 controls these shuffles. A separate 13 controls matched Gaussian sampling. No re-estimation of target features uses later outcomes.

The [per-parent calculation](frequency.py) asks how much shared hit and warning credit changes if each family contributes zero in turn. It does not refill slots or fit another model. Check the signed differences against paired results. For bone, day 14 by itself is unresolved when MTS is adequate and ALP is unavailable. Those rows remain distinct from failure. The joint outcome can still fail at the initial measurement.

## Extension to 194 other compound–study entries

See the [question](extension/PROTOCOL.md) and [interpretation](extension/README.md). From the feedback directory the following commands validate all three [locked](extension/lock.json) selections and recompute their yields. No raw RNA or growth matrix is needed for this join.

```sh
cd extension
python -B -m unittest test_extension
python -B results.py
```

To rebuild the upstream inputs, prepare the [three assay panels and caches](../mechanisms/REPLAY.md), [PRISM files](../mechanisms/DOSE.md) and original controller settings first. Use the same environment variables and the secondary data directory from the dose comparison. From the extension directory run

```sh
python -B refit.py
python -B external.py
python -B select_extra.py
python -B external.py --data "$DATA/independent"
python -B results.py
```

The first external call uses only metadata. The second reads actual growth measurements. In a new study archive and commit the three sets of inputs, lookups and draws before reading those results. Use `--write` in a separate checkout to generate files, one step at a time. The commands here compare to committed results. Each index is local to a study and cohort. Integer slots are zero-based. The paired controls use the same 1,024 population IDs. Effects are full minus reduced for the two generated coordinates. Fixed rows in the scores table instead reuse the winning weights learned before the new RNA exclusions. No outcome from the designated target feeds into a controller choice for that target.
