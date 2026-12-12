# Full evidence and replay

[Current treatment decisions](README.md) · [Earlier research PRs](previous.csv)

[What to share and with whom](SHARE.md) · [Cross-project model check](https://github.com/difflabai/alz-perturb-gan/blob/500d4fc/research/treatment/current_v17/share.md)

**Ask for an equal-time replication of [extra breathing training](activity/share.md).** In [a secondary analysis of two randomized comparisons](activity/README.md), one program showed a difference in the fraction who both walked at least 25 m farther in six minutes and reported at least two points less impact from COPD. Counting all seven withdrawals against the extra training group gave 17/29 versus 7/29. The delivered time and the technique remain hard to separate. Neither trial supported personalizing the program from these baseline models.

**Compare ACY-1083 with compound 21 on airway function.** A [test of the ranking in bronchial cells](hdac6/README.md) identified a chemically different compound with similar activity on cellular tubulin. In [three COPD donor cultures](hdac6/functional/README.md), bead speed averaged about 9% of reference with vehicle, 25% with 1 µM ACY-1083 and 73% with 10 µM. We lack these measurements for 21. Comparing the two could tell us whether the effect follows target engagement. We lack evidence that a useful free concentration is achievable and tolerable in human airways. [Research note for an airway lab](hdac6/share.md)

**Use [quercetin as a functional reference](basal/function/README.md).** Median resistance was roughly 454 with vehicle, 629 at 1 µM and 695 Ω·cm² in healthy cultures. Under all possible pairings, at least five of six improved. Ask the authors about the [paired data](basal/function/share.md) and [array layout](basal/checks/share.md). [CellGemma’s prediction](basal/README.md) ranked sixth of eight at both lengths. All eight RNA responses moved toward one healthy reference score. Seven moved farther away across the whole profile. The [technical controls](basal/checks/README.md) gave mixed results.

**Check the [brushing data](basal/brushing/share.md) with the trial team.** A reconstructed ELF3 increase in 7 of 7 quercetin pairs versus 1 of 4 placebo pairs warrants checking against the raw measurements. The comparison was exploratory and missed adjustment for 13 markers. [Symptoms](basal/brushing/SYMPTOMS.md) and [agreement with RNA predictions](basal/brushing/TRANSFER.md) answer separate questions.

**Set aside AZD1981 for short-term COPD improvement.** In a [four-week randomized comparison](crth2/README.md) the walking difference was −2.7 m (95% interval −20 to +15), with little shift in FEV1 or health status. [Cell-count observations in another disease](https://github.com/difflabai/alz-perturb-gan/blob/ffb7654/research/treatment/glia/azd1981/README.md) do not change that clinical result.

**Keep group effects separate from individual treatment decisions.** In the [randomized GLUCOLD study subset](decline/glucold/README.md), 30-month FEV1 change favored fluticasone by an adjusted 150 mL (95% interval −3 to +302) in 42 participants. Allowing the effect to vary with clinical features worsened prediction. The data are compatible with less decline. Neither group improved on average.

**Do not choose a treatment from predicted decline.** In [134 people with follow-up spirometry](decline/README.md), 49 with COPD, a model with airway RNA improved squared error by 5.6% relative to clinical linear regression but only 0.05% relative to a clinical forest. [A smaller gene set and external comparisons](decline/FOLLOWUP.md) narrow the question for replication. [Urinary genistein](https://github.com/difflabai/osteoporosis-perturb-gan/blob/ad77d31/research/treatment/genistein/README.md) did not improve prediction of contemporaneous spirometry.

**Check the concentration as well as the compound.** In a [62-drug comparison](morphology/README.md), image features plus chemistry selected two real growth hits at the wrong concentration and scored zero in five. CellGemma with measured contrasts selected PP1 at the working concentration. Growth alone cannot settle a functional comparison.

**Use [the paired change in airway cells](cilia/README.md) for the differentiation comparison.** The mean and separate fits each got 12 of 12 directions right. The conditional fit got four. Improving cell-state prediction did not establish clinical value. [Figure and note for model developers](cilia/share.md) · [Which cells express EPHX2](cilia/TARGETS.md) A [masked inhibitor comparison](https://github.com/difflabai/alz-perturb-gan/blob/fc018733b4d67a77c63c6fab76247136c6500d19/research/treatment/ephx2/EXTENDED.md) correctly identified 80 of 96 airway predictions across seeds. The direct direction missed all four inhibitor pairs at the longer cap.

**Check each model against a simpler method.** [Separate ParticleGAN fits](current_v17/SEPARATE.md) restored training separation but missed the criteria on other donors. The [shared report](../../RESEARCH.md) now includes the exact picks and results for growth and two cellular assays. [Replay those tables](export_rounds.py) with `python -B research/treatment/export_rounds.py` from the project root.

**Quercetin at 1 µM is the stronger functional comparator.** In a [second library](airway/README.md), two close chemical neighbors of luteolin, apigenin and genistein, cleared the growth cutoff at 5 µM. Quercetin missed at both concentrations, yet a [separate study in COPD donor cultures](https://pubmed.ncbi.nlm.nih.gov/38468259/) reported better barrier resistance and more ciliated cells. Prioritize this measured function over a growth score. Of five choices each, both chemical methods found two growth hits, the original RNA rankings found one each, and the retrained ParticleGAN ranking found none.

**Luteolin was the common hit in the earlier panel.** In a retrospective comparison on 15 repurchased compounds, CellGemma scored against two measured COPD contrasts and CellGemma scored against our trained ParticleGAN generators each recovered two confirmed basal-cell growth hits in three choices. Ranking by the original two-donor growth average recovered none. Both RNA rankings selected luteolin. It also increased colony formation and bronchosphere size in the published study. The unresolved question is whether airway barrier function improves without impairing cilia or viability. Alveolar repair, breathlessness and lung function remain untested. [Human airway study](https://pmc.ncbi.nlm.nih.gov/articles/PMC12045047/) · [Prior data extraction](https://github.com/difflabai/copd-perturb-gan/pull/110)

**Two checks limit the original result.** The [current conditional models](current_v17/README.md) barely separated the two diagnoses. In a [paired biopsy comparison](bronchial/README.md), CellGemma’s budesonide prediction moved from last to first of six with [longer generation](length/README.md). Its lead over the best decoy remained uncertain. A measured bronchial-cell signature performed better at both budgets. Across [23,623 genes](current_v17/FULL_RNA.md), separate generators missed the best simple baseline on held expression error.

## What the models picked

We used all 15 Prestwick entries repurchased by the investigators. We knew the outcomes when choosing this analysis. We recorded the [comparison](growth/design.md) before generating this panel. The endpoint was increased proliferation on repurchase across a concentration series, measured in human airway basal cells. The prompts used alveolar type II (AT2) cells and one nominal concentration, 1 µM. The [source names and assay outcomes](growth/observed.csv) retain salt forms. The [model inputs](growth/panel.json) use the corresponding parents.

| Three-slot rule | Picks in order | Repurchase growth hits | Known increases in bronchosphere area |
| --- | --- | ---: | --- |
| Mean original growth Z | Dyclonine, chlorothiazide, pinacidil | 0/3 | All three unreported |
| CellGemma × weaker of two measured RNA scores | **Luteolin**, **leflunomide**, ceftazidime | 2/3 | Luteolin, leflunomide. Ceftazidime unreported |
| CellGemma × Unified v17 | Chlorothiazide, **rabeprazole**, **luteolin** | 2/3 | Luteolin. Rabeprazole failed. Chlorothiazide unreported |

**The sample cannot establish a winning method.** Seven of 15 increased growth. A random three picks would average 1.4 hits and have a 44.6% chance of at least two. The model lists share the same CellGemma responses and are correlated. No response beat the blank gap on all three references. Each ranking allocates three slots even when the third score is weak. The two measured references rank ceftazidime just ahead of ezetimibe by less than 0.00001 in projection units. [Full rankings](growth/choices.csv) · [Paired results](growth/paired.csv) · [All raw generations](growth/draws/)

In a **post hoc sensitivity check** we left out each of three prompt donors and each of three generation seeds in turn. Luteolin remained in the top three in all six omissions for both rankings. Leflunomide did so for the measured references only. These are overlapping subsets of the same predictions. The 15-compound panel had 153 predictions including 18 blanks. Active exposures matched themselves across seeds in 104/135 comparisons. [Omission results](growth/sensitivity.csv) · [Matches](growth/matches.csv)

## Lessons from the first growth panel

* **Luteolin** merits a low-concentration functional check. Published growth effects at nominal 1 µM for colony formation and 5 µM for bronchosphere size do not establish recovery. In a separate bronchial cell line at 50 µM, about 63% of the scratch remained open at 24 hours versus about zero in control. Exclude that concentration as a recovery lead. Check attainable free exposure in airway tissue before translation. [Scratch study](https://doi.org/10.3390/ijms252211999) · [Reanalysis](https://github.com/difflabai/copd-perturb-gan/pull/111)
* **Leflunomide** is a mechanistic comparator only. The growth hit was the parent. Oral exposure is largely to teriflunomide, and the [label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=320f63f2-fac3-4aee-aff8-85724e00ef52) warns about interstitial lung disease. The initial v17 direction favored teriflunomide over leflunomide in 9/9 matched batches but the Adams reference did so in only 2/9.
* **Daptomycin** loses priority. In the initial six-drug run, the primary cohort favored it over luteolin in 9/9 batches. The Adams reference favored luteolin in 9/9. That panel also included budesonide and ezetimibe. It matched 49/54 active exposures across seeds but none cleared the blank gap on all three references. All 72 initial and 153 follow-up generations reached the cap. Absolute RNA scores changed between panels, including a switch in the sign of luteolin’s median v17 score. [Initial comparisons](paired.csv) · [Repurchase panel](growth/summary.csv)

The current priorities are [a matched HDAC6 comparison](hdac6/share.md) and [a quercetin barrier reference](basal/function/README.md). For a claim of repair, measure barrier recovery after documented injury against matched vehicle in independent COPD airway donors. Check ciliary function and viability alongside the primary readout, with a positive recovery control. Record smoking and cessation history, disease severity and sampling site. Stop if increased growth accompanies delayed closure, impaired differentiation or loss of viable cells. A separate damaged alveolar system would be needed for any claim of alveolar repair.

## Inputs

Each profile is one emphysema donor from the [Emphysema Cell Atlas preparation](../../scripts/atlas.py). The optional exporter takes the resulting `atlas_logcp10k.tsv.gz` file. The [reference matrix](../../results/disease_signatures.csv.gz) includes GSE173896 (eight COPD and four exposed controls) and GSE136831 (Adams, mixed smoking histories). The weaker score is the lower of the two median blank-adjusted projections for a compound.

We [rebuilt six controls](current_v17/refit.py) on GSE173896 with the [ALZ Unified v17 settings](formulation.json) under ParticleGAN **0.18.0**. Every learned particle and generator parameter matched the [original six fits](https://github.com/difflabai/copd-perturb-gan/tree/48076e814489b35681688348a7edb6a37d01c9a0/research/alveolar_donor_transfer/weights) trained on 0.16.2. The controls intentionally omit labels from the penalty. The [corrected comparison](current_v17/README.md) uses them. Inference checks the version, model identity, training donors, formulation hash and reconstructed support. We evaluated every learned particle center under each diagnosis without sampling noise. For each fold and seed we back-projected the case-minus-control difference through the fold’s standardized PCA scoring transform, normalized the gene weights and averaged across fits, with zero weight on absent genes. [Gene weights](directions.csv) · [Earlier donor transfer results](https://github.com/difflabai/copd-perturb-gan/pull/91)

The generator learns a disease direction from overlapping primary donors. CellGemma supplies the drug response. This comparison cannot turn generator samples into additional patients.

## How to read the scores

This was a retrospective check of specific compounds. Existing results influenced panel selection. There were no new biological observations. The earlier [study protocol](../PROTOCOL.md) still governs a future test on unseen outcomes.

* Run [Google CellGemma E4B](https://huggingface.co/google/cellgemma-e4b/tree/6212145e0131d3744171739ea5232afc6aaa7c76) in bfloat16 with its Tahoe drug prompt and expression decoder. Each input is an average expression profile outside the model's original perturbation setting. Rank the top 1,000 expressed genes in the source and in the source shifted by the Tahoe mean. Supply the name, SMILES and nominal µM in [the panel](panel.json). Chemical identifiers refer to the structures submitted. A parent structure does not reproduce a formulation, tissue distribution or metabolism.
* Each batch uses one profile and one sampling seed (61, 127 or 293), rotating positions. Two identical synthetic blanks specify “none”, empty SMILES and zero concentration. They estimate how much the model varies when asked the same question twice. They are not biological vehicle controls. Truncate at 320 generated tokens, discarding the last word if it could be incomplete. Capping changes both gene coverage and the length features used by the decoder. Treat capped sequences as prefixes.
* Decode the signed genes into expression residuals relative to the shared mean. Project onto the negative of each reference vector scaled to unit length on available genes. Subtract the two blanks’ mean projection within that batch. Positive means movement opposite the reference relative to these prompts. The **blank gap** is the absolute difference between the two blank projections. Count a batch only when the change exceeds that gap on every reference. This is a descriptive noise check with two blanks. It gives neither a significance test nor a probability of benefit.
* Separately ask whether a response identifies its exposure. Center each active panel by subtracting its across-exposure mean vector. Match each centered response to the closest mean response from the other two seeds for that profile by cosine similarity, counting ties as misses. Similarity can reflect compound names, structure, concentration and generation artifacts. It does not establish accuracy.
* [Raw generations](draws/) · [Decoder projections](scores.csv) · [Paired changes](paired.csv) · [Medians and counts](summary.csv) · [Exposure matches](matches.csv) · [Disease model code](targets.py)

## Replay

From this directory, use Python 3.11 in a separate environment. The CPU check needs only the pinned Tahoe decoder files from Hugging Face and the files in this repository. It rebuilds the prompt digests, runs the saved local models, decodes the cached generations and compares all numerical tables. The recorded run used PyTorch 2.14.1+cu130 and RTX A6000 GPUs. Hugging Face access to the model is needed on a cold cache.

```sh
python -m pip install -r requirements.txt
python -B score.py --check
python -B score.py --panel growth --check
python -B growth/compare.py --check
```

To generate again, work in a copy of this directory with the relevant `draws/` directory moved aside. Run `python -B generate.py . growth` on a suitable GPU and repeat scoring without `--check`. Existing batches are reused after checking their configuration. Exact sampled strings can vary with the software and GPU. The [profile exporter](profiles.py) is optional. The input profiles are included.

## Earlier attempts

The [index of 118 earlier research PRs](previous.csv) links to the report at each archived head commit as well as the original review. The branch snapshot is from 11 December 2026. This PR starts from `main`. Its inputs include earlier data, findings and hypotheses. Use the number of participants, trials or independent measurements as appropriate. Each can appear in multiple reports.

### Where the evidence overlaps

| Current question | Earlier reports | What overlaps |
|---|---|---|
| [Walking, disease impact and breathlessness](activity/README.md) | [#19](https://github.com/difflabai/copd-perturb-gan/pull/19) [#55](https://github.com/difflabai/copd-perturb-gan/pull/55) [#56](https://github.com/difflabai/copd-perturb-gan/pull/56) [#59](https://github.com/difflabai/copd-perturb-gan/pull/59) | One Xiamen workbook. PR 56 already reported the same joint counts at 30 m. PR 59 covered breathlessness and withdrawals. The new [intersection](activity/breath.png) counts people meeting multiple criteria. |
| [Inspiratory training and daily activity](activity/README.md#what-else-did-the-randomized-comparisons-show) | [#34](https://github.com/difflabai/copd-perturb-gan/pull/34) [#55](https://github.com/difflabai/copd-perturb-gan/pull/55) [#61](https://github.com/difflabai/copd-perturb-gan/pull/61) and [#104](https://github.com/difflabai/copd-perturb-gan/pull/104) | The first three use the Tounsi study. PR 104 investigated the same INTAR-Step figure. Neither trial supplies a second estimate for the Xiamen program. |
| [Quercetin in cultures](basal/function/README.md) and [in people](basal/brushing/SYMPTOMS.md) | [#29](https://github.com/difflabai/copd-perturb-gan/pull/29) [#32](https://github.com/difflabai/copd-perturb-gan/pull/32) | The barrier effect and small symptom study were already known. Our checks bound donor pairing and connect expression to the published study without joining unidentified people. |
| [Airway growth](airway/README.md) and [image measurements](morphology/README.md) | [#110](https://github.com/difflabai/copd-perturb-gan/pull/110) [#111](https://github.com/difflabai/copd-perturb-gan/pull/111) | Published growth measurements inform the candidate choices. Wound closure, cell abundance and barrier function answer different questions. |
| [Lung models](current_v17/README.md) and [steroid response](decline/glucold/README.md) | [#91](https://github.com/difflabai/copd-perturb-gan/pull/91) [#93](https://github.com/difflabai/copd-perturb-gan/pull/93) [#94](https://github.com/difflabai/copd-perturb-gan/pull/94) | Several expression series recur, including GSE173896, GSE136831 and GSE36221. Treat each as a shared source. We do not infer patient matches from similar clinical features. |

This is a guide to the main overlaps. A shared citation can supply background only. Different citations can also describe the same participants. Use the study methods and source identifiers before combining evidence.
