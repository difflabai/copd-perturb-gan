# Reproduce the COPD PDE4 analyses

Use the [research packages](../requirements.txt), Python 3.11 and single-threaded math libraries. Run from this directory. Set `DATA` to an external directory. No individual RNA or clinical records are included. Omit `--write` for verification. Chart bytes assume the same plotting environment.

## Treatment comparisons

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B pilaster.py "$DATA/pdeair"
python -B attacks.py
python -B -W ignore::DeprecationWarning -m unittest discover
```

[pilaster.py](pilaster.py) verifies SHA-256 for the [trial report mirror](https://trialwatch.app/files/6567445f029d526c69c87a2c49c9078fc127962e134003fc7774c14190dfecd5/raw) and the [earlier pharmacokinetic tables](https://pmc-oa-opendata.s3.amazonaws.com/PMC6688371.1/PMC6688371.1.xml). It checks all 108 page numbers, sponsor code, US and EU identifiers. The PDF is the sponsor’s summary for [2023-510175-60-00](https://euclinicaltrials.eu/ctis-public/search/t/2023-510175-60-00), also indexed in [the European record mirror](https://ctis.eu/trial/2023-510175-60-00). The [US registry](https://clinicaltrials.gov/study/NCT04636801) identified the protocol and event definitions. We found no posted US results there at review.

We used Poppler pdftotext 26.01.0 with layout preservation. A repeated placebo follow-up value in the extracted row on page 22 is counted once. The reader extracts frequency tables, rates, first event hazard ratios and serious event totals. The health questionnaire and spirometry contrasts split over several report columns are transcribed, with magnitude checks against each page. The code checks total events against the lower bound implied by each frequency table. It preserves published and recomputed participant counts. Use the category sums for the crude decomposition. The first and later counts share the full follow-up denominator. [Absolute differences](risks.csv) use unpooled Newcombe 95% intervals from Wilson scores without continuity correction. These are unadjusted descriptive checks, with no assumption that recurrent attacks are independent or that the two placebo comparisons are independent. We did not fit the sponsor’s regression without individual records.

## Independent expression inputs

Put the linked compressed files in `$DATA/pdeair` using their exact names. Files retain the original public identifiers locally for pairing. The visits script only reads sample fields and the digest. The full trial expression is withheld until directions are fixed.

* [GSE133513 series](https://ftp.ncbi.nlm.nih.gov/geo/series/GSE133nnn/GSE133513/matrix/GSE133513_series_matrix.txt.gz) and [GSE106710 series](https://ftp.ncbi.nlm.nih.gov/geo/series/GSE106nnn/GSE106710/matrix/GSE106710_series_matrix.txt.gz)
* [GSE126981 labels](https://ftp.ncbi.nlm.nih.gov/geo/series/GSE126nnn/GSE126981/matrix/GSE126981_series_matrix.txt.gz) and [TPM](https://ftp.ncbi.nlm.nih.gov/geo/series/GSE126nnn/GSE126981/suppl/GSE126981_normalized_tpm.txt.gz)
* [GSE297400 labels](https://ftp.ncbi.nlm.nih.gov/geo/series/GSE297nnn/GSE297400/matrix/GSE297400_series_matrix.txt.gz) and [counts](https://ftp.ncbi.nlm.nih.gov/geo/series/GSE297nnn/GSE297400/suppl/GSE297400_rawcounts.csv.gz)
* Put [GPL570](https://ftp.ncbi.nlm.nih.gov/geo/platforms/GPLnnn/GPL570/annot/GPL570.annot.gz) in `$DATA/cessation`. The included [symbol dictionary](symbols.csv.gz) uses the [HGNC snapshot](../decline/DATA.md). To rebuild it place that exact tsv in `$DATA` and give cultures.py the additional `--rebuild` flag. Version stripping matches 18 X/Y pseudoautosomal pairs to duplicate IDs. Both entries are omitted after computing full library totals.

```sh
python -B visits.py "$DATA"
python -B cultures.py "$DATA"
```

## Transfer from trained models

Use the same three project trees and training caches as in the [family test](../mechanisms/REPLAY.md). Run through the training-only step and the CellGemma representation extraction there. The [A549 model](compound.py) uses 257, 558 and 1,054 training compounds in 202, 404 and 808 families. It adds [PubChem CID 70662473](https://pubchem.ncbi.nlm.nih.gov/compound/70662473) to the full graph before choosing the response training subset. The new component contains none of the 2,575 catalogue entries. The compound is absent from the neuronal assay training list. This does not establish absence from all foundation model training. Our chemical tokenizer gives zero unknowns, while the [distributed tokenizer does not round-trip](chemistry.csv). Keep the same [encoding rule](../transfer/README.md) in training and inference.

```sh
python -B compound.py "$DATA" --prepare
```

The preparation verifies [four prompts](context.csv), the exact new structure and [training hashes](training.csv). Every held measurement is excluded.

## From CellGemma states to the patient comparison

```sh
python -B compound.py "$DATA" --forward --device cuda:1 --write
python -B compound.py "$DATA"
python -B axes.py
python -B participant.py "$DATA"
python -B -m unittest discover -p 'test_*.py'
```

Skip the first command to replay the stored hidden states. Repeating that GPU command without `--write` verifies their bits in the recorded environment. The last three scripts verify frozen outputs by default. For a new copy, add `--write` to each script, then run without it. Make and commit the model and culture directions before running the participant step.

The forecast head trains on available A549 RNA. The [model](compound.py) checks blank prompts in both COPD contexts and removes their activations. The [directions](axes.py) keep the landmark intersection separate from the full comparison. The [trial analysis](participant.py) reads participant-level inputs locally and publishes aggregate comparisons. Never use fitted directions from the same person to estimate generalization to that person.

The [post hoc checks](SPECIFICITY.md) use the same local inputs after the frozen analysis. Run `python -B specificity.py "$DATA"` followed by `python -B -m unittest test_specificity`. Use `--write` on the first command to create fresh tables. It enumerates all 131,072 and 65,536 within-exposure sign assignments and saves aggregate results only.
