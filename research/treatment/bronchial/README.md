# Does the correct drug look most like a measured airway response?

**Budesonide ranked sixth of six with 320 tokens and first with 8,192.** Neither budget distinguished the correct drug from the best decoy with confidence. A measured bronchial-cell signature matched the biopsy response better than every CellGemma prediction at either budget. Keep the culture measurement as the benchmark.

## Same drug, eleven people

The [randomized crossover](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE83233) gave each volunteer inhaled budesonide and placebo at separate visits. Each contributed one paired bronchial RNA difference at six hours. The volunteers were healthy men who did not smoke. We compared the mean change with six [frozen CellGemma predictions](../panel.json) in alveolar type II profiles from three people with emphysema and with an [experimental primary bronchial-cell response](https://pmc.ncbi.nlm.nih.gov/articles/PMC6357449/). The reference study itself compared cultures with the same volunteer series. Its culture-only entries supply a useful positive control. This is a reanalysis with a known relationship.

| Direction | Cosine with human response | Participant bootstrap 95% interval |
| --- | ---: | ---: |
| Budesonide from cultured bronchial cells | 0.187 | 0.115 to 0.195 |
| Budesonide from CellGemma | 0.004 | −0.020 to 0.022 |
| Ezetimibe from CellGemma, best of five decoys | 0.009 | −0.013 to 0.025 |

The modeled budesonide response fell short of the culture response by 0.183 (paired 95% interval 0.099 to 0.207). Its difference from the best decoy was −0.005 (−0.026 to 0.007). There is no clear separation among the six modeled drugs. Scoring included 15,317 shared symbols. Of the 230 selected experimental genes, 219 mapped. The exact paired sign-flip probabilities for positive agreement were 0.0044 for the culture score and 0.425 for the model. These one-sided checks assume exchangeable paired signs. Lacking visit sequence we cannot separate period and carryover effects.

The culture exposure was 100 nM, the model prompt was 1 µM, and the inhaled amount was 1,600 µg. Exposure inside airway cells is unknown. The predictions, biopsies and culture differ in cell type and treatment context. This result applies to this transfer test and token cap. Choosing ezetimibe as a therapy from its first-place rank would have no justification.

## Related treatment in COPD

In [GLUCOLD](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE36221), 37 people on fluticasone alone and 16 on placebo had both baseline and six-month biopsies. We combined the two arms that used fluticasone alone through month six. The cultured budesonide score was 0.030 (−0.003 to 0.043). CellGemma budesonide ranked second with 0.015 (0.001 to 0.025). Daptomycin ranked first with 0.021. The difference in similarity between the two steroid signatures remained uncertain. The [prior donor study](https://github.com/difflabai/copd-perturb-gan/pull/91) had already used GLUCOLD for a different RNA projection. This comparison uses the same participants and cannot count as independent replication of that report.

The measured change pointed toward the smoking controls under GSE173896 (+0.104, 0.032 to 0.149) and away under Adams (−0.078, −0.100 to −0.035). The current Unified v17 direction had a cosine of +0.014 (−0.008 to +0.039). These are defined on 14,970 shared gene symbols and cannot be compared numerically with an unnormalized projection. Disagreement across reference cohorts makes a claim of reversal particularly fragile. The [underlying trial](https://pmc.ncbi.nlm.nih.gov/articles/PMC3888587/) addressed clinical questions. This expression analysis has no participant-level lung-function, adverse-event or exacerbation outcome.

## Does a longer generation change the conclusion?

With [8,192 tokens](../length/README.md), the cosine for budesonide rose to 0.0144 (95% interval −0.0346 to 0.0541). Daptomycin was close behind at 0.0109. Their estimated gap of 0.0034 (−0.0142 to 0.0146) includes zero after reselecting the strongest decoy in each resample. The culture signature led budesonide by 0.173 (0.074 to 0.197). The prespecified lower bounds for both positive agreement and separation from the best alternative failed.

In the six-month COPD comparison with fluticasone alone, longer budesonide predictions ranked second with negative agreement (−0.0335). The culture signal was +0.0298. Daptomycin led all five secondary comparisons by rank, with negative similarity on three of them. Similarity to a steroid response does not demonstrate a therapeutic effect. The same people and contrasts were used at both budgets. [Scores](long_similarity.csv) · [Differences](long_advantage.csv) · [Counts](long_counts.csv)

## Audit and replay

[Fixed design](PROTOCOL.md) · [Trial samples, ages and sex](counts.csv) · [All six comparisons](similarity.csv) · [Paired differences](advantage.csv) · [Study files](download.py) · [Harmonization](sources.py) · [Analysis](validate.py)

Use Python 3.11 and the [pinned environment](../requirements.txt). The loader verifies the six public input files. No individual expression data are included here. The 5,000 participant resamples retain treatment-arm sizes. Recompute the strongest decoy within every resample. The concentration, treatment and donor limitations still apply when a bootstrap interval excludes zero. Secondary endpoints received no multiplicity adjustment.

```sh
python -B download.py /path/to/biopsies
python -B -m unittest test_validate
python -B validate.py /path/to/biopsies
python -B validate.py /path/to/biopsies --long
```
