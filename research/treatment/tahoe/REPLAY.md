# How we checked the six missing pairs

[Takeaways](README.md) · [Locked plan and choices](https://github.com/difflabai/copd-perturb-gan/commit/3b0237e784f0a9361f066569e18df73da38a2a57) · [Which checks were fixed](PLAN.md)

## Link the measurements

[The Tahoe-100M study](https://www.sciencedirect.com/science/article/pii/S0092867426010081) measured drug responses in a mixture of cell lines after 24 hours. Use [the released files](https://huggingface.co/datasets/tahoebio/Tahoe-100M/tree/349e2a55f5538a3e73b32a06c6bdd8e9e87011e8/metadata), specifically the pseudobulk differential expression results, which combine cells within a treatment group. We obtained the A549 profiles (CVCL_0023 and ACH-000681) in the first 21 pieces of the matrix. A549 ends during piece 20 counting from zero. We verified [all 1,316 non-vehicle sample records](samples.csv) against the sample manifest. The 28 controls are separate. Archive rows for multiple samples of the same drug on the same plate at the same level count once. Two of 1,308 combinations have no A549 profile. Thirteen more had fewer than 100 treated cells. We retain all 1,306 profiles, using 1,293 for comparisons. One plate provides a single estimate shared with its controls. More cells do not add independent donors.

[Materials](materials.csv) use the deposited PubChem CID, [PubChem structures](pubchem.csv) retrieved via [PUG REST](https://pubchem.ncbi.nlm.nih.gov/docs/pug-rest), and the [same parent rule](../lincs/catalogue.py) as the original search. We checked the PubChem full key and matched the uncharged parent by full key to the [original panel](../extended/enrolled.csv). The deposited structure often omits stereochemistry. We required matching connectivity, flagged where PubChem supplied stereochemistry and excluded mixtures and ambiguous materials. This is a metadata check. It cannot verify the contents of a vial. The files keep different formulations separate.

- [Eligible records](eligible.csv) cover 120 treatment labels and 113 distinct matched parents. There were 63 unresolved parents, 15 with a level in range and six with a pair. Four of those six retain full matches in both sources. For methotrexate and voriconazole the stereo-aware record came from PubChem. All six missed the two-level direction check even with the ParticleGAN pattern or either sensitivity check.
- [Pairs](pairs.csv) give 37 pairs for 35 parents. For two parents we had multiple forms. We selected the form with more repeats after matching concentrations. Irinotecan differed between the two forms. Only the form without a repeat at either level went the intended way at both. Cytarabine missed for both forms. Of 20 primary pairs matching the full key in both sources, four met the direction check and none qualified for follow-up. The same holds for three and zero, respectively, of the 15 with stereo information from PubChem.
- Doses in the files are laboratory concentrations in µM. Use 0.05, 0.5 and 5 from sample metadata and verify agreement with the archive single-precision values. Use the same highest two levels separated by at least a factor of two within the lower reviewed peak. A second independent source covered the selected pair in 13 of 18 cases with two blood estimates. Five lost coverage and 17 had no second estimate. A blood peak does not give lung exposure over 24 hours.
- [Growth](growth.csv) comes from the original [PRISM archive extraction](../extended/REPLAY.md) matched by full identity. We kept the existing factor-of-two rule for the nearest level, breaking ties toward the lower anchor. Require 80% growth vs control both in the panel median and A549. We keep absent readings unknown. We have no growth measurements near both selected levels for any of the six. [Individual comparisons](readings.csv) · [All decisions by form](results.csv)

## Could the direction repeat?

For each measured profile take negative Pearson correlation of the released log₂ fold changes with the [frozen patterns](../repurpose/contrasts.csv.gz), using only finite pairs on unique matching gene symbols. Of 978 genes, 965 match the annotation and 887 have finite values on both primary patterns. Each profile had 875–887 available for the direct check. No missing gene was set to zero. The second pattern uses the original ParticleGAN 0.18.1 ALZ unified v17 reconstruction. The same drug readout is scored twice. A positive sign says nothing about whether the magnitude matters.

The two sensitivity checks use ranks or subtract the median gene change on that plate across eligible treatments. This adjustment can remove shared biological effects. Most plates also favored a particular concentration. There were positive signs in 66 of 82 eligible profiles on plate 1 but only 7 of 94 on plate 12. No causal comparison of plates is possible. Of 146 repeated combinations across 111 treatments, 83 agreed on the direct sign and 81 on the ParticleGAN sign. Dropping adagrasib at 0.05 µM, which occurred on all 14 plates and gave both signs, leaves 83 of 145 on the direct check.

We also used [six patterns accounting for smoking](../repurpose/README.md#smoking-history). For a follow-up each chosen reading needed at least five positives and a median score over 0.05, plus both patterns, the sensitivity checks, a repeat at both levels, blood coverage and two clear growth checks. Only three primary pairs were repeated at both levels. None passed the main direction check. No airway function was measured.

[Cross-study matches](overlap.csv) link each treatment and level to the closest 24-hour LINCS reading within a factor of 1.25. [Agreement](agreement.csv) averages repeated measurements within parent and level before comparing signs. We also average within parent then within known chemical family. The nearest LINCS sign agreed on 42 of 71 levels, compared with 38 for always predicting a positive sign. At the 14 matched readings used in the selected pairs it agreed eight times, a tie with always predicting a negative sign. These counts cannot validate filling missing values.

## Could the old forecasts predict these readings?

[Saved predictions](../repurpose/rankings.csv) and one initial measurement supply 34 rankings. The common panel of 30 has 26 chemical families. Each method gets ten places. We did no refitting. Within-family dependence matters. We gave each family a shared Poisson(1) weight in 2,000 draws with seed 1512. The 2.5th and 97.5th percentiles of the paired difference in hit counts vs three neighbors were −5 to +2 for ParticleGAN and −3 to 0 on its repeat. These exploratory intervals describe a fixed set of picks. Coverage, shared plates and multiple comparisons limit interpretation.

For the [original top tens](../../rounds/2026-12-15-products/picks.json) we kept the original slots. Only seven of the 97 distinct original picks appeared in the external paired pool. The original primary ParticleGAN ten had no pairs. Only one of the chemical neighbor ten did. After canceling shared picks, the hit difference can still range from −8 to +9. These limits describe missing outcomes. They are separate from resampling uncertainty.

## Replay

Use Python 3.11 with numpy 1.26.4, pandas 1.5.3, scipy 1.16.0 and the existing [project environment](../extended/REPLAY.md). The archived data check also needs RDKit 2025.09.6 and pyarrow 22.0.0. Start here with the committed growth data and [measured fold changes](profiles.csv.gz). All gene symbols are in the header. The code restores the original single-precision values after reading nine significant digits. Use default CPU math settings with one thread.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
unset MKL_CBWR
sha256sum -c SHA256SUMS
sha256sum -c frozen.sha256
python -B register.py --check
python -B score.py --check
python -B evaluate.py --check
python -B figure.py --check
python -B test_external.py
python -B ../../build.py --check
```

For a full source replay, set DATA to a new directory and GROWTH to the pinned PRISM secondary growth.csv.gz from the [earlier replay](../extended/REPLAY.md). The [manifest](files.csv) gives sizes and SHA-256 hashes. Download about 1.9 GB. The first script reads metadata only, then the second verifies all measured values. The rest of the commands above use the small committed extract.

```sh
python -B register.py --data "$DATA" --download --growth "$GROWTH" --check
python -B score.py --data "$DATA" --check
```

The study sources are public. The Tahoe-100M data archive uses [CC0](https://huggingface.co/datasets/tahoebio/Tahoe-100M/blob/349e2a55f5538a3e73b32a06c6bdd8e9e87011e8/LICENSE.md).
