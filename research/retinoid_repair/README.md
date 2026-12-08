# Can the model distinguish retinoids well enough to prioritize a COPD repair experiment?

**None of the six retinoids qualified.** In four held-out lung cell-line experiments, the source mean for the same compound identified the correct library label three times. ParticleGAN identified it once. The model produced nearly identical gene-response directions for all four training labels. In a separate run on COPD capillary profiles, 16 of 42 CellGemma prompts returned the required 32 unique signed genes. The decision rule, both model settings and every raw completion are archived. [Protocol and short-output amendment](PROTOCOL.md) · [Decisions by molecule](decisions.csv)

## What transferred to drug-exposed cells?

We trained four ParticleGAN models on 36 paired LINCS experiments from 18 nonreserved cell lines. They supplied 30 drug-by-line observations. Each compound contributed 3–16 source lines. Training used all 1,619 genes seen in those responses. The four source-only principal components captured 30.1% of their variance. A549, HCC515 and MCF7 supplied no genes, feature selection, training samples or model settings to the fits. The release was ParticleGAN 0.16.2, verified against the current PyPI wheel. The recipe, primary and challenger settings, update count, seeds and sampling jitter came from the shared ALZ Unified v17 specification. [ALZ formulation](../replication_priorities/inputs/formulation.json) · [Fits](fit.py) · [Source data manifest](../../data/sources.json)

| Held-out lung response | ParticleGAN | Mean for the same compound | Same mean projected onto four components | Mean pooled across drugs |
| --- | ---: | ---: | ---: | ---: |
| AM580 · HCC515, 24 h | 0.090 | 0.148 | 0.184 | 0.141 |
| Isotretinoin · A549, 24 h | 0.031 | 0.045 | 0.044 | 0.068 |
| Retinoic acid · HCC515, 6 h and 24 h | 0.127 | 0.164 | 0.143 | 0.076 |
| **Mean across three labels** | 0.083 | 0.119 | 0.124 | 0.095 |

Scores are cosines between the forecast and the signed gene sets measured after drug exposure. A score of 1 means the directions agree exactly, and 0 means they are perpendicular. Experiments were averaged within cell line, then lines within drug, then drugs. The final ParticleGAN forecast averaged seeds 22 and 251 at 3,000 updates. For either seed, the primary and challenger settings gave identical final forecasts. The highest single earlier checkpoint scored 0.104 on lung responses. In the secondary breast line, MCF7, the model scored 0.129 across four labels versus 0.112 for the pooled mean and 0.083 for the matched-compound mean. [All 19 held-out experiments](line_scores.csv) · [Both settings and learning curves](model_scores.csv)

**The drug label barely affected the fitted model.** All six pairwise cosines between its four final drug forecasts exceeded 0.9999998. The same-compound source means ranged from 0.032 to 0.161 across those pairs. Even after projection onto the identical four components, the source means ranged from 0.229 to 0.880 and scored highest in the primary lung comparison. The four-way label check is descriptive. Two of the four lung records are time points on the same retinoic-acid exposure, and the library uses both “tretinoin” and “retinoic acid.” We preserved those names because the source keys do not document the stereochemistry of the latter experiments. [Pairwise forecast directions](between_drugs.csv) · [Rank in each experiment](label_retrieval.csv)

## What happened on human capillary profiles?

CellGemma received six retinoid structures and a dimethyl sulfoxide reference at a common nominal 1 µM. The inputs were capillary-cell pseudobulks from three COPD lung donors, selected by cell count. The untreated comparison used six other COPD donors and four smoking controls in the same cohort. The three source donors contributed 11/14, 5/14 and 0/14 complete forecasts. The short generations explicitly ended, some after two genes. All 14 assignments for the third donor reproduced on a second GPU. Model seeds, cells and repeated runs do not add donors. [Donor split](donors.csv) · [Raw outputs](predictions/) · [Lengths for all 42 prompts](prefix_lengths.csv)

No drug had all six full forecasts, so a complete CellGemma consensus could not be scored against a measured lung exposure. On the two usable donor/seed comparisons each for AM580 and isotretinoin, neither exceeded the solvent prompt on alignment toward the smoking-control profile. Adapalene exceeded it in two available pairs and lacked an exact-name lung exposure in these libraries. Palovarotene exceeded it in one of two, also without a matching lung measurement. Blank fields in the decision table mean the comparison was unavailable. [Paired comparisons and donor omissions](donor_scores.csv) · [Compound decisions](decisions.csv)

These are sparse RNA signatures from cancer cell lines and a cross-sectional comparison of untreated capillary cells. The prompting concentration also differs from the held-out library dose labels of 10 and 40. Neither dataset measured drug exposure, toxicity or recovery in COPD capillary cultures. An experiment that would change the treatment decision needs a drug-versus-vehicle comparison in independent COPD endothelial donors, a pre-treatment functional deficit and subsequent vascular or barrier recovery with preserved viability. The inference results give no reason to choose one of these retinoids for that experiment. [GSE173896](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE173896) · [Structures and PubChem identifiers](panel.json)

## Reproduction

Install the repository requirements in Python 3.11. The GPU run used an RTX A6000, PyTorch 2.14.1 with CUDA 13.0, Transformers 5.25.1 and bitsandbytes 0.50.2. For CPU-only rescoring, supply the two pinned LINCS GMT files to the following commands. The saved capillary pseudobulks, reference gene names, outputs and weights are sufficient. Execute from this directory. [Requirements](../../requirements.txt) · [Public inputs and SHA-256 digests](../../data/sources.json)

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python evaluate.py --raw /path/to/data/raw
for setting in primary challenger; do
    for seed in 22 251; do
        python fit.py "$setting" "$seed" --raw /path/to/data/raw
    done
done
```

Each fit checks the installed Python package against the current published wheel and verifies every saved array against an independent 3,000-update refit. To rebuild the capillary input, add the two pinned GSE173896 files to the raw folder and supply the pinned CellGemma snapshot. A fresh output directory forces generation. The original text remains available for exact rescoring on CPU. [Pinned checkpoint](https://huggingface.co/google/cellgemma-e4b/tree/6212145e0131d3744171739ea5232afc6aaa7c76)

```sh
python capillary.py /path/to/data/raw --snapshot "$snapshot"
python generate.py --snapshot "$snapshot" --out /path/to/fresh/predictions
```
