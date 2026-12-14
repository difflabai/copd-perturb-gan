# A second way to test the barrier and transport result in COPD

**Compare ACY-1083 with [CHEMBL5410192](https://pubchem.ncbi.nlm.nih.gov/compound/135320993), compound 21 from [this oxadiazole study](https://doi.org/10.1021/acs.jmedchem.3c01269).** They engage the same tubulin readout in bronchial cells at similar concentrations despite different chemistry and very different short enzyme results. This gives an airway lab a concrete way to check whether the published functional effect tracks HDAC6 engagement. Neither has demonstrated that it helps a person with COPD breathe or maintain activity. [Short note for a collaborator](share.md)

**[A check across all possible donor pairings](functional/README.md)** supports asking for replication. At the highest tested level, normalized transport rose from 8.7% to 72.7% of unchallenged control. The two lower levels delivered 9.6% and 24.7% of the largest gain, well below predictions based on the cell-line tubulin EC50. [Figure](functional/transport.png) · [Reading limits](functional/effects.csv)

The [CellGemma and ParticleGAN comparison](model/README.md) missed the largest step in transport. The measured cell contrast and simply ranking by increasing concentration both recovered the ordering. The predictions give no reliable way to choose a concentration for compound 21.

## What has actually been measured?

In [primary cultures from people with COPD](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0266310), ACY-1083 at nominal 10 µM reduced permeability in four donors and protected bead transport under TNF challenge in three. The whole-smoke permeability experiment used one donor. Bead speed, ciliary beat and the amount of mucus are different outcomes. The study does not establish that lost lung function was restored.

In the [separate matched assay](https://doi.org/10.1021/acs.jmedchem.3c01269), control 1 is ACY-1083 and 21 is CHEMBL5410192. We resolved both by molecule and source record. [Measurements](paired_assays.csv) · [Ratios](cell_separation.csv)

| Assay, nM | ACY-1083 | Compound 21 |
| --- | ---: | ---: |
| HDAC6 IC50, 30-minute assay | <10 | 580 |
| HDAC6 IC50, long preincubation assay | 3.981 | 1.585 |
| BEAS-2B tubulin EC50, 24 h | 79.43 | 63.10 |
| BEAS-2B histone H3 threshold, 24 h | >10,000 | >10,000 |
| HDAC5 IC50 | 3,700 | >100,000 |
| HDAC8 IC50 | 16,000 | >100,000 |

**Use the two enzyme results separately.** The endpoints and assay conditions differ. The geometric center for 21, 30.3 nM, is a summary used in the ranking. Neither experiment measured that value. Both compounds separate tubulin from H3 in the BEAS-2B line. The available viability result in this comparison is in THP-1 cells, which cannot establish tolerance in a differentiated airway.

The 10 µM concentration in the primary study is about 126 times the ACY-1083 tubulin EC50 in the line. The authors’ tube experiment recovered about 4 µM after 18 h. Neither measurement gives free drug at the epithelium. They also report 0.37 µM activity at the dopamine transporter, 4.17 µM at HDAC5 and 6.48 µM at COX2 in separate assays. The contribution of these targets in the airway remains unresolved. [Assay and recovery data](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0266310)

## How much did the models contribute?

The [first protocol](PROTOCOL.md) and [all picks](https://github.com/difflabai/copd-perturb-gan/commit/6078a7dd84b3ae2be43dc6755eb9eb37cba52c89) preceded the later numerical outcomes. Training used 2,026 parent structures from documents dated through 2020. Of 1,557 new parents in 294 chemical groups, 166 met the primary HDAC6 and HDAC1 criteria. The strict pair requires IC50 ≤50 nM on 6, ≥1,500 nM on 1 and ≥50-fold separation.

| Rule | Hits in five | One per group | Average precision | Hits in five below 0.60 training similarity |
| --- | ---: | ---: | ---: | ---: |
| Closest qualifying structure | 1 | 1 | 0.161 | 4 |
| Three-neighbor mean | 3 | 1 | 0.285 | 2 |
| Kernel ridge, primary | 2 | 2 | 0.244 | 4 |
| Extra trees | 5 | 3 | 0.292 | 5 |

Ridge missed the decision rule. Its average precision difference from the three-neighbor mean was −0.041 (95% interval −0.122 to +0.044). The exploratory tree difference was +0.007 (−0.052 to +0.080). Resampling used 10,000 draws of whole test groups. [Metrics and errors](metrics.csv) · [Tree comparison](tree_gap.csv) · [Learning curves](learning.csv) · [All selections](retained.csv)

**All five tree successes came from [one publication](https://pubmed.ncbi.nlm.nih.gov/38237257/).** With every molecule from that paper removed the tree rule gave 1/5 and the neighbor mean 2/5. All five original picks had [recombinant measurements](tree_assays.csv). In an additional check we excluded cell, organism and subcellular assay formats. The tree rule gave 5/5 among 842 eligible structures. These checks held the original predictions fixed. ChEMBL’s binding classification can include cellular readouts such as the H3 result above. [Sensitivity to formats, selection and exact molecular ID](sensitivity.csv)

In the original exact test, 59 of 1,557 had all six targets in a single document, and five satisfied the conservative comparisons against all five other proteins. Only one of the five primary tree picks had that coverage, CHEMBL5561494. It passed. Adding structures with limits alone yielded one more such case across all later parents. We used the same absolute and relative exclusions for each additional enzyme, propagating one-sided limits through document medians. Every extra protein must pass in the same document. A missing measurement stays unresolved. [Coverage](additional.csv) · [Document evidence](documents.csv) · [Named compounds](comparators.csv) · [IDs separated](named_ids.csv)

## Transfer to a different endpoint

We then [specified a separate test](CELL.md) and [froze all cellular rankings](https://github.com/difflabai/copd-perturb-gan/commit/544b2644070cb9981dd35363421b29c495cf67d2). Training removed all four cellular test papers and all their test parents, leaving 2,317 enzyme examples. Whole-cell tubulin EC50 was the held outcome. Enzyme-only predictions used different information than the measured enzyme comparator. Of 56 source records, 32 eligible parents had paired information. Two were in a study too small for the prespecified comparison. [Coverage](cell_coverage.csv)

| Separate assay | Parents | ≤300 nM | Measured enzyme, Spearman | Tree potency | Three-neighbor potency |
| --- | ---: | ---: | ---: | ---: | ---: |
| BEAS-2B bronchial line | 13 | 1 | 0.036 | 0.612 | 0.537 |
| A549 lung cancer line | 17 | 0 | 0.529 | 0.408 | 0.624 |

The tree and three-neighbor potency rules each ranked 21 third in BEAS-2B. Measured enzyme potency missed it in five slots. The tree selectivity rule also missed it. Three other BEAS-2B entries were at 316 nM, close to our arbitrary 300 nM cutoff. The best A549 result was 360 nM. Keep the measured comparator. The model did not improve both series. [Scores](cell_test.csv) · [Cell outcomes](cell_outcomes.csv) · [Learning](cell_learning.csv) · [Predictions](cell_scores.csv)

## Where human evidence helps

[KA2507](https://pmc.ncbi.nlm.nih.gov/articles/PMC12057572/) adds a separate human exposure comparison. In A549 its EC50 values for acetylated tubulin and H3 were 150 and 17,770 nM, compared with 2,724 and 5,838 for ricolinostat and 79 and 794 for citarinostat. KA2507 has HDAC6 IC50 of 2.5 nM and HDAC1 of 9,895 nM in the same paper. It fails the stricter extended cutoff on HDAC8 (621 nM). It lacks an exact pair in our ChEMBL extraction. Ridge underestimated its HDAC1 IC50 at 772 nM.

The 20-person oncology phase I study reported mean peak total plasma KA2507 of 1,707 and 1,273 ng/mL on days 1 and 15 in the highest cohort (800 mg twice daily). Multiplying by 1,000 and the estimated free fraction 0.56 and dividing by parent mass 322.328 gives approximately 2,966 and 2,212 nM unbound at peak. The top two cohorts showed T-cell tubulin engagement without a significant histone H3 increase. Five participants had treatment-related grade 1 adverse events. This short study leaves lung exposure and longer-term COPD safety open. The calculation is not a dosing recommendation. [Exposure units](human_scale.csv)

Prioritize the two matched bronchial compounds for mechanistic comparison. KA2507 supplies a secondary engagement reference if accessible. Require comparable measured free exposure, a change in both barrier permeability and particle transport under injury, retained ciliated cells and viability, and reproducibility in independent smoking-exposed COPD donors. Record severity, current smoking and cessation. An effect isolated to high ACY-1083 exposure, or loss of cilia or viability, would lower priority. A patient study would still need symptom, activity, lung function and harm outcomes.

## Replay

Use the repository root requirements, one CPU math thread and an empty writable data directory. [Sources, licenses and file definitions](DATA.md). The 37 pages are cached by the downloader. Exact reproduction requires the same ChEMBL release. The scripts verify the saved tables by default.

```sh
cd research/treatment/hdac6
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B download.py "$DATA"
python -B chemistry.py "$DATA"
python -B predict.py
python -B unmask.py "$DATA"
python -B assessment.py
python -B robustness.py "$DATA"
python -B lung.py "$DATA"
python -B transfer.py "$DATA"
python -B pair.py "$DATA"
python -B -m unittest test_inhibitors
```
