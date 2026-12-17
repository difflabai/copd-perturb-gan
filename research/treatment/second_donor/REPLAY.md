# Replay the growth comparison

Run here with the [same environment as the 691-compound comparison](../wider_tests/REPLAY.md). Set LUNG to this repository root and BONE to the [osteoporosis repository at f606a00](https://github.com/difflabai/osteoporosis-perturb-gan/tree/f606a00d08a09f271184c21a7b33591674552400) or a later revision containing the same formation library code. The shared name check uses its library, resolve and confirm modules. The source tables are public and the downloads below are optional. Current rows, identity decisions and measurements are in this directory. The named experiments and previously published outcomes were known. This is a replay, with [decision rules](PLAN.md) followed by an [assay audit](READOUT.md).

```sh
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
python -B source.py --check
python -B identity.py --check
python -B salts.py --check
python -B pairs.py --check
python -B tradeoff.py --check
python -B enzyme.py --check
python -B rna.py --check
python -B states.py
python -B rankings.py --check
python -B outcomes.py --check
python -B -m unittest test_panel test_decision
sha256sum -c --quiet SHA256SUMS
python -B ../../build.py --check
```

The [primary](cost.csv) and [fresh-supply comparisons](fresh.csv) include the exact probability of at least the observed number under uniform sampling without replacement. Each comparison conditions on the eligible population and the known number of positives. Sorting by the first donor when the outcome requires that donor to pass creates an inherent advantage. This probability cannot establish independent replication. Comparing the two donor orders does not double the sample size.

The broader repeat choices and a random audit of 10% of omitted samples in [options.csv](options.csv) are **post hoc**. We used absolute Z scores above 1.96, 1 and 0.5, plus a full census. The 10% chance calculation uses the number of omitted samples with low growth that was undetectable from the first reading. [Missed observations](missed.csv) show when low growth was already known. These are reported readings and nominal concentrations. None is a direct measurement of harm in people.

## Rebuild from the original data

* The [workbook](https://pmc-oa-opendata.s3.amazonaws.com/PMC12045047.1/joces-138-263487-TableS2.xlsx) is from [Ishii, Orr et al.](https://doi.org/10.1242/jcs.263487) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Pass its path as `--workbook` to source.py. It checks both Z values, row numbers, names, units, donor IDs and hash against the original table. We used the [earlier fresh-supply extraction](../growth/observed.csv) and reviewed the [supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC12045047.1/joces-138-263487-s1.pdf#page=2). Figure S2A shows the four-day assay by donor. Figure S2C compares related compounds and S2D shows the cluster-size analysis. Numbers of wells never increase the donor count.
* To check the [structure dictionary](dictionary.csv.gz), set NEURON to the [Alzheimer’s repository](https://github.com/difflabai/alz-perturb-gan) with wider_tests/compounds.csv present. Set LINCS as in [the earlier comparison](../wider_tests/REPLAY.md) and pass the ChEMBL 37 database to source.py with `--db` and `--check`. The [PubChem lookup](pubchem.csv.gz) used complete primary names. We reused 255 identical requests and kept a damaged label with failed status 500 as missing. To refresh in a clean copy run `python -B source.py --fetch PATH` with a new cache. Live names may change. The 913 primary structures omit multiple copies of the parent. A [separate check](multiple.csv) admits repeated identical parent molecules only after removing a defined set of counterions. Its dose ambiguity remains.
* [LINCS](../lincs/README.md) provides the 24-hour gene data. Use `python -B rna.py --extract --cache PATH --check` with a dedicated cache and the same public matrix. We recomputed the nearest lines around 5 µM and verified the 924 drug-by-range scores shared with the earlier comparison. Only one average per compound and comparison is used.
* [BioAssay 411](https://pubchem.ncbi.nlm.nih.gov/bioassay/411) and [1224835](https://pubchem.ncbi.nlm.nih.gov/bioassay/1224835) are potential reporter controls. To retrieve the tables and audit the submitted structures, pass a fresh `--cache` and the [PubChem CID table](https://ftp.ncbi.nlm.nih.gov/pubchem/Compound/Extras/CID-InChI-Key.gz) as `--table` to enzyme.py. It checks the [original snapshot](../original_screens/structures.py). The 78,278 distinct CIDs all matched the archived table. The primary flag requires an active call with an inhibitory half-maximal concentration at or below 10 µM in any reported replicate. The lowest positive reported concentration is used. [All matching rows](enzyme_rows.csv) retain reported replicate results. Inconclusive and conflicting submissions are distinguishable. A missing assay result is not a negative. We did not count unresolved structures as matches. [Reporter interference](https://www.ncbi.nlm.nih.gov/sites/books/NBK374281/) is one explanation for misleading growth signals. This check cannot establish the cause.

## Adding the model comparison

The [addendum](LATER.md) records the outcomes we already knew. We saved the [predictions](https://github.com/difflabai/copd-perturb-gan/commit/4be2d918d3440f7da21665d19afb0c196afc508a) before running outcomes.py. This was a historical comparison. Training excludes the held compound and its entire chemical family. Each donor order is scored separately. The probability under uniform sampling in results.csv describes random choice under the stated outcome. A first measurement is already part of the paired definition. Use second5 and ap_second to see how well the other donor alone was predicted.

The archived embeddings use 1,485 previously computed inputs, including the three reference inputs. We matched prompt text, model revision and input file hashes before reuse. Another 1,257 inputs needed new inference. To run Google CellGemma again, use the environment and access instructions in [the earlier replay](../wider_tests/REPLAY.md) and pass --cache PATH --check to states.py. An empty cache will recompute the missing inputs. All other checks use the stored files on CPU. The original full-sheet and reporter comparisons stand separately.
