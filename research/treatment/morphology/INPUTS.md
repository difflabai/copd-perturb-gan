# Frozen image inputs

All measurements in this folder derive from the public [JUMP Cell Painting dataset](https://registry.opendata.aws/cellpainting-gallery/) and the three named disease libraries. [Source documentation](https://broadinstitute.github.io/jump_hub/howto/notebooks/11_retrieve_profiles.html) and [data paper](https://www.biorxiv.org/content/10.1101/2023.03.23.534023v3.full). Attribution to the JUMP consortium. The profiles and metadata are public under [CC0](https://creativecommons.org/publicdomain/zero/1.0/).

* Use 737 corrected features in the 803,853 rows of COMPOUND v1.0. In addition to this prespecified archive, apply a seven-source restriction as a sensitivity test following the paper's choice of centers. Retain 2, 3, 5, 6, 8, 10, 11, with the same two-well minimum. This removes centers from the aggregates after the released normalization. The paper's upstream processing and file differ. Keep both results.
* A source and plate together identify a control block. Queries matched 293 distinct perturbations across the three projects including extra lookups. Of the 107,956 selected wells, 93,552 were same-plate DMSO controls. All 293 compounds had ≥2 usable wells in the primary archive. One repeated control has over 6,000 wells. Each parent has the same weight regardless of repeats.
* [coverage.csv](coverage.csv) records structures, matches, exclusions and control counts. An exact key is only a match of recorded information. The library contains 115,794 keys with the unspecified second block, one other key and one missing key. We cannot verify the compound, formulation, stereochemistry or active exposure in a well from these records. The exact-only sensitivity restricts both training and evaluation.
* [vectors.csv.gz](vectors.csv.gz) and [seven.csv.gz](seven.csv.gz) are average image changes after subtracting mean DMSO per plate. [wells.csv.gz](wells.csv.gz) identifies the contributing wells. Pairwise agreement uses the mean cosine over distinct wells for each perturbation. Length is the norm of the average change. Cosine zero is used for a zero vector. Agreement does not indicate disease benefit.
* Rows called comparison cover additional treatment questions. They enter neither the training set nor the scored panel unless independently eligible by the original disease registry. Use them only to see what a model would report. No “comparison” observation receives extra weight.
* The models use a five-choice budget throughout. Ranks use the same intervention pool within a comparison. Restricting the pool changes both the available labels and the training families. The held-family mean can vary across test compounds. It controls for prediction error, and its ranking can even move in the wrong direction because a family was removed.

## Reproduction

The committed profiles are sufficient for fitting. To regenerate them use Python 3.11 and [the pinned dependencies](../requirements.txt). Point BONE and NEURON at the osteoporosis and Alzheimer’s treatment worktrees, respectively. Run from this directory. [profiles.py](profiles.py) checks all three file hashes, including the unversioned control table. It verifies the outputs in all three working trees unless given `--write`.

```sh
mkdir -p "$JUMP"
curl -fSL 'https://cellpainting-gallery.s3.amazonaws.com/cpg0016-jump/source_all/workspace/profiles_assembled/COMPOUND/v1.0/profiles_var_mad_int_featselect_harmony.parquet' -o "$JUMP/compound.parquet"
curl -fSL 'https://raw.githubusercontent.com/jump-cellpainting/datasets/v0.11.0/metadata/compound.csv.gz' -o "$JUMP/compound.csv.gz"
curl -fSL 'https://raw.githubusercontent.com/jump-cellpainting/datasets/main/metadata/perturbation_control.csv' -o "$JUMP/perturbation_control.csv"
python -B profiles.py "$JUMP" "$BONE" "$NEURON"
```
