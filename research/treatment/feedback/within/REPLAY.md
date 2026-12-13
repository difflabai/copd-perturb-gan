# Reproduce the matched-task comparison

Use the [feedback environment](../REPLAY.md), all three checkouts and the existing [RNA refit](../extension/README.md). No new foundation model weights or uncommitted assay data are required to reproduce this comparison from the frozen inputs. Set `LUNG`, `BONE`, `NEURON` to the corresponding project roots. Keep CPU math settings constant. Run from this directory.

```sh
unset PYTHONPATH
export LINCS="${LINCS:-$PWD}" BRIDGE="${BRIDGE:-$PWD}"
export TRIALS="${TRIALS:-$PWD}" MEDROOT="${MEDROOT:-$PWD}"
export MKL_CBWR=COMPATIBLE OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
python -B within_data.py
python -B -m unittest test_within
python -B within_choose.py --controls
python -B within_choose.py
python -B within_results.py
```

The scripts verify the stored values by default. To produce a separate set of artifacts use a fresh working tree and `--write`. Never write with `--controls`, which only tests the comparison workflow. Commit participant-free lists and their locks before scoring. This is a historical comparison. All biological outcomes had been examined before the protocol.

* [Data preparation](within_data.py) extracts only the previously added chemical families for the training and selection labels. The optimizer reads a dedicated `development.csv` from each project. The `test` rows have no attached later outcome. The `half` column is an indicator for the smaller initial training set. The initial examples in JSON are the top 20 in preference order.
* [Proposal generation](within_train.py) runs one fresh process per study, configuration and population. The primary uses the original ALZ recipe for 1,200 preference updates. The secondary uses the original game configuration. Both load the released wheel. [Numerical environment](../NUMERICS.md) and import order can change individual trajectories. To rerun training, insert the following commands after preparing the examples and before choosing. Preserve failed fits and retry records.

```sh
for study in copd osteo alz
do
  for method in game primary
  do
    for population in 22 251
    do
      python -B within_train.py "$study" "$method" "$population"
    done
  done
done
```

* [Selection](within_choose.py) verifies each draw against the hash of the corresponding 20 input vectors. The search table reports the number of distinct unordered sets of five on the selection and test panels. History records all initial and selection rewards. Loss of a generated input in a sensitivity row changes coordinates **after** selection. The `Other assays` rows reuse [earlier weights](../settings.csv) on the same refitted test features, wherever those fits succeeded.
* [Adjudication](within_results.py) refuses changes in the nomination tables, committed weights or inputs. A failed fit has no nominated list. Confirmed yield credits only measured hits. We use hits plus unresolved slots for a comparator's best possible total. Family sensitivity removes hit credit for each family in turn without replacing the compounds. The decision uses the highest comparator upper count across both populations. The separate distribution table includes the mean across **all** proposals for the same sampler, including the selected one. None was selected again on these outcomes.
