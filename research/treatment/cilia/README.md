# Can the models tell when basal cells become differentiated?

[Study design](PROTOCOL.md) · [Cell-type and depth comparison](TARGETS.md)

The first check changes how we interpret the [earlier inhibitor predictions](https://github.com/difflabai/alz-perturb-gan/tree/be5af47/research/treatment/ephx2). A second dataset showed detectable EPHX2 RNA in basal cells of all five COPD donors, with more in ciliated cells in each pair. These data cannot rank inhibitors. We are testing the transition itself against measured changes and independent donors.

## Reproduction

Use Python 3.11 with [the shared packages](../requirements.txt) and a second environment with [the Census packages](census-requirements.txt). Run from this directory. Set `LAB` to a directory outside the repository with the [basal matrix and GPL17692 mapping](../basal/README.md#replay). Put the [time series matrix](https://ftp.ncbi.nlm.nih.gov/geo/series/GSE5nnn/GSE5264/matrix/GSE5264_series_matrix.txt.gz) and [GPL570 annotation](https://ftp.ncbi.nlm.nih.gov/geo/platforms/GPLnnn/GPL570/annot/GPL570.annot.gz) in `$LAB/cilia` with the original filenames. Set `RAW` to the directory with the four GSE136831 supplementary files and Adams smoking table listed in [sources.json](../../../data/sources.json), using the local names there. Set `CENSUS_PY` to the Python executable in the second environment.

```sh
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B atlas_cells.py "$RAW" "$LAB/cilia"
"$CENSUS_PY" -B distal.py "$LAB/cilia"
python -B target_check.py "$LAB"
python -B -m unittest test_cilia
```

[Aggregate file digests and Census citation](counts.json) · [Census donor counts](rustam_subjects.csv) · [Frozen depth rules](DEPTH.md). The first extractor streams the complete triplet table. The second uses all 13,825 eligible cells from 14 donors in the fixed [Rustam dataset](https://cellxgene.cziscience.com/collections/4f30b962-d49b-4624-a233-64f048cf8632). Both save counts locally. Grouping, normalization and uncertainty estimates use donors as units.
