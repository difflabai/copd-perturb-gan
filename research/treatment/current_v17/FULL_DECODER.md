# Did longer answers help us pick drugs that made daily life easier?

**No. The one possible benefit ranked 13th of 25.** We had four places. Revefenacin ranked second with a [single prediction](EVERYDAY.md), fifth with [two positions](SECOND_GENE.md), 22nd with a short answer and 13th with a long one. Even that one result failed the trials’ stricter test. We found no new use for a medicine here.

![The four long-answer picks include three unclear comparisons and a miss. The short list also missed revefenacin.](../../../docs/decoder.svg)

The chart shows each drug picked by at least one method, plus revefenacin. The first three columns use ParticleGAN lung profiles. The short and long columns read different lengths of the **same responses** to the same prompts. The tissue column uses measured lung profiles with the long answers. Trial size uses enrollment alone. Each result reflects one prespecified comparison. Eight drugs missed and **16 lacked a usable comparison**. Unclear results stay open.

## What happened to the drugs?

The only signal was a four-point or larger improvement on a breathing questionnaire in 70 of 148 people on revefenacin and 46 of 136 on placebo. That is [about 14 extra responders per 100](EVERYDAY.md) at 12 weeks. The [second trial](https://clinicaltrials.gov/study/NCT02512510?tab=results) was less clear, and [neither passed after adjustment for multiple tests](https://www.accessdata.fda.gov/drugsatfda_docs/nda/2018/210598Orig1s000StatR.pdf#page=28). This was the 88 microgram arm. The [US product](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=6dfebf04-7c90-436a-9b16-750d3c1ee0a6) is 175 micrograms.

| Our four long-answer picks | What we could verify |
| --- | --- |
| 1. Glycopyrronium | [SHINE](https://pmc.ncbi.nlm.nih.gov/articles/PMC3844137/) includes a combination and its ingredients. We lack the exact statistical comparison for glycopyrronium alone at week 26. |
| 2. Tadalafil | [Veterans with COPD and pulmonary hypertension](https://pmc.ncbi.nlm.nih.gov/articles/PMC9053004/). Just 16 and 10 contributed to the [12-month medians](https://clinicaltrials.gov/study/NCT01862536?tab=results). The death imbalance merits review. Three of the five deaths on the tadalafil side preceded exposure. |
| 3. Alvelestat | The selected [trial results](https://clinicaltrials.gov/study/NCT00949975?tab=results) gave no qualifying test for our comparison. |
| 4. Arformoterol | The [12-month difference](https://pmc.ncbi.nlm.nih.gov/articles/PMC5804733/) favored the drug by 2.1 points, P = 0.051. The pooled result across visits answers a different question. |

[Exact outcome choices](everyday_choices.csv) · [Smoking history and severity](everyday_people.csv) · [Harms and missing reports by pick](full_decoder/picks.csv)

Measured and compressed tissue and trial size each found zero signals, one miss and three unclear comparisons in four. With a single favorable comparison, no method can meet our minimum of five. We also kept the [earlier, separate airflow test](TRIALS.md). Of 17 drugs there, ten cleared the test. The two-position method found **four in four**, the short answer three and the long answer only one, glycopyrronium. The long answer found one with measured tissue and three with compressed tissue. Easier airflow and a better daily life need separate checks.

## The model often changed its mind

We made 261 predictions for 27 drugs and two no-drug prompts with three tissue inputs and three draws each. At 1,024 tokens, 193 answers reached the limit. At 8,192, **170 still did**. The longer ParticleGAN drug responses had a median of 1,552 distinct genes, 779 repeated entries and four genes assigned both directions. One tetomilast answer had no gene in the scoring panel. We kept its zero values before subtracting the blanks. [Lengths](full_decoder/checks/lengths.csv) · [What counted](FULL_DECODER_CHECKS.md)

* The three separate runs shared **zero, one and zero** of four picks in their three pairwise comparisons. The chart uses the median score for each drug. [Compare the runs](full_decoder/stability.csv)
* Counting each gene once or dropping contradictory genes replaced tadalafil with icenticaftor. Using just one blank at a time kept only one of the four original picks either way. [Changed picks](full_decoder/checks/results.csv)
* Revefenacin scored in the desired direction three times. Only once did it beat an empty answer with the same blank correction. Only once did its projected change exceed the gap between blanks. [Check each drug](full_decoder/checks/drugs.csv)

Our next check is whether the predicted changes match [airway samples after inhaled treatment](INHALER.md). A longer list of genes by itself did little to resolve which drug to choose.

## Verify the results


[Plan](FULL_DECODER_PLAN.md) · [Frozen choices](https://github.com/difflabai/copd-perturb-gan/commit/3f124ccab0eec369c231579ff8ead6cbd78af793) · [Extra checks](FULL_DECODER_CHECKS.md) · [Answers by drug](full_decoder/picks.csv) · [All methods](full_decoder/summary.csv) · [Comparisons](full_decoder/paired.csv) · [Decision](full_decoder/decision.json)

From this directory in the [project environment](README.md), use the [pinned Google model](https://huggingface.co/google/cellgemma-e4b/blob/6212145e0131d3744171739ea5232afc6aaa7c76/README.md) as `GEMMA`. We used the Tahoe decoder on constructed tissue profiles. These scores predict gene changes and have no calibrated clinical units. The drug prompt used 1 µM. Trial exposures are separate. The [saved token IDs](full_decoder/draws/) let you replay the work on CPU. The last three commands also compare the files with the original model and decode the saved responses again.

```sh
export PYTHONPATH=..:../trial_effects
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
python -B full_decode.py --check
python -B full_rank.py --check
python -B full_eval.py --check
python -B full_sensitivity.py --check
python -B full_checks.py --check
python -B -m unittest test_full_decode test_full_checks
python -B full_infer.py "$GEMMA" --batch 10 --check
python -B full_decode.py "$GEMMA" --check
python -B full_sensitivity.py "$GEMMA" --check
```

For fresh sampling use a separate checkout, start with an empty `full_decoder/draws` directory and run `python -B full_infer.py "$GEMMA" --batch 10` on the recorded GPU setup. This command can resume existing batches. It writes a new inference record. Replays verify file hashes for the saved archive. A separate sample need not reproduce the same output bytes.
