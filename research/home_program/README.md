# How much pulmonary rehabilitation can people complete at home?

For stable COPD, a structured home program offered an alternative when travel made center attendance difficult. In an Australian trial, 73/80 people assigned home rehabilitation and 42/86 assigned center rehabilitation attended at least 70% of scheduled sessions. The home program met the trial’s walking-distance noninferiority threshold at completion. The one-year interval still allowed a clinically important walking disadvantage.

## Breathlessness and walking answer different questions

Both Maltais and Holland tested home versus center delivery with aerobic and resistance exercise. In Canada, 252 participants entered a four-week common education program followed by eight weeks of rehabilitation. The one-year modified intention-to-treat analysis included 107 home and 109 center participants. Holland randomized 166 Australians, mostly with moderate or severe COPD, to eight weeks of center treatment or a home visit and weekly physiotherapist calls. The home and center arms averaged 47 and 50 pack-years, respectively. Ten of 80 home participants and 18 of 86 center participants still smoked at entry. Fifty-four of 67 eligible patients who declined participation preferred center rehabilitation. [Canadian randomized trial](https://pubmed.ncbi.nlm.nih.gov/19075206/) · [Australian trial, Table 1 and participant flow](https://pmc.ncbi.nlm.nih.gov/articles/PMC5329049/)

| Outcome, home minus center | Estimate (95% CI) | Prespecified margin |
| --- | ---: | ---: |
| Canadian one-year breathlessness, CRQ points per item | +0.16 (−0.08 to +0.40) | 0.5 points |
| Australian one-year breathlessness, intention to treat | +0.01 (−0.40 to +0.42) | 0.5 points |
| Australian one-year breathlessness, completers | −0.11 (−0.60 to +0.39) | 0.5 points |
| Australian six-minute walk at program end | +18.6 m (−3.3 to +40.7) | 25 m |
| Australian six-minute walk at one year | −5.1 m (−29.2 to +18.9) | 25 m |

Higher values favor home treatment. Both one-year main analyses kept the breathlessness interval inside ±0.5 points per item. The Australian completer analysis crossed the lower limit. Completing treatment is a post-randomization event, and the groups had different completion rates. On walking distance, the lower limit stayed above −25 m at program end and fell below it at one year. There were no intervention-related serious adverse events in Maltais and no reported rehabilitation adverse events in Holland. [Canadian primary analysis](https://pubmed.ncbi.nlm.nih.gov/19075206/) · [Australian Table 2 and completer analysis](https://pmc.ncbi.nlm.nih.gov/articles/PMC5329049/) · [Reproduced margin comparisons](margins.csv)

## Does better attendance repeat?

Holland’s completion difference was +42.4 percentage points (95% CI +29.2 to +53.6). The home program scheduled eight contacts and the center scheduled sixteen. In Hansen’s Danish trial of severe COPD, 49/67 with supervised telerehabilitation and 42/67 at a center attended at least 70% of sessions, a smaller +10.4 points (−5.3 to +25.5). Remaining in the program for its full duration gave a different comparison, 57/67 versus 43/67. In Holland, 28/80 versus 37/86 were hospitalized over one year (−8.0 points, −22.2 to +6.7). Attendance cannot establish an admission benefit. [Danish randomized trial](https://pmc.ncbi.nlm.nih.gov/articles/PMC7231436/) · [Australian trial](https://pmc.ncbi.nlm.nih.gov/articles/PMC5329049/) · [Direct count comparisons](count_results.csv)

The Australian home delivery model also faced a different comparison in 58 people with mild COPD and mean FEV1 of 90% predicted. Against weekly social calls, the end-of-program walking difference was −3 m (95% CI −64 to +58). That trial leaves the added benefit over contact uncertain. The strongest practical evidence here concerns offering a structured alternative to center rehabilitation for stable, eligible patients and reassessing function as well as attendance. [Mild COPD randomized trial](https://pubmed.ncbi.nlm.nih.gov/31880078/)

## Could the Canadian result predict Australian breathlessness?

ParticleGAN predicted a one-year difference of +0.061 CRQ points per item, with central 80% prediction interval −0.133 to +0.532. The observed result was +0.010. Its absolute error was 0.051, compared with 0.010 for a forecast of no difference. The observed contrast changed by −0.15 points per item across the two trials (approximate 95% CI −0.63 to +0.33). Use the randomized estimates and delivery details when judging the service. [Frozen forecasts](forecasts.csv) · [All methods](scores.csv) · [Observed contrasts](results.csv)

## Reproduction and interpretation

The earlier discrepancy model was fit on eight pairs of drug trials from the other two diseases. Its four saved fits use ParticleGAN 0.16.2 and the exact Alzheimer’s Unified v17 configuration, with seeds 22 and 251 for each of the two transport settings and 3,000 updates per fit. The historical model learns how far one trial estimate can move from another in units of their combined standard error. It has no patient, comparator-intensity or therapist-level features. Here the home programs are external tests. The two extra reference forecasts center on no effect and on half of the earlier effect. The primary model missed the prespecified comparison. [Design](PROTOCOL.md) · [ALZ formulation](../patient_outcomes/formulation.json) · [Historical training curves and weights](../confirmation_drift/fits/)

The forecast file was committed before entering the later trial estimate into the scoring directory. At prediction time only the earlier effect, published target interval width and frozen historical distributions are used. These are forecasts of a reported estimate conditional on its precision. They cannot predict an individual’s outcome. All underlying trials were already public. From the repository root in the treatment research environment, run the following commands.

```sh
python -B research/verify_formulation.py --check-pypi
python -B research/replay_treatment.py
```
