# Reproduce the tissue comparison

[Plan saved before joining the profiles](https://github.com/difflabai/copd-perturb-gan/commit/b20c12d85373727ad1d8cab1cbefc4fc2440610a) · [Input checksums](basis.json) · [Treatment and comparator counts](design.csv) · [All directions](results.csv)

Run from this directory with Python 3.11, NumPy 1.26.4, pandas 1.5.3 and openpyxl. The first commands check the archived results without source samples. The full replay checks the inputs before scoring. DATA and WELLS are paths outside version control.

```sh
set -e
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
sha256sum --quiet -c SHA256SUMS
python -B tissue.py --check
python -B disarm.py --check
python -B exposure.py --check
python -B -m unittest test_tissue
python -B ../../build.py --check
```

## Retrieve and score

The [bronchial downloader](../bronchial/download.py) checks GSE36221, GSE83233 and platform annotations. It also obtains two earlier culture tables unused here. For the independent comparison get the [GSE162120 counts](https://ftp.ncbi.nlm.nih.gov/geo/series/GSE162nnn/GSE162120/suppl/GSE162120_gene_NumReads.txt.gz) and [sample file](https://ftp.ncbi.nlm.nih.gov/geo/series/GSE162nnn/GSE162120/matrix/GSE162120_series_matrix.txt.gz). Place both and the pinned HGNC table in DATA. The values are fractional counts, not integers.

The first plan predates the tissue scoring. The [DISARM plan](DISARM.md) follows that scoring and predates joining the separate trial to any direction. The smoking comparisons come from three GEO series. Their repeated use of study sources is why we average them and test them together. We treat pairs of samples from the same person as one observation.

The earlier treatment templates have 859 common symbols with the trial. Normalize the six unit vectors on 861 genes before restricting the resulting score to the shared 859. Project the score off the two template vectors by QR decomposition and normalize again. No trial data enter these weights. [Template correlations](templates.csv) and [aggregate group differences](trial_effects.csv.gz) include no personal identifiers.

The primary test is the signed projection of treatment minus reference along a unit vector. The displayed alignment is that projection divided by the length of the centered change. The projection and alignment have different sampling distributions. We report the original randomized-label simulation as planned. The [exact test](exact.py) was added after seeing how close the result was. For each smoking group we enumerate all subsets of the observed treatment size, sort the differences in means and count combinations in both tails for their equal-weight average. We include ties within numerical tolerance. The test conditions on these complete cases, observed smoking groups and arm sizes. It assumes exchangeability within each stratum and does not recover missing outcomes.

For the separate exposure analysis see [sources and units](EXPOSURE.md). The concentration scenarios are ceilings. Measurements neither set a dosing schedule nor establish free drug in diseased airways.

For the [HGNC table](https://storage.googleapis.com/public-download-files/hgnc/tsv/tsv/hgnc_complete_set.txt) use the 12 December 2026 snapshot, SHA-256 `806c55f9a3527fe220c9d99846677181534529f1231c76e97c015eaa51b96eed`. The live file can change. For the matched plate comparison use the pinned `instances.npz` in WELLS from the [individual-well replay](../individual_wells/REPLAY.md) with the same repository environment variables. Match drug, concentration, plate and wells, and check the measured and generated scores against the archived table.

```sh
set -e
python -B ../bronchial/download.py "$DATA"
python -B tissue.py --data "$DATA" --check
python -B plate_transfer.py "$WELLS" --check
python -B disarm.py --folder "$DATA" --check
python -B exact.py "$DATA" --check
```

## Interpretation

* The [original screen](../repurpose/PROTOCOL.md) supplied the fixed measured and separate ParticleGAN directions. This comparison uses saved directions and fits no new model. The drug minus reference contrast is centered across shared genes. A positive score is its negative cosine with the disease or maturation direction. The original drug screen threshold is not calibrated to these samples.
* For each contrast we remove the gene making the largest absolute contribution to the centered numerator, then recenter the remaining genes. Each omission of a person or culture recomputes the mean change without that unit. Leave-one-out ranges do not supply a population interval.
* For studies of independent people, resample whole people 5,000 times and use 10,000 permutations of treatment labels, all with seed 20261217. Preserve pairs in crossover data and change the signs of complete paired differences under the null. Keep secondary checks descriptive. The interval on the cosine describes alignment. The permutation test is on the projection, which preserves the size of the change.
* The [recorded primary decision](decision.json) refers to the original score only. The common plan compares both directions, requires the primary measured projection to pass the permutation threshold and checks both signs under omission. Culture data cannot clear a human comparison. The practical aim is to keep breathing and daily activity from getting worse after smoking damage.
