# How to reproduce the other cell tests

This is a retrospective comparison. The [rules](PLAN.md), [crosswalk](mapping.csv) and any new lists were committed in [c3ff62f09](https://github.com/difflabai/copd-perturb-gan/commit/c3ff62f0946282cbb5f3dab5f2bf775a649493de) before joining the results. Some earlier model work used the same data. A new comparison of existing labels cannot be counted as fresh evidence of generalization.

## Where the data come from

The [airway study](https://doi.org/10.1242/jcs.263487) reports the two donor readings in [Table S2](https://pmc-oa-opendata.s3.amazonaws.com/PMC12045047.1/joces-138-263487-TableS2.xlsx). To verify [donors.csv](donors.csv) against the spreadsheet, install openpyxl 3.1.5 and run `python3 measured.py --pcl /path/to/TableS2.xlsx`. The script checks the original bytes against SHA-256 `5af0b1a07ccc12df5507c071bb1b0b1ee1c8106402d749ba28ff14336136afad`. The [earlier growth analysis](../growth/observed.csv) supplies the repeat experiments. The [other panel](../airway/complete.csv) has two drug levels in one donor. Never count them as two donors.

We match the full parent InChIKey. The name alone is insufficient. See [mapping.csv](mapping.csv) for entries kept apart and [cells.csv](cells.csv) for the readings. One compound can appear in several panels or at several levels. The [unique product rows](lookup.csv) count each accepted ingredient once in this project. The [panel totals](counts.csv) should not be added together.

## Interpret the comparisons

* [comparison.csv](comparison.csv) uses the [product blood estimates](../plasma_review/current.csv) and [other compound estimates](../wider_plates/drugs.csv.gz). We check the smaller and larger positive estimates separately. An upper bound alone can rule out a concentration but cannot put one in range. Nominal culture concentrations and free blood peaks are different quantities. These checks do not show how much drug reaches the tissue, for how long, or whether it is safe.
* Find the closest gene concentration within a factor of 1.25. Show the closest repeated one separately. A blank means the comparison is unavailable. Keep gene and cell outcomes separate. There is no imputation. Read [the plate analysis](../individual_wells/README.md) for the comparisons to controls.
* [benchmarks.csv](benchmarks.csv) gives the denominator for each planned comparison. [eligible.csv](eligible.csv) reports prior use in RNA or tau work. [methods.csv](methods.csv) and [differences.csv](differences.csv) use the saved rankings, [within-family comparisons](../shared_tests/REPLAY.md) and Holm correction across 64 contrasts in one panel. No models are refitted.

## Run offline

From this directory, use Python 3, RDKit 2025.09.6 and NumPy 1.26.4. The original external files above are optional for checking the transcription.

```sh
sha256sum -c --quiet SHA256SUMS
python3 -B register.py
python3 -B measured.py
python3 -B link_cells.py
python3 -B rank_cells.py
python3 -B lookup.py
python3 -B -m unittest test_cells
(cd ../../.. && python3 -B research/build.py --check && python3 -B research/test_charts.py)
```

By default the scripts compare the calculated outputs with the saved files. The five table scripts accept `--write` for an intentional rebuild. Preserve the original registration if changing the rule. The site builder renders the chart and links through [publish.py](publish.py). [Results](README.md)
