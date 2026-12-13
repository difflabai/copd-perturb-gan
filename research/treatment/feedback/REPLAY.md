# Replay the three-way comparison

Use the [three project checkouts and Python environment](../mechanisms/REPLAY.md). Point `LUNG`, `BONE` and `NEURON` to the repository roots. The following replay reads the committed model scores, assays and draws. The joint graph uses the [neuronal training parents](https://github.com/difflabai/alz-perturb-gan/blob/research/treatment-focus/paper_watch/drug_screen/results/held_out_predictions.csv). No network request or GPU is needed to use the committed values.

```sh
cd "$LUNG/research/treatment/feedback"
unset PYTHONPATH
export MKL_CBWR=COMPATIBLE MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export LINCS="${LINCS:-$PWD}" BRIDGE="${BRIDGE:-$PWD}"
python -B membership.py
python -B -m unittest discover -v
python -B choose.py
python -B adjudicate_feedback.py
```

The two cache variables are needed when importing the shared forecast code. The replay above uses neither set of raw expression files. [Recreate the model inputs](../mechanisms/REPLAY.md) first to run fresh neural inference.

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
