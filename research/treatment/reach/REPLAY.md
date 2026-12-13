# Replay the exposure review

Use the [three-repository environment](../mechanisms/REPLAY.md), including the LINCS Level 5 chemical perturbation matrix, compound and signature metadata, the writable `BRIDGE` cache and all three earlier `mechanisms` directories. Use the same [independent screen files](../mechanisms/DOSE.md#replay) under `$DATA/independent`. For the clinical comparison use [Sutherland et al., Supplementary Data 2](https://pmc-oa-opendata.s3.amazonaws.com/PMC10356841.1/41467_2023_40064_MOESM4_ESM.xlsx) in `$DATA/binding`. The [source notes](https://github.com/difflabai/alz-perturb-gan/blob/research/treatment-focus/research/treatment/plasma/DATA.md) cover provenance and the original work. No spreadsheet editing is needed.

With the committed exposure, growth and RNA tables the first block suffices. All calls verify reference outputs by default. Regeneration in another checkout requires `--write`. Use explicit repository paths for `LUNG`, `BONE` and `NEURON`.

```sh
cd "$LUNG/research/treatment/reach"
unset PYTHONPATH
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_CBWR=COMPATIBLE
export BRIDGE="${BRIDGE:-$PWD}" LINCS="${LINCS:-$PWD}"
export TRIALS="${TRIALS:-$PWD}" MEDROOT="${MEDROOT:-$PWD}"
python -B -m unittest test_review
python -B review.py
```

For raw sources point `BRIDGE` and `LINCS` to writable cache and L1000 directories before running these additional checks. The first expression extraction verifies the full 36 GB input and stores a local compressed copy of the selected measurements. Subsequent checks reuse this cache.

```sh
python -B peak.py "$DATA/binding"
python -B activity.py "$DATA/independent"
python -B levels.py --source
python -B levels.py
python -B review.py
```

* [Structure and exposure checks](peak.py) use the existing clinical source code in a separate Python process to avoid module name collisions. `reference.csv.gz` retains source row IDs and reasons for exclusion. `exposures.csv.gz` includes unmatched parents. The clinical reference contains different treatment regimens. The reference column called `any` in result tables means no plasma limit.
* [RNA calculation](levels.py) preserves source signature IDs and the score at each positive concentration ≤10 µM. Compare all held 10 µM rows with the earlier study-specific measurements, and recompute each training cutoff. The [array digest](hash.json) covers uncompressed row-major float32 input in signature-ID order on the original 978 landmark genes. Counts of signatures or conditions are not counts of people.
* [Growth check](activity.py) uses the original 19Q4 STR verification, deduplication and row selection across all eight anchors. `growth_links.csv.gz` includes historical columns flagged by the source code. `growth.csv.gz` retains the preferred measurements.
* [Outcome checks](review.py) keep missing exposure, an absent second concentration and missing growth measurements visible. A measured threshold crossing is a descriptive finding. No training family or second concentration contributes new subjects. This follow-up never changes an archived leaderboard.
