# Can we recognize the inhaler people took?

**No. The model recognized its own predictions for seven out of seven repeated drugs. It put the inhaler people took first in zero of four comparisons.** In the main COPD test, budesonide came 25th of 29. The prediction cannot tell us who would breathe easier or have fewer flare-ups.

![Seven of seven repeat predictions matched with ParticleGAN, three with measured tissue and two with compression. The actual inhaler ranked 25th, 27th, 20th and second among 29 drugs.](../../../docs/inhaler-decoder.svg)

## What did ParticleGAN add?

We ran Google CellGemma twice on the same seven medicines in different batches. Each time we averaged three answers and removed the response common to the drugs. We then tried to pair up the answers without using the names. **ParticleGAN’s lung input gave all seven correct matches**, measured tissue gave three and compressed tissue gave two. Looking up the matches in reverse gave seven, four and three. These were the same seven molecular prompts for each tissue, with fresh model draws.

* The individual runs with ParticleGAN got **five, three and four** right. Averaging helped. Only one of [5,040 ways to assign seven names](inhaler_decoder/cells/repeat.csv) gives seven matches. We calculated this after seeing the result. These repeats cannot establish accuracy on new drugs or patients.
* Using only the first 1,024 tokens gave six matches with ParticleGAN. Of our 99 new answers, [75 reached the 8,192-token limit](inhaler_decoder/responses.csv). We kept short and conflicting answers. The [ParticleGAN 0.19.1 replay](RELEASE.md) reproduced all 288 saved model fields. We retained the earlier profiles and added fresh CellGemma answers for the missing and repeated drugs.

## What happened in the airway samples?

We compared the change measured after treatment with 29 predicted drug responses, using 9,912 genes. Rank 1 is the closest match. The last column shows how often the correct drug beat all 28 alternatives when we resampled whole people 5,000 times. It is a test of group averages. No individual was classified.

| Actual added drug | People with paired samples | Earlier rank | Longer answer | Closest prediction | First in resampling |
|---|---:|---:|---:|---|---:|
| Budesonide, [COPD at 12 weeks](https://clinicaltrials.gov/study/NCT02833480) | 16 vs 20 | 2 | **25** | Olodaterol | 0% |
| Budesonide, [healthy at six hours](https://pubmed.ncbi.nlm.nih.gov/28116096/) | 11 crossed over | 25 | **27** | Mometasone furoate | 0% |
| Salmeterol, [COPD at six months](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE36221) | 14 vs 37 | 5 | **20** | Olodaterol | 15.3% |
| Salmeterol, same trial at 30 months | 10 vs 17 | 15 | **2** | Ensifentrine | 30.6% |

These are four comparisons in three studies. The COPD budesonide groups both took formoterol. The salmeterol groups both took fluticasone. The later visit reused people. We cannot assume that people without paired samples had similar results.

**What fixed the one-gene problem?** In our [earlier nine-drug ranking](INHALER.md), VIM accounted for 58% of the budesonide match in COPD. Using the longer answer cut its contribution to 1%. Budesonide then ranked sixth of nine and 25th of 29. Deleting any single gene left it 25th or 26th. The gap to the best rival fell by 0.144 compared with the earlier two-position reading, with a paired 95% range from −0.183 to −0.055. Stability alone was a poor guide.

**Could a different input rescue the result?** With measured tissue the four longer ranks were 13, 12, 1 and 18. With compression they were 9, 25, 27 and 6. Neither met our repeat requirements. Replacing all seven repeated profiles with the new batch gave ParticleGAN ranks of 23, 27, 20 and 3. The smaller 727-gene panel gave 25, 20, 22 and 19 in the original batch. None passed. We [recorded one unavailable gene deletion](INHALER_OMISSION.md) for a control.

[Every drug rank](inhaler_decoder/ranks.csv.gz) · [All control comparisons](inhaler_decoder/summary.csv) · [Paired differences](inhaler_decoder/differences.csv) · [Single gene changes](inhaler_decoder/terms.csv)

## Can we see where the prediction breaks down?

We asked which response looked more like budesonide and which looked more like formoterol, using [bronchial cells from six donors](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE161805). **The model preferred formoterol for both drugs.** When we allowed all 29 drugs, budesonide ranked ninth and formoterol fifth. The model chose olodaterol for both. The average advantage of the correct pairing over swapped names was +0.004, with a 95% range from −0.002 to +0.010. Eighteen of the 64 possible swaps within donors gave a difference at least as large in either direction.

The direction reversed in a [separate cell line](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE115830) at six hours. With four drugs at two hours, the correct pairing ranked last of the 24 assignments by average match. Two drugs came from other experiments and the actual exposures differed from the 1 µM prompts. These tests cannot identify the cause of the mismatch.

**Did measured drug responses work any better?** We compared the two measured drug patterns to airway samples from people given budesonide. We required a positive match to budesonide and a closer match than to formoterol, even at the lower end of both 95% ranges. This extra check was planned after seeing the initial estimates.

| Source of the six-hour drug response | Healthy volunteers | People with COPD |
|---|---|---|
| Six donors, drugs given separately | Both checks passed | Favored formoterol, uncertain |
| Six donors, each drug added to the other | Both checks passed | Favored formoterol |
| Cell line, drugs given separately | Both checks passed | Both checks passed |
| Cell line, each drug added to the other | Both checks passed | Budesonide match uncertain |

We [resampled participants and culture donors together](inhaler_decoder/cells/resample.csv). For single drugs in the six donors, budesonide’s lead was +0.209 in healthy volunteers (95% range +0.092 to +0.226) and −0.034 in COPD (−0.063 to +0.004). Donor counts stay at six. The cell line adds none. Differences in sampling, timing and background treatment could also explain the split.

**Decision.** Keep actual airway and symptom measurements as the test of a candidate. The next useful comparison would use comparable sampling times and the same background treatment in people with COPD. A model would have to predict a difference in breathing, daily activity or attacks from information available before treatment. For inhaled steroids, track harms including [pneumonia](COMPARATORS.md).

[Paired culture results](inhaler_decoder/cells/paired.csv) · [Four-drug comparison](inhaler_decoder/cells/four.csv) · [Transfer to participants](inhaler_decoder/cells/trial.csv) · [All culture ranks](inhaler_decoder/cells/cell_ranks.csv)

## What was fixed in advance?

This is retrospective work on public studies with known treatments. We [specified the comparison](INHALER_DECODER_PLAN.md), [saved the new predictions](https://github.com/difflabai/copd-perturb-gan/commit/97fd271ae17f6ef955db479172ca64568b89a1be) and then checked the real airway samples. The [laboratory comparison](INHALER_CULTURES.md) and [additional resampling](INHALER_RESAMPLE.md) came later. The model used the same ALZ settings and mixed labels. See the [earlier study](MATCHED.md) for the lab data and [dose and gene controls](../pde4/PROTOCOL.md) for the two other drugs.

From this folder, use the [study environment](RELEASE.md), pinned [CellGemma snapshot](FULL_DECODER.md), [clinical data](INHALER.md) and [culture cache](MATCHED.md). Commands through the unit tests can verify the archived data without a GPU or raw download. The remaining commands check the frozen model and reprocess the original inputs.

```sh
export PYTHONPATH=..:../trial_effects
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
python -B active_receipts.py --check
python -B inhaler_decode.py --check
python -B inhaler_evaluate.py --check
python -B inhaler_cultures.py --check
python -B inhaler_resample.py --check
python -B -m unittest test_inhaler_decoder
python -B inhaler_infer.py "$GEMMA" --check
python -B inhaler_decode.py "$GEMMA" --check
python -B inhaler_evaluate.py "$DISARM" "$DATA" --check
python -B inhaler_cultures.py "$MED" "$DISARM" "$DATA" --check
python -B inhaler_resample.py "$MED" "$DISARM" "$DATA" --check
```

For new sampling, use a fresh checkout and an empty `inhaler_decoder/draws` folder. Run `python -B inhaler_infer.py "$GEMMA"` then `python -B inhaler_decode.py "$GEMMA"`. The [stored draws](inhaler_decoder/draws) define the reported predictions. A different run may produce different text.
