# Can a drug model find the measured quercetin response?

**No. Quercetin ranked sixth of eight at both generation lengths.** Keep it as a functional benchmark. An [independent readout in the paper](function/README.md) favors quercetin for barrier development in six COPD donor cultures. No model result here supports giving a different candidate priority over it.

[Barrier measurements](function/README.md) · [Array controls](checks/README.md) · [Trial brushings](brushing/README.md) · [Symptoms](brushing/SYMPTOMS.md) · [Comparison with decline](../decline/FOLLOWUP.md)

## What the models were asked to predict

The [design](PROTOCOL.md) fixed the question before we opened the numerical treatment responses. The paper's functional and selected gene results were known. We used eight treated and vehicle pairs of basal cells from people with end-stage COPD who had stopped smoking at least six months before collection. The eight healthy references were nonsmokers. Each fold held out two people per group. The control profile for CellGemma was the mean of the two held COPD profiles in [GSE137557](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE137557). No treated profile was included in its input. These are conditional forecasts given a baseline, and the generator never trained on those held donors.

We [committed the model predictions](https://github.com/difflabai/copd-perturb-gan/commit/144a3984575dd7d44af1a8d9c9faac625d1ba0ca) before checking the responses in [GSE253052](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE253052). Both series have 23,623 unique usable gene symbols and deposited intensities on a log scale. [Seven vehicle files](REUSE.md) are shared, leaving only one distinct array pair and too few folds to rerun the analysis after excluding reuse. Joint processing may couple samples. We count eight COPD donors in total.

## Agreement with the paired RNA changes

We compared the forecast with the measured change across 14,257 matched genes, averaging each donor's cosine and relative squared error equally. Smaller error is better. Predicting zero change gives error one. [All methods](accuracy.csv) · [Pair omissions](ranks.csv) · [Uncertainty](contrasts.csv) · [Pass criteria](passed.csv)

| Forecast | Mean cosine | Relative squared error | Donors beating zero on error |
| --- | ---: | ---: | ---: |
| Google CellGemma E4B, 320 tokens | 0.0102 | 1.00014 | 3/8 |
| Mean of all eight short predictions | 0.0117 | 1.00000 | 4/8 |
| CellGemma, 8,192 tokens | 0.0023 | 1.00588 | 0/8 |
| Mean of all eight long predictions | 0.0054 | 1.00368 | 0/8 |
| Mean response of six training donors | 0.7037 | 0.53786 | 8/8 |
| Ridge using six training donors | 0.7107 | 0.52046 | 8/8 |
| Same treated endpoint for everyone | 0.8413 | 0.31352 | 8/8 |

All [120 short](coverage.csv) and [120 longer](extended/coverage.csv) outputs reached the limit. The first 320 tokens repeated. For quercetin, recovering the same molecule across seeds rose from [2/12](retrieval.csv) to [9/12](extended/retrieval.csv). Its rank against the real response stayed sixth, ranging from fifth to sixth for the short forecasts and fourth to seventh for the long after leaving out each test fold in turn. We only have measurements for quercetin. A decoy scoring higher says nothing about its effect on barrier function.

The [external comparison](EXTERNAL.md) also missed. The measured LINCS direction for quercetin had cosine −0.0011 and ranked sixth among seven with coverage. That experiment used other exposures and cell lines. A cell-line profile by itself gives little guidance here.

The last three rows require prior treatment measurements. [Ridge improved](curve.csv) as the number of training donors increased from two to six, but its difference from the mean response was small and uncertain. The strongest rule predicts the same final profile for everyone and subtracts each person's vehicle. Because the measured change contains that same vehicle with a minus sign, this can succeed even without learning personal response. [Array processing and layout](checks/README.md) further limit the interpretation.

## What the disease models add

Under the [Alzheimer’s Unified v17 settings](../formulation.json) with ParticleGAN 0.18.0, we scored the observed treatment change against each healthy-minus-COPD training contrast. Across all 23,623 genes, mean cosine was [0.242 for separate fits, 0.236 for the direct mean and 0.085 for the conditional model](wider_observed.csv). The [separate fit's advantage](wider_differences.csv) was just 0.006 with four overlapping training sets. Predicting the disease difference on [held donors](../current_v17/FULL_RNA.md) had already failed the required accuracy test. The [short](wider_priorities.csv) and [long](extended/wider_priorities.csv) full-expression rankings put quercetin fourth on both direct and separate contrasts.

All eight treatment shifts had positive projection toward the healthy basal reference. Seven of eight moved **farther** from the overall healthy profile. This is possible when changes in other directions outweigh progress along one score. The [mean distance](distances.csv) rose from 72.6 to 91.3. The [independent Adams alveolar contrast](toward.csv) even gave the opposite sign for all eight. Reprocessing seven identical raw files also produced a positive projection in every case. The array plate column perfectly separates the two treatment groups. [Negative controls give mixed results](checks/README.md). We cannot tell how much of the drug alignment is technical.

For the next comparison require actual barrier or transport benefit in independent donors at a plausible active airway exposure with preserved viability and differentiation. A molecular resemblance alone does not establish tolerability, symptom relief or slowing of decline.

## Replay

Use [the pinned packages](../requirements.txt), the frozen Google snapshot specified in [the generator](../generate.py), and the saved fits and draws here. Put the original [untreated](https://ftp.ncbi.nlm.nih.gov/geo/series/GSE137nnn/GSE137557/matrix/GSE137557_series_matrix.txt.gz) and [treatment](https://ftp.ncbi.nlm.nih.gov/geo/series/GSE253nnn/GSE253052/matrix/GSE253052_series_matrix.txt.gz) series matrices in `AIR`. The platform command streams only the annotation prefix from GEO and verifies its SHA-256. Place the two L1000 files with the filenames and hashes in [sources.json](../../../data/sources.json) under `LIBRARY`. The vehicle command fetches the untreated CEL files. Run from this directory with Python 3.11 or later.

```sh
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B platform_table.py "$AIR"
python -B cohort.py "$AIR"
python -B vehicle.py "$AIR"
python -B learn.py "$AIR"
for option in "" "--long" ; do
    python -B predict.py $option
    python -B benchmark.py "$LIBRARY" $option
    python -B benchmark.py "$LIBRARY" --separate $option
    python -B wider.py $option
done
python -B evaluate.py "$AIR"
python -B wider.py --outcomes "$AIR"
python -B -m unittest test_basal
```

[Separate-model checks](../current_v17/SEPARATE.md) · [Full reconstruction](../current_v17/FULL_RNA.md) · [Technical checks](checks/README.md#reproduce-the-checks) · [Function](function/README.md#replay)
