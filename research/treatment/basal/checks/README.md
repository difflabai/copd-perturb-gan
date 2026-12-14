# A treatment effect and an array column share the same contrast

**Do not use this RNA score to prioritize substitutes for quercetin.** The columns of the array plate perfectly separate the conditions. Reprocessing identical raw data also moves the score. The [barrier measurements](../function/README.md) remain a separate reason to keep this compound as a functional benchmark. [Question for the data producers](share.md)

## What is identifiable?

We examined [GSE253052](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE253052) after the eight-compound prediction failed, under a [secondary plan](../TECHNICAL.md). The [header audit](acquisition.csv) checks raw files, device, date and plate identity. Public results are aggregated and exclude device identifiers.

* All 16 distinct arrays shared a plate, date, chip type and instrument. The two samples from each donor shared a row. All eight vehicle arrays occupied one column. All eight quercetin arrays occupied a different column. The [average scan ranks](order.csv) were identical. A term for column and one for treatment would be collinear. This is no demonstration that a column effect actually occurred.
* In the earlier [GSE137557](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE137557), both groups of eight basal samples spanned the same two plates. Seven per group were on the quercetin plate. All eight healthy basal samples share one column index, which is shared with just one COPD reference. The differentiated samples came from another plate. [Location counts](locations.csv). Position may also contribute to the diagnosis contrast.
* Seven of the eight COPD reference arrays had [identical uncompressed files](../vehicle_hashes.csv) to the subsequent vehicles under different accessions. All eight tests retain the published donor pairings. After subtracting the condition means, six of eight treated profiles best matched their own vehicle. Just 10 of 40,320 [assignments](pairing.csv) gave as high a mean similarity. A real donor signal can coexist with a position effect.

## Can the exposure be identified without a gene score?

In each test fold, the six other donor differences define a mean direction. A positive cosine means the held donor's pair points the same way. We reversed the labels within pairs in all 256 ways and refitted for each. Values are one-sided tail counts for agreement under exchangeability. Plate layout limits that assumption. The controls have known measurement roles but can also capture biological variation. In particular, [the array quality guide](https://documents.thermofisher.com/TFS-Assets/LSG/brochures/exon_gene_arrays_qa_whitepaper.pdf#page=5) describes intron and exon targets for these control classes.

| Features from [GPL17692](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GPL17692) | Mean cosine | Assignments at least as high | Pairs correct |
| --- | ---: | ---: | ---: |
| 23,623 genes | 0.644 | 2 of 256 | 8 of 8 |
| 1,626 positive controls | 0.184 | 2 of 256 | 8 of 8 |
| 3,575 negative controls | 0.087 | 4 of 256 | 7 of 8 |
| Same negative controls after median removal | 0.092 | 4 of 256 | 7 of 8 |

Using the prespecified mean cosine, the negative-control result is sufficient to stop. For the secondary correct count, 24 assignments were as good as seven correct. The [controls' median alone](orientation.csv) was uninformative. Ranking genes within each sample retained agreement between donors, but [quercetin](rank_scale.csv) still fell behind the panel average at both generation lengths. Multiple diagnostics on eight pairs warrant caution.

### A more specific negative control

**The [antigenomic background probes](https://documents.thermofisher.com/TFS-Assets/LSG/brochures/hugene_2_st_datasheet.pdf#page=2) failed to distinguish the conditions.** In a [separately specified check](EXOGENOUS.md), these 23 probes gave mean cosine −0.022, with 132 of 256 assignments at least as high. All 190 additional technical controls together gave +0.004, with 128 of 256 as high. No family passed Holm adjustment, with or without median removal. [Six comparisons and sensitivities](exogenous.csv). The intensity columns always summarize the original values. The median sensitivity changes the classifier inputs only.

These 190 probes and the 5,201 intron and exon probes account for **all 5,391** extra rows in the later series. Presence of a probe for an external standard does not tell us if it was added. The failure on background is important counterevidence to a general technical explanation. The data still cannot separate a column effect from a drug effect. A biological response remains plausible.

## Reprocessing the same samples

For each of the seven identical files, we calculated the change from the earlier processed values to the later vehicle values. We then compared it with the later treated-minus-vehicle change. The direction toward healthy is defined from the other donors' full RNA. Units are projections onto a vector of length one in the published log expression space.

| Change in the seven shared files | Mean length | Mean projection toward healthy | Positive projections |
| --- | ---: | ---: | ---: |
| Same raw file, two processing runs | 46.4 | +6.4 | 7 of 7 |
| Quercetin versus vehicle within the later run | 100.5 | +22.6 | 7 of 7 |

These shifts have a mean within-pair cosine of **−0.145** with each other. They share a vehicle measurement with opposite signs. The same-file change is a diagnostic of score sensitivity. Subtracting 6.4 from 22.6 would have no causal justification. For the seven shared vehicles, the full distance to the healthy group rose in all seven after treatment, even using within-sample ranks. [Distance checks](normalization.csv)

On the 14,261 genes common to three measured references, the treatment had mean cosine +0.255 toward healthy basal cells, +0.101 toward early osteoclast differentiation and −0.022 toward the neuronal control. The basal direction gives the largest response. The [other tissues](specificity.csv) use the average of three full-expression training contrasts apiece. They are unrelated reference tasks, neither inert controls nor data from the treated donors.

After permuting the 12 training reference labels while keeping the two held responses fixed, [50, 90, 89 and 132 of 924](null.csv) balanced assignments per fold equaled or beat the corresponding direct alignment. Ranking every sample and rebuilding the measured references strengthens some folds. The four training sets overlap. We have no clean disease-specific origin for the score.

## Reproduce the checks

Start with the [basal data instructions](../README.md). Use the two other PR roots with their saved [neuron](https://github.com/difflabai/alz-perturb-gan/pull/166) and [osteoclast](https://github.com/difflabai/osteoporosis-perturb-gan/pull/120) contrasts. The first two commands fetch the GEO CEL files if absent and check aggregate metadata and raw digests. They exclude donor names and device identifiers from the published summaries.

```sh
python -B read_cel.py "$AIR"
python -B reference.py "$AIR"
python -B orientation.py "$AIR"
python -B exogenous.py "$AIR"
python -B normalize.py "$AIR" "$NEURON" "$BONE"
python -B -m unittest test_checks
```

The orientation test does not train with array position. The reference-label calculation rebuilds the full direct mean only. For the cross-tissue rank sensitivity, the treatment is rank-transformed and projected on each original fitted axis. In the rank distance and permutation checks, all the observations, including the training references, are ranked.
