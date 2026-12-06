# Does adding balance training to pulmonary rehabilitation prevent falls?

In Hao’s multicentre trial the one-year fall rate was 1.28 per person-year in both groups. Everyone received usual pulmonary rehabilitation. The intervention added 90 minutes of weekly balance training, initially including two supervised sessions. Forty-four of 91 intervention participants who reported falls data achieved at least 70% of the planned dose. Balance and chair-stand performance improved immediately after rehabilitation, while fall and injurious fall rates showed no clear benefit. The observed injurious fall rates were 65 versus 66 per 100 person-years. These results give a service no demonstrated incremental fall reduction to budget for this added program. [Hao trial, Tables 1–3](https://doi.org/10.1186/s12890-024-03215-2)

Of 258 people who consented, 245 were randomized and 178 provided falls data. Among these 178, mean smoking exposure was 47 pack-years, mean post-bronchodilator FEV1 was 51% predicted and 44% had fallen in the preceding year. Current smoking and cessation status were unavailable for this analysis. At least one fall was reported by 41/91 with added balance training and 33/87 with usual rehabilitation. Assigning arbitrary binary fall status to the 34 and 33 missing participants gives an intervention-minus-control risk difference from −22.2 to +32.5 percentage points. This calculation holds observed classifications fixed, even for participants with partial diaries. The trial’s multiple-imputation analysis also found no clear reduction. [Trial flow and analysis](https://doi.org/10.1186/s12890-024-03215-2) · [Missing-status calculation](faller_sensitivity.csv)

The protocol anticipated 1.20 falls per person-year under usual rehabilitation and 0.84 with balance training, a planned reduction of 36 events per 100 person-years. Using that advance comparator input, the model forecast 1.05 (band 0.58–1.89). Supplying the later observed comparator instead gave 1.29 (0.72–2.32). Carrying the protocol comparator forward missed the observed active rate by 0.08, compared with 0.23 for the primary model. Neither input resolved the direction of effect. Both forecasts concern the same randomized trial. [Published design assumptions](https://pmc.ncbi.nlm.nih.gov/articles/PMC5715200/) · [Scored forecasts](scored.csv)

## Fall rates per person-year

| Trial and comparator input | Comparator | Model | Prediction band | Observed exercise rate | In training range |
|---|---:|---:|---:|---:|:---:|
| Hao, observed control | 1.28 | 1.29 | 0.72–2.32 | 1.28 | Yes |
| Hao, protocol control | 1.20 | 1.05 | 0.58–1.89 | 1.28 | Yes |

## How well did the model transfer?

Eleven community trials supplied training data, six separate trials calibrated the interval and four tested performance. The source review contributed 30 trials before exclusions. The disease trials above were kept out of all three groups. The three project reports share the same community benchmark. No participant-level prediction was attempted. [Selection by trial](selection.csv) · [Study protocol and source](PROTOCOL.md)

Mean absolute log error gives equal weight to each trial. Smaller values indicate closer forecasts. On the four reserved community trials, ridge regression averaged an absolute error of 0.063 falls per person-year and covered all four observed rates. The primary model averaged 0.161 and covered three. Its only community coverage miss was close to the reporting precision. Lipsitz’s published 0.46 falls per person-year lies just below the lower bound of 0.4615. The underlying unrounded rate could be inside the band. The primary model’s interval excluded the comparator twice, both times outside the training input range (0.69–2.40). The two ALZ variants produced identical predictions for each seed at the evaluated inputs. Each training condition contained a single arm-rate pair. Repetition and model draws add no independent trials.

| Method | Community error | Disease error | Disease rates inside band |
|---|---:|---:|---:|
| ALZ primary | 0.230 | 0.007 | 1/1 |
| ALZ challenger | 0.230 | 0.007 | 1/1 |
| Carry control forward | 0.490 | 0.000 | 1/1 |
| Mean log rate ratio | 0.414 | 0.248 | 1/1 |
| Median active rate | 0.391 | 0.386 | 0/1 |
| Ridge regression | 0.091 | 0.318 | 1/1 |

The primary model failed the prespecified requirement to beat every simple baseline on both sets. The interval targets 80% marginal coverage for exchangeable new trials. A disease-specific program with a different active comparator, delivery schedule or case mix can have a different error distribution. For care decisions, the trial's measured treatment contrast and its uncertainty carry more weight than a forecast of a single arm. [All predictions](scored.csv) · [Mean errors, interval widths and coverage](comparison.csv) · [Model decision](decision.json)

## Reproduction

Use the reference Python 3.11 research environment. The formulation checker verifies the PyPI release and wheel hash. The repository replay regenerates the published files from committed weights. To train from scratch in a separate checkout, run the four fits before replaying. The source extraction is optional and requires pdfplumber. The input PDF's SHA-256 is checked before reading the two pages. The checkout already includes the extracted rates. [Numerical source table](source.csv) · [Extraction script](extract.py)

```sh
python -m pip install -r research/patient_outcomes/requirements.txt
python research/verify_formulation.py --check-pypi
python research/falls/prepare.py
for variant in primary challenger; do
  for seed in 22 251; do
    python research/falls/model.py fit "$variant" "$seed"
  done
done
python research/falls/model.py freeze
python research/falls/bands.py
python research/falls/score.py
python research/falls/missing.py
```
