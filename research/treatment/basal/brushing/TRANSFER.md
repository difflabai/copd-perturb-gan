# Would CellGemma have singled out the drug in the airway trial?

**The short answer changes with the reference gene.** We [specified this comparison](../BRUSH.md) after reading the trial but before digitizing the brushings. We asked which of eight nominal 1 µM responses most resembles the placebo-adjusted change in the trial. This checks agreement on selected RNA markers. The same trial helped us choose the drug and markers, so even successful identification could not establish prospective performance.

## Short forecasts

[At 320 tokens](short_ranks.csv), after the GAPDH normalization used for the published PCR data, quercetin ranked first among eight with a cosine of just 0.056 on the log scale. Without normalization it ranked seventh. A post hoc baseline predicting the same small increase on every gene matched eight directions and yielded cosine 0.519. The treatment forecast matched six. Subtracting the predicted GAPDH response by itself, with all other changes zero, produces that same uniform direction.

| Placebo-adjusted target | GAPDH subtraction | Quercetin cosine | Signs in agreement | Quercetin rank | Range omitting one gene at a time |
| --- | --- | ---: | ---: | ---: | ---: |
| Log ratio of means | Yes | +0.056 | 6 of 11 | 1 | 1–4 |
| Log ratio of means | No | −0.035 | 1 of 4 | 7 | 5–7 |
| Scaled mean change | Yes | +0.023 | 6 of 11 | 1 | 1–2 |
| Scaled mean change | No | −0.054 | 1 of 4 | 7 | 5–7 |

Only four genes had a nonzero [mean forecast](short_mean.csv) under quercetin. Seven acquired a positive sign entirely from the reference. In the [four profiles](short_profiles.csv), ELF3 itself was negative once and zero three times. GAPDH was negative in one *different* profile. Subtraction changed the mean ELF3 prediction from −0.0027 to +0.0036 log₂ units. This is poor support for calling ELF3 a predicted response.

The eight candidates have scores for 11 of 13 plotted markers. We cannot assign the TGF-β label to a unique gene, and the decoded vocabulary lacks CXCL8. We retained zero forecasts as zero in cosines and counted their directions separately. Removing ambiguous ELF5 and VGLL1 figure readings left the same four main ranks. Removing TP63 dropped quercetin to fourth on the adjusted log comparison. [All omissions](short_sensitivity.csv)

After seeing the adjusted short rank we [checked the offset](short_uniform.csv). Removing the mean across genes from each vector makes the correlation invariant to GAPDH. Quercetin then ranked sixth on log ratios and first on scaled changes. The apparent lead depends on the measurement scale. The uniform control and centering are exploratory.

## Longer forecasts and measured culture RNA

At [8,192 tokens](long_ranks.csv), the adjusted log comparison put quercetin first with cosine +0.136 and 6/11 matching signs. Without subtracting GAPDH it ranked seventh, at −0.254 with 3/11 signs. On scaled change it ranked second with subtraction and seventh without. A [constant increase](long_uniform.csv) did better on the log comparison (+0.519, 8/11 directions), and removing the mean put quercetin sixth. Both lengths failed on the [full paired RNA measurement](../README.md).

The [actual change in basal cultures](culture.csv) gave +0.438 with GAPDH on the log scale, matching just 6/11 signs. The cosine ranged from +0.431 to +0.450 after leaving out each culture donor. Its unadjusted cosine was +0.391 with 7/11 signs. On scaled mean change the adjusted comparison was +0.058. The [measured ELF3 change](culture_mean.csv) was +1.26 log2 units before GAPDH adjustment. These cross-study comparisons involve a selected marker panel, different cells and different times. They support asking about ELF3 in the actual brushings. They do not validate the model as a predictor of clinical response.

## Replay

Use the [research environment](../../requirements.txt) with the saved cell forecasts and [brushings](changes.csv). The code uses only impersonal profile numbers. When comparing donors, an omission removes a person's entire paired observation.

```sh
python -B -m unittest test_transfer
python -B transfer.py
python -B uniform.py
python -B transfer.py --long
python -B uniform.py --long
# Use the AIR folder in the basal data instructions.
python -B transfer.py --arrays "$AIR"
```
