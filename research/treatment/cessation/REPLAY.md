# Reproduce the five airway comparisons

Use the [shared Python environment](../requirements.txt). Keep raw files off git. Define `DATA` as a local source directory. Place the [GSE37147 matrix](../decline/DATA.md), [GSE56341 matrix](https://ftp.ncbi.nlm.nih.gov/geo/series/GSE56nnn/GSE56341/matrix/GSE56341_series_matrix.txt.gz) and [GPL6244 annotations](https://ftp.ncbi.nlm.nih.gov/geo/platforms/GPL6nnn/GPL6244/annot/GPL6244.annot.gz) there. In a subdirectory called `cessation` place the following files without renaming them.

* [GSE83364 matrix](https://ftp.ncbi.nlm.nih.gov/geo/series/GSE83nnn/GSE83364/matrix/GSE83364_series_matrix.txt.gz)
* [GSE7895 matrix](https://ftp.ncbi.nlm.nih.gov/geo/series/GSE7nnn/GSE7895/matrix/GSE7895_series_matrix.txt.gz)
* [GSE11784 matrix](https://ftp.ncbi.nlm.nih.gov/geo/series/GSE11nnn/GSE11784/matrix/GSE11784_series_matrix.txt.gz)
* [GPL96 annotations](https://ftp.ncbi.nlm.nih.gov/geo/platforms/GPLnnn/GPL96/annot/GPL96.annot.gz) and [GPL570 annotations](https://ftp.ncbi.nlm.nih.gov/geo/platforms/GPLnnn/GPL570/annot/GPL570.annot.gz)

The readers check SHA-256. Use the included [dictionary](../decline/mapping.csv), [additional symbols](extra_symbols.csv) and [small airway symbols](small_map.csv). To rebuild them pass `--rebuild` to the inputs and replication scripts with the exact [HGNC snapshot](../decline/DATA.md) in the top-level data directory. Unique Entrez IDs are required. The 14 additional DGM records in GSE11784 have no intensity values in the matrix and different metadata. We verify and exclude them. Arrays were processed by the original investigators. We apply no cohort-wide outcome normalization.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B smoke_inputs.py "$DATA"
python -B cessation.py "$DATA"
python -B replication.py "$DATA"
python -B plot_airway.py
python -B -m unittest test_smoke
```

Add `--write` to the second and third commands to regenerate the results. The plot uses aggregate tables. The analysis reads the [four-fold RNA reconstructions](../current_v17/FULL_RNA.md) and uses [fixed project settings](../formulation.json). For direct and model vectors, scores are dot products with centered unit weights within a platform. The marker controls use positive weights as specified. Do not compare raw score units between platforms. No patient-level data need be shared.
