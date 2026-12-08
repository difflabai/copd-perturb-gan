# Which COPD compound rankings found growth in an emphysema donor’s airway cells?

**Keep the first donor’s growth measurement for selecting repeats. Neither ParticleGAN ranking earned a compound slot.** Among 160 compounds with COPD forecasts, chlorothiazide was the only one that crossed the growth threshold in the held donor. The first donor’s measurement ranked it first. The original alveolar-cell model and the new model trained on airway growth both missed it in five choices. Chlorothiazide then failed to increase growth when repurchased. [Frozen choices](https://github.com/difflabai/copd-perturb-gan/commit/a6d4c2cf56bc377f7b3648f19e628b3bbfae3efd) · [Scored choices](scored_choices.csv)

![Paired basal-cell growth Z scores for every Prestwick entry, with repurchase findings highlighted, and number of growth hits in each method’s five selections among the 160 matched compounds.](growth_and_choices.png)

## What did the models add?

| Ranking on 160 matched compounds | Hits in five | Spearman correlation with held growth | Mean absolute error in growth Z |
| --- | ---: | ---: | ---: |
| Same compound measured in donor 1 | 1 | +0.604 | 0.347 |
| Frozen alveolar ParticleGAN RNA score | 0 | −0.038 | Different units |
| Measured alveolar donor RNA direction | 0 | −0.031 | Different units |
| Growth ParticleGAN, held-out chemical scaffolds | 0 | −0.129 | 0.717 |
| Chemical structure ridge regression | 0 | −0.007 | 0.634 |
| Structure ridge plus alveolar RNA score | 0 | −0.045 | 0.642 |
| Training mean in each held-scaffold fold | 0 | +0.016 | 0.610 |

The alveolar model’s first choice was misoprostol (held Z −1.42). The growth model’s first choice was prednisolone (+0.44). The growth threshold was greater than +1.96. Growth-model errors were 0.663, 0.678 and 0.717 after 750, 1,500 and 3,000 updates. Fresh draws retained the same five picks. At a given seed the two ALZ settings produced identical archived states. The primary conclusions held under exact-name matching. On the 35-drug panel with A549 measurements there were zero growth hits available, so five-slot hit counts cannot distinguish the RNA methods on that panel. The A549 score had a rank correlation of +0.158 there. Nine of 160 compounds suppressed the held donor’s growth below Z −1.96. [All methods, panels and checkpoints](metrics.csv) · [Fresh draws](fresh_metrics.csv) · [Compound-level observations](assay_pairs.csv)

## What survived repurchase?

In the full Prestwick library, 14 entries crossed +1.96 in each donor and 13 crossed in both. All five of donor 1’s highest-ranked entries crossed in donor 2a. A random five would average 0.055 hits in this fixed library. These are two people, and the calculation describes screening efficiency for this pair. It cannot estimate how often another COPD donor would respond. [Paired counts](replication.csv)

| First donor’s five choices, in order | Growth in held donor | Increased growth on repurchase | Increased bronchosphere area |
| --- | --- | --- | --- |
| Dyclonine hydrochloride | Yes | No | Untested |
| Chlorothiazide | Yes | No | Untested |
| Pinacidil | Yes | No | Untested |
| Leflunomide | Yes | Yes | Yes |
| Rabeprazole sodium | Yes | Yes | No significant increase |

Across all 15 published Prestwick retests, seven increased growth on repurchase. Six of these were tested for bronchosphere size, and three increased it. All three fell outside the 355-compound COPD catalog. The size assay included five donors and reused donor 2a. Larger bronchospheres measure growth in culture. The screening study did not demonstrate new alveoli or improved breathing. Blank cells in the confirmation table mean that readout was untested. [Follow-up coverage for each shortlist](followup_counts.csv) · [Repurchase and organoid results by compound](confirmation.csv) · [Original study, Figure 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC12045047/) · [Supplementary Figure S2](https://pmc-oa-opendata.s3.amazonaws.com/PMC12045047.1/joces-138-263487-s1.pdf)

## Which compound is worth carrying forward?

**Luteolin can serve as a growth control.** A [subsequent bronchial scratch study](../luteolin_airway/README.md) found slower closure at 50 µM. The lower growth-promoting concentrations still need a direct functional test. It increased basal-cell growth, colony formation at nominal 1 µM and bronchosphere size at 5 µM. The differentiation images in Figure 2E show indirubin and kenpaullone. Ciliary transport after luteolin remains unmeasured. For this compound, the next decision is whether airway tissue from additional people with smoking-related COPD recovers a measured deficit in mucus transport or barrier function while retaining normal differentiation. The donor with emphysema also had dysplasia, which makes the distinction between growth and healthy function important. In a 14-person study of oral artichoke extracts, blood contained conjugated luteolin and free luteolin was undetected. The active concentration of free luteolin in human COPD airways remains unresolved. [Airway assays](https://pmc.ncbi.nlm.nih.gov/articles/PMC12045047/) · [Human exposure study](https://pubmed.ncbi.nlm.nih.gov/15693705/)

**Leflunomide and abacavir sulfate also increased bronchosphere size.** Oral leflunomide produces very little circulating parent drug, and its label warns of potentially fatal interstitial lung disease. The cell assay used the parent compound. Abacavir was detectable in bronchoalveolar lavage in 5/12 samples at each of two visits in a separate clinical study. Detection leaves the sustained active concentration at bronchial basal cells unresolved. Abacavir also carries a boxed hypersensitivity warning. The growth findings provide insufficient grounds for COPD use. [Leflunomide prescribing information](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=0a4f8671-b632-4cc5-8dc9-6b863e62b467) · [Pulmonary measurements, Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC2861507/) · [Abacavir prescribing information](https://dailymed.nlm.nih.gov/dailymed/fda/fdaDrugXsl.cfm?setid=42ca758a-1694-c614-e063-6294a90a8c7e&type=display)

An independent experiment in bronchial epithelial cultures from **six people with very severe COPD** illustrates the value of a functional test. During differentiation, WNT activation with CHIR99021 reduced ciliated-cell differentiation, apical secretory-component release and epithelial junction markers. WNT inhibition with XAV939 increased apical release. The investigators checked toxicity at the tested concentration. This makes polarity and transport relevant follow-ups for a WNT-active growth hit. Those experiments used different compounds and provide pathway-level evidence. [Carlier and colleagues, Figures 5–6](https://pmc.ncbi.nlm.nih.gov/articles/PMC7559244/)

## What the forecasts used

The original generator learned the difference between measured COPD and smoking-control alveolar type II cells. We restored all 12 ALZ Unified v17 archives and replayed the projections of the frozen CellGemma drug responses onto that difference. All three original score tables reproduced. The empirical RNA comparator uses measured training-donor means in the same coordinates. The A549 comparator uses the weaker of its measured drug-RNA alignments with the two human COPD signatures. All three ask whether RNA alignment can rank bronchial basal-cell growth, a different tissue compartment and endpoint. [Original inference and model weights](../alveolar_donor_transfer/README.md) · [All 355 scores and coverage](coverage.csv)

We locked the compound identities before looking at either donor’s numerical responses. Of 1,277 paired Prestwick entries, 144 matched the model catalog by whole name, 15 by a simple salt or hydrate rule and one by a US/international synonym. One ambiguous entry was excluded. Each of the 160 matched ingredients had one matched library label. Thirty-five had both A549 measurements. The two screen donors were former smokers. The first was a 73-year-old man with no recorded respiratory comorbidity. The held donor was a 77-year-old man with emphysema and dysplasia. His later sample, labeled 2b in other experiments, represents the same person. The library assay measured a growth-associated light signal after four days at nominal 5 µM. Its triplicate wells were summarized within donor. [Identity decisions](identity.csv) · [Author workbook, Table S2](https://pmc-oa-opendata.s3.amazonaws.com/PMC12045047.1/joces-138-263487-TableS2.xlsx) · [Donors, Table S4](https://pmc-oa-opendata.s3.amazonaws.com/PMC12045047.1/joces-138-263487-s1.pdf)

The new growth model trained on donor 1 with five chemical-scaffold folds, each withholding 32 of the 160 compounds. All 125 distinct scaffolds, including the pooled acyclic group, belonged to exactly one fold. The model inputs were four training-only fingerprint principal components, the pretrained AT2 drug score and donor 1’s growth Z score. For each held compound we averaged growth among the nearest 128 of 4,096 generated profiles per seed. The structure-only ridge comparator used Tanimoto similarities of the complete 2,048-bit fingerprints. A second ridge model added the AT2 score. Only the direct first-donor rule had access to the same compound’s first-donor response at inference. All model and comparator choices were frozen before opening donor 2a’s numerical scores. The paper’s published aggregate findings were previously known. [Frozen protocol](PROTOCOL.md) · [Forecasts and scaffold assignments](forecasts.csv) · [Five-slot choices](choices.csv) · [Growth model archives](weights)

## Reproduce

Run from the repository root in an isolated Python 3.11 environment. The source loader checks the workbook’s SHA-256. The fit command checks the latest PyPI release, the wheel digest and the installed Python source, then compares all 20 refits with their committed arrays. The prediction replay restores each final model, verifies its original draws and generates new draws. The older alveolar replay requires the repository’s prepared donor matrices and project requirements. [Alveolar source preparation and replay](../alveolar_donor_transfer/README.md)

```bash
python -m pip install -r research/basal_growth/requirements.txt
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
study=research/basal_growth
cache_dir=/tmp/copd-airway-growth
python -B "$study/library.py" "$cache_dir"
python -B "$study/fit_growth.py" "$cache_dir" --jobs 4
python -B "$study/predict.py" "$cache_dir"
python -B "$study/predict.py" "$cache_dir" --replay
python -B "$study/evaluate.py" "$cache_dir"
python -B "$study/figure.py"
```
