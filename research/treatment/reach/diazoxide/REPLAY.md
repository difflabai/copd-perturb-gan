# Replay the diazoxide follow-up

Follow the parent [exposure analysis](../REPLAY.md) with the same three checkouts and environment variables. Set `LINCS` and `BRIDGE` as in that replay. With the committed data this verifies the tables based on individual donors and draws the figure.

```sh
cd "$LUNG/research/treatment/reach/diazoxide"
python -B -m unittest test_counts
python -B channels.py
python -B figure.py
```

## Full data

Use the [source manifest](../../../../data/sources.json) to populate `RAW` with the four atlas inputs, the Adams smoking supplement, the GSE171541 files and rhapsody label file under their local names. The [atlas hashes](../../cilia/atlas_cells.py) and manifest are checked before extracting counts. The [smoking comparisons](../../cessation/REPLAY.md), [primary growth screen](../../mechanisms/REPLAY.md) and `BRIDGE` expression cache from the parent replay supply the inputs to [series.py](series.py).

Set `CENSUS_PY` to the interpreter from the [second environment](../../cilia/census-requirements.txt). The first distal command creates raw comparison files in a writable data folder. Reuse the files from the [cilia analysis](../../cilia/README.md) if available. The second command re-reads the same public selection for a secondary same-cell check, verifying every aggregate against the earlier counts, the shape, dataset, version and selection digest. The source is the 2025-11-17 Census release. [Dataset details](distal.json)

```sh
python -B series.py "$DATA"
python -B cell_counts.py atlas "$RAW"
python -B cell_counts.py small "$RAW"
mkdir -p "$DATA/cilia"
"$CENSUS_PY" -B ../../cilia/distal.py "$DATA/cilia"
"$CENSUS_PY" -B distal_check.py "$DATA/cilia"
python -B channels.py
```

Use `--write` for new results in a separate checkout, except for the original distal extractor and plotting script which always write. [Plasma estimates](plasma.csv) use the two Cmax geometric means in Table 2 of the [crossover PDF](https://link.springer.com/content/pdf/10.1186/s41120-017-0013-x.pdf) (SHA-256 `c47a8355863d59490fc03576301a5d723204833193bbd786ba3142519a23f3f5`). Divide ng/mL by 230.7 for µM, then multiply by 0.10 for an upper estimate. The compiled value comes from [row 455](../reference.csv.gz). Run the highest eligible level and the highest at or below half of it through the same cutoff. Do not adjust these levels after reading the outcomes.

* [Atlas](atlas.csv), [smaller study](small.csv) and [distal series](distal.csv) retain donor, original exposure category, total counts, numbers of cells and separate transcript pair counts. Pool only within a cell type and donor. Each comparison uses the smaller of the two observed molecular totals. The [matched probability](channels.py) uses sampling without replacement and inclusion–exclusion for two transcripts. Sum probabilities across paired donors for an expected number of people.
* Same-cell sensitivity holds the observed counts of positive cells for each gene fixed within each donor. Conditional on random independent placement among n cells, two markers found in a and b cells share an expected ab/n cells. The product of each donor's hypergeometric probability of zero gives the cohort probability of no coincident detection under this assumption. This exploratory check quantifies sparsity only.
