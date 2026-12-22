# Did our model find anything when we included trials of combination inhalers?

**Three picks, three possible benefits, and a tie with choosing the largest trials.** The clearest result was for budesonide added to two inhaled medicines. Our earlier [25-drug ranking](SECOND_GENE.md) never had that choice. All three already appear in COPD treatments in Europe, including [Incruse](https://www.ema.europa.eu/en/medicines/human/EPAR/incruse-ellipta), [Trixeo](https://www.ema.europa.eu/en/medicines/human/EPAR/trixeo-aerosphere) and [Onbrez](https://www.ema.europa.eu/en/documents/product-information/onbrez-breezhaler-epar-product-information_en.pdf#page=2). This is a check on the search method, with no new treatment to recommend.

**Why we flagged budesonide.** Confirmed pneumonia was more common in ETHOS even though fewer people left for adverse events. [See both counts and check all three picks](COMPLETION.md).

**Could we tell who benefits from budesonide?** We found a change in airway samples. One gene took the drug from first to eighth when we left it out. Smoking history did not clearly separate the responses. [See the 36-person check](INHALER.md)

![Ranks for six COPD drugs. The model and trial size both put umeclidinium, budesonide and indacaterol first. Measured tissue put budesonide fifth.](../../../docs/comparators.svg)

[All trial results](comparators/results.csv) · [Serious events and deaths](comparators/harms.csv) · [Who was studied](comparators/population.csv)

## What did those three picks change?

All three tests were secondary. People answered questions about breathing, activity and the impact of lung disease on daily life. A lower total score on the St George’s Respiratory Questionnaire is better. Some trials report the average change and others the fraction of people who improved by at least four points. Those numbers have different meanings.

| Rank | Drug added to existing inhalers | What happened |
| ---: | --- | --- |
| 1 | [Umeclidinium](https://clinicaltrials.gov/study/NCT02164513?tab=results) with fluticasone furoate and vilanterol | At 52 weeks, 1.8 points better on average. 3,318 versus 3,026 analyzed. P < 0.001. |
| 2 | [Budesonide](https://clinicaltrials.gov/study/NCT02465567?tab=results) with glycopyrronium and formoterol | At 24 weeks, 1,068 of 2,119 improved versus 893 of 2,096. The adjusted odds ratio was 1.36, P < 0.0001. |
| 3 | [Indacaterol](https://publications.ersnet.org/content/erj/42/suppl57/p756) with glycopyrronium | At 64 weeks, 2.07 points better on average. 600 versus 564 at that visit. P < 0.01. |

The patients included current and former smokers with at least ten pack-years and previous attacks. Trial populations, devices and background treatment differ. No comparison here estimates a separate effect after smoking cessation. The rankings do not say how the three medicines would compare in one person.

**Budesonide was the only pick that passed our larger benefit check.** We required at least five extra responders per 100 or four points in the average score. In [ETHOS, table 23](https://www.accessdata.fda.gov/drugsatfda_docs/nda/2021/212122Orig1s000MultidisciplineR.pdf#page=67), we calculate 7.8 extra responders per 100 at week 24 (unadjusted 95% interval 4.8 to 10.8). The lower end falls just below five. Over 52 weeks, [confirmed pneumonia](https://dailymed.nlm.nih.gov/dailymed/fda/fdaDrugXsl.cfm?setid=715433dc-cb2b-43ea-b6df-c5b4177adc6c&type=display) was 4.2% versus 2.3%. Serious events affected 426 of 2,144 versus 433 of 2,125. We [matched both outcomes over a year](ETHOS_YEAR.md). The reports still leave out who had both outcomes.

## Did it repeat?

* [KRONOS, table 67](https://www.accessdata.fda.gov/drugsatfda_docs/nda/2021/212122Orig1s000MultidisciplineR.pdf#page=336) used the same other ingredients. At 24 weeks the reported difference was 6.06 extra responders per 100 (95% interval 0.30 to 11.82). No recent attack was required. The testing sequence prevented a formal claim.
* On formoterol alone, [TELOS](https://www.accessdata.fda.gov/drugsatfda_docs/nda/2021/212122Orig1s000MultidisciplineR.pdf#page=338) and [SOPHOS](https://www.accessdata.fda.gov/drugsatfda_docs/nda/2021/212122Orig1s000MultidisciplineR.pdf#page=340) had about 6.5 and 7.6 extra responders per 100 at different visits. A [dry powder comparison](https://clinicaltrials.gov/study/NCT01069289?tab=results) favored budesonide by 1.6 points in the reported model. Our crude interval from the arm means includes no difference. The [different-device trial](https://clinicaltrials.gov/study/NCT02157935?tab=results) is separate.
* In an [earlier model test](AIRWAY.md), ParticleGAN matched the measured RNA change in airway samples from 16 and 20 people better than an average or compression alone. The change in lung cells cannot tell us who will feel better. The randomized questionnaire results above are a separate measurement. No evidence here shows repair of existing damage.

## Did ParticleGAN help?

We recovered 22 of 35 trial records. Twelve also appear in an [earlier trial review](../direct_trials/records.csv). None was in the previous daily outcome ranking. The main six-drug list covers four groups of related targets. An ordinary ranking by total enrollment matched all three picks in order. Compressing tissue to eight numbers and putting it back together also found the same three. Starting CellGemma with measured tissue exchanged budesonide for **navarixin**. In the [planned comparison](https://clinicaltrials.gov/study/NCT00441701?tab=results) nobody started either arm. That is a missing comparison.

| How we picked | Results of three picks | Larger effects |
| --- | --- | ---: |
| ParticleGAN and CellGemma | 3 signals | 1 |
| Compressed tissue and CellGemma | 3 signals | 1 |
| Measured tissue and CellGemma | 2 signals, 1 unclear | 0 |
| Largest trials | 3 signals | 1 |

Four of six already had a signal. Picking three uniformly at random gives three known signals one time in five. [Glycopyrronium](https://clinicaltrials.gov/study/NCT01917331?tab=results) was fifth, with a 1.69 point advantage at week 52. [Formoterol](https://clinicaltrials.gov/study/NCT02796677?tab=results) was sixth, with 130 of 270 responders versus 188 of 383 on aclidinium alone. Against the measured list the one extra known signal becomes zero or one under different outcomes for navarixin. Resampling target groups gives a range of zero to three. All three tissue methods and enrollment found two of two on the five same-background additions alone. Budesonide is the only newly covered parent drug among these six. There is no comparison of two previously unseen drugs here.

**The broader test gave two signals and two missing results in four picks from ten drugs.** It uses RNA at drug targets. Trial size gave three signals. Looking only at the three newly covered parents, the model picked GSK2881078, where only a 90% interval was available. Trial size picked budesonide. [Itepekimab](https://clinicaltrials.gov/study/NCT04751487?tab=results) had a former-smoker arm but no qualifying test for our chosen comparison. The mepolizumab and lebrikizumab results apply to the selected marker groups and questionnaire only.

**When two drugs went head to head, we got one of two winners.** We picked umeclidinium over salmeterol in [EMAX](https://clinicaltrials.gov/study/NCT03034915?tab=results) but tiotropium over indacaterol in [INTENSITY](https://pubmed.ncbi.nlm.nih.gov/21622587/). The trials favored umeclidinium by 1.94 and indacaterol by 2.1 points. Both pairs share target families. [GLOW5](https://link.springer.com/article/10.1186/1471-2466-14-4) showed no clear winner. The [two forms of formoterol](https://clinicaltrials.gov/study/NCT00250679?tab=results) lacked a matched test. We kept four other comparisons involving a pool, an extension, a dose change or a different device out of both scores.

**What to check next.** Use the same inhaler background in an independent trial, separate former and current smokers and compare questionnaire response, attacks and pneumonia together. That could help identify who benefits most. Our model cannot make that choice from these data.

## How to read the comparison

Our [original filter](EVERYDAY_PLAN.md) required one readily identifiable placebo. We reviewed every other qualifying trial it rejected at that step. We saved the [study rules](https://github.com/difflabai/copd-perturb-gan/commit/5e1281750b4e5a30c6aaa4458ce8f6bb5e140976) and [one comparison or exclusion per record](comparators_review.csv) before scoring. Then we [froze the choices](https://github.com/difflabai/copd-perturb-gan/commit/4821450d9633549bb1400a7122add7089a243004) before collecting the new trial results. This is retrospective. Some results and previous reviews were already known. Publication, missing visits and incomplete reporting can all change the apparent performance.

We used the same [ParticleGAN 0.19.0 training](LABELS.md), measured tissue and compressed control. For small molecules we read Google's [CellGemma](SECOND_GENE_PLAN.md) predictions of increases and decreases in gene activity. We reused matching prompts and ran each of 2 new molecules twice on four inputs. All new vectors matched. The common concentration of 1 µM permits comparison only. The model cannot infer drug levels in a particular tissue, patient dose, treatment order or tolerability. The separate target method uses the size of the RNA change at a drug target. A target can be shared by several treatments and its RNA alone cannot establish the effect of a drug.

We count a signal when a prespecified comparison favors the drug at a two-sided P below 0.05, or with a 95% interval excluding no difference if a P value is absent. We keep reported adjustments. Many tests are secondary, with no correction for multiple comparisons. An unclear result earns no credit and stays separate from a miss. Missing safety information stays missing. We prefer the adjusted treatment test. Our extra intervals use the raw group numbers. [All grading rules](COMPARATORS_PLAN.md) · [Source and arm choices](comparators_choices.csv) · [How we located the right arms](comparators/protocols.csv).

For different comparisons of the same drug we used the largest enrolled study per ingredient. Ranking by trial size uses total enrollment across the study. We used the same number of picks for every method. We report the chance of as many known signals in a uniform sample without replacement and resample related target groups 5,000 times with the picks fixed. The resulting ranges are sensitive to the few groups available. No list had the five signals and five misses required to support a new ranking rule.

[Locked ranks](comparators/list.csv) · [Direct predictions](comparators/pairs.csv) · [Direct grades](comparators/pair_grades.csv) · [Target coverage](comparators/targets.csv) · [Panel sizes](comparators/coverage.csv) · [List results](comparators/summary.csv) · [Paired comparisons](comparators/paired.csv) · [Decision](comparators/decisions.json) · [Trial snapshot](comparators/reports.csv)

## Verify the saved results

Use the [project environment](README.md) in this directory. These checks use the saved responses and require no accelerator.

```sh
export PYTHONPATH=..:../trial_effects
python -B comparators_infer.py --check
python -B comparators_rank.py --check
python -B comparators_read.py --check
python -B comparators_eval.py --check
python -B comparators_chart.py --check
python -B -m unittest test_comparators test_comparator_results
```

To reconstruct the trial assignments, use the [15 December protocol directory](everyday/source.json) described in the [daily study](EVERYDAY.md) as `PROTOCOLS` and the additional results cache as `CACHE`. For a fresh download use `comparators_collect.py "$CACHE" --download` in a separate checkout and an empty external directory. A later snapshot can change results and needs a new review. The archived reports use the registry snapshot dated 18 December 2026.

```sh
python -B comparators_panel.py "$PROTOCOLS" --check
python -B comparators_collect.py "$CACHE" --check
python -B comparators_read.py "$CACHE" --check
```

To repeat inference on the pinned model, use `python -B comparators_infer.py "$GEMMA" --check` with the [same model files and environment](SECOND_GENE.md). [Prompt and replay checks](comparators/diagnostics.csv) · [Input hashes](comparators/inputs.json)
