# Did ten thousand more genes help us detect a drug response?

**The wider panel did not improve the budesonide test.** Using 11,547 genes gave a slightly smaller score than using 790. ParticleGAN beat the raw tissue average. The same average compressed to eight numbers did a little better still.

We asked whether adding budesonide to formoterol shifted airway gene activity away from the whole-lung pattern of COPD. We used [the same people before and after treatment](../tissue_check/DISARM.md) in [DISARM](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE162120). There were 16 people on the combination and 20 on formoterol alone. We compared the changes between groups and gave current and former smokers equal weight. The [lung profiles](LUNG.md) came from a different study of former smokers.

**We would keep the earlier smoking-matched airway comparison.** Its score of +0.324 on 861 genes in the [same people](../tissue_check/README.md) came from a different tissue profile and a different panel. It had a borderline exact result (p = 0.045). Neither test shows whether anyone breathed more easily. Improvement in measured mucus clearance with preserved barrier function would be a separate reason to study a drug.

## Same samples, different genes

Higher is closer to the direction we hoped for. Zero means no alignment. Negative means the change ran the other way. The scores run from −1 to +1. They measure direction in RNA, with no units of patient benefit.

| Genes in the comparison | Number | ParticleGAN | Direct average | Average in eight dimensions |
|---|---:|---:|---:|---:|
| Small panel | 790 | +0.083 | +0.030 | +0.089 |
| Extra genes alone | 10,757 | +0.072 | +0.030 | +0.078 |
| All shared genes | 11,547 | +0.072 | +0.030 | +0.079 |

The all-gene result for ParticleGAN was +0.072 (95% interval +0.008 to +0.102). The planned two-sided test of change along the predicted direction gave p = 0.0674. The [differences in score](treated/paired.csv) were as follows.

* Against the original panel −0.0101 (−0.0297 to +0.0186).
* Against the direct average +0.0422 (+0.0146 to +0.0500).
* Against the average in eight dimensions −0.0063 (−0.0078 to −0.0021).

We used the same people in each of 5,000 paired resamples with replacement. The p-value compares projections under 10,000 shuffled treatment assignments. The interval describes scores under resampling. Those calculations address different questions.

The new score was +0.045 in current smokers (6 on combination and 10 on formoterol alone) and +0.083 in former smokers (10 and 10). Neither subgroup was conclusive. Keeping only participants with stable smoking status left 15 and 19 with a score of +0.068. Changing the count scale from 10,000 to one million gave +0.109 (p = 0.009). That sensitivity result cannot replace the planned test.

The score was +0.010 for a different combination that also changed the partner drug. The [earlier fluticasone comparisons](../tissue_check/REPLAY.md) gave +0.089 at six months, −0.033 at 30 months and −0.158 after withdrawal. Salmeterol at six months also gave +0.080. In healthy volunteers, the six-hour budesonide score was −0.027. These tests reuse participants and differ in timing, tissue and control.

## How stable was the result?

- On all genes, leaving out one person at a time gave +0.062 to +0.078. Removing CD164, the strongest individual contributor, gave +0.071.
- 86 genes never varied in these treatment samples. Removing them gave +0.073.
- We checked 1,000 random panels of 790 genes from the same set of 11,547. The small panel scored higher than 63.8% of them, counting ties as half. Their middle 95% spanned +0.016 to +0.131. Shared genes and additional measurements do not increase the number of people.

We carried forward the three [profiles](CONTEXT.md) before converting them to text. The generator used ParticleGAN 0.19.0 with Unified v21, both groups in each update, two seeds and three training folds. For each tissue profile we took the negative cosine of the two changes after subtracting each one's mean across the same genes. We checked the original gene measurements before widening the panel. This was a retrospective test on public data. We knew the earlier results.

[Plan saved before this comparison](https://github.com/difflabai/copd-perturb-gan/commit/ed3a2c38f00722f55494b8691f577a34c5694d4e) · [All responses and checks](treated/response.csv) · [Random gene sets](treated/sampling.csv) · [Decision](treated/decision.json)

## Reproduce the results

Use the [earlier airway inputs](../tissue_check/REPLAY.md) as `DATA` and the [paired DISARM inputs](../tissue_check/DISARM.md) as `DISARM`. Use the [profile environment](CONTEXT.md) with the same CPU thread limits. Run here.

```bash
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
unset MKL_CBWR
python -B -m unittest test_treated
python -B treated_score.py "$DATA" "$DISARM" --check
```
