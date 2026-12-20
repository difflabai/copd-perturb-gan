# Can a lung score help us choose a COPD medicine?

**Update.** [We tested individual people](FORMER.md). The airway score showed promise for later decline in 33 former smokers. It didn’t clear the checks for choosing a drug.

**We found a signal worth checking in other people. We would hold off on choosing a drug from it.** In ten groups of former smokers with COPD, the score from cells lining the air sacs tracked worse breathing. It also picked up a change with fluticasone. The result for added budesonide was unclear.

**What to test next.** Use airway samples from former smokers. When we matched both the tissue and smoking history, the score tracked lung function and picked up both inhalers. This was an extra check. A simple average matched ParticleGAN on breathing. We need to see whether this result holds in individual people and whether it can predict a change in what they can do.

![Across ten pools the air-sac model and average both scored 0.75. An extra airway comparison restricted to former smokers reached 0.80 and picked up both inhaler responses.](../../../docs/breathing.svg)

## How we found a fair comparison

We had [four people for an earlier air-sac test](LABELS.md). We found a different way to check the model in [public LungMAP data](https://www.lungmap.net/dataset/?dataset_id=LMEX0000009416&view=downloads). The [linked records for individuals](https://www.nature.com/articles/s41588-025-02480-z#data-availability) are still restricted.

The 178 sample labels share **18 group averages** for lung function. We used ten groups without cancer in which everyone was classified as a former smoker with COPD. We counted each group once, even when it supplied many samples. The one group without either COPD or cancer was made up of never smokers. That makes it a poor comparison for the effect of COPD after smoking. We asked whether our scores tracked **how impaired breathing was among the groups with COPD**.

Our [locked rule](https://github.com/difflabai/copd-perturb-gan/blob/56e05a61d54c4af40a49740909c4eac02862e013/research/treatment/current_v17/BREATHING_PLAN.md) used the amount of air someone can blow out in one second, expressed as a percentage of the expected amount (FEV1). Group averages ranged from 18.8% to 48.1%. The models had never been fitted to these measurements. We had seen the earlier treatment results.

| Training and test material | ParticleGAN | Measured average | Average after compression |
| --- | ---: | ---: | ---: |
| Air-sac cells, primary | 0.75 | 0.75 | 0.75 |
| Airway cells | 0.50 | 0.75 | 0.60 |
| Whole sample | 0.20 | 0.50 | 0.20 |
| Airway cells, training limited to former smokers | 0.80 | 0.80 | 0.80 |

We ranked groups by the gene score and by **lower** lung function. A correlation of 1 means identical order. Zero means no rank correlation. The numbers average the correlations for five female groups and five male groups. For the primary score those were 0.90 and 0.60. Combining all ten without matching by sex gave 0.41. Changing how we counted RNA gave 0.50. Adjusting for age and smoking exposure gave 0.72. Omitting any one pool gave 0.55 to 0.85.

Only 242 of 14,400 ways to shuffle the breathing measurements within sex gave at least 0.75 for that score. This is a small check on group averages. Measurements in a pool can come from the same people. We cannot audit individual overlap, see how long each person had stopped smoking or tell how an individual would respond. Some material may overlap with an earlier whole-lung evaluation from the same consortium. We kept it separate.

[Counts](breathing/coverage.csv) · [All 60 comparisons](breathing/correlations.csv) · [Differences from both averages](breathing/advantages.csv) · [Decisions](breathing/decisions.csv)

## Did an inhaler change the same genes?

We used the same 10,487 genes for both studies. The numbers measure agreement between the treatment-related change in airway samples and the direction toward people without COPD. Positive means the two point the same way. The ranges cover the middle 95% of 5,000 draws that resample people within each trial. They describe uncertainty in the RNA comparison, with the models held fixed.

| ParticleGAN trained on | Added budesonide | Fluticasone |
| --- | ---: | ---: |
| Air sacs | −0.08 (−0.18 to +0.05) | +0.17 (+0.07 to +0.22) |
| Airways | +0.30 (+0.10 to +0.38) | +0.39 (+0.18 to +0.43) |
| Whole lung | +0.08 (+0.01 to +0.11) | +0.09 (−0.03 to +0.17) |
| Airways, former smokers only in training | +0.21 (+0.04 to +0.30) | +0.37 (+0.21 to +0.40) |

The airway model improved on the measured average for added budesonide by +0.080 (+0.041 to +0.091). With fluticasone it scored 0.022 lower (−0.056 to +0.021). None of the three main models passed both the breathing and treatment checks. We kept the former-smoker analysis separate as planned.

* [DISARM](https://clinicaltrials.gov/study/NCT02833480) compared 16 participants on budesonide with formoterol against 20 on formoterol alone. The trial specified 400 μg of budesonide twice daily for 12 weeks. We used paired [airway brush samples](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE162120) with equal weight for smoking groups.
* [GLUCOLD](https://pmc.ncbi.nlm.nih.gov/articles/PMC3888587/) compared 37 participants on fluticasone propionate alone against 16 on placebo using paired [bronchial biopsies](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE36221) at six months. The study used [500 μg twice daily](https://pmc.ncbi.nlm.nih.gov/articles/PMC7562702/). See the [separate lung-function comparison](../decline/glucold/README.md).

The studies used different treatments, samples and times. We cannot choose between inhalers this way. Neither study measured drug levels inside the cells for this comparison. RNA cannot establish symptom relief, repair or acceptable harms. A useful follow-up would measure mucus clearance and barrier function alongside active exposure and cell survival. Any clinical evaluation would also need to track adverse events including [pneumonia](https://pubmed.ncbi.nlm.nih.gov/34464242/).

[All estimates](breathing/inhalers.csv) · [Paired differences](breathing/gains.csv) · [Combined decision](breathing/answer.csv)

## Why we set aside an apparently perfect result

In [six sorted cell samples](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE29133), every method placed all three COPD samples above all three comparison samples. The first group had 30 to 127.5 pack-years of smoking exposure. The other had 0 to 1.5. All nine pairs reuse those same six people. We cannot separate the disease from smoking history here. [All comparisons](breathing/sorted.csv)

## Verify the result

The [forecasts](https://github.com/difflabai/copd-perturb-gan/tree/6ab16acf76b57fa73813e755e1e672bd990b5488/research/treatment/current_v17/breathing) use ParticleGAN 0.19.0 Unified v21 on the [air sacs](LABELS.md), [airway](AIRWAY.md) and [whole lung](LUNG.md). The training sources differ as well as the tissues. See the [plan](BREATHING_PLAN.md) for the comparison rules and the [LungMAP glossary](https://www.lungmap.net/research/vocabulary/) for pooled observations. We used only the public pool summaries. We did not estimate individual membership or outcomes.

From here, use the [pinned environment](RELEASE.md). These checks need only the repository.

```sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=""
export PYTHONPATH=..:../trial_effects
python -B breathing_predict.py --check
python -B breathing_chart.py --check
python -B -m unittest test_breathing test_airway test_lung test_labels
```

For a full replay keep downloaded and derived observations outside git. Put the [LungMAP matrix](https://lungmap-breath-data.s3.amazonaws.com/LMEX0000009416/download/COPD_metacells.metasample.h5ad), [group labels](https://lungmap-breath-data.s3.amazonaws.com/LMEX0000009416/download/COPD_metasample_metadata.tsv), [sorted-cell array](https://ftp.ncbi.nlm.nih.gov/geo/series/GSE29nnn/GSE29133/matrix/GSE29133_series_matrix.txt.gz) and [probe annotation](https://ftp.ncbi.nlm.nih.gov/geo/platforms/GPLnnn/GPL570/annot/GPL570.annot.gz) in `ARCHIVE` under their original names. The [input digests](breathing/lock.json) must match. Set `PROCESSED` as in [the original study](RELEASE.md), `INPUT` as in [the lung comparison](LUNG.md) and `DATA` and `DISARM` as in [the airway comparison](AIRWAY.md#reproduce).

```sh
cache="$(mktemp -d)"
python -B lung_data.py "$INPUT" "$INPUT" "$cache" --check
python -B breathing_predict.py --build "$PROCESSED" "$cache" "$ARCHIVE" --check
python -B breathing_data.py "$ARCHIVE" "$cache"
python -B breathing_score.py "$ARCHIVE" "$cache" --check
python -B breathing_trial.py "$DATA" "$DISARM" --check
```

[Back to the drug search](../../../README.md)
