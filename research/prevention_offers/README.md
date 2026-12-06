# How much does cessation medication increase sustained quitting in COPD?

In a multinational double-blind trial, 504 current smokers with mild to moderate COPD were randomized to 12 weeks of varenicline or matching placebo with counseling. Of those who took at least one dose, 46/248 and 14/251 remained abstinent throughout weeks 9–52, respectively. That is 129.71 extra sustained quitters per 1,000 treated, about one per eight treated, with a reported odds ratio of 4.04 (95% CI 2.13–7.67). The trial’s primary endpoint was abstinence at weeks 9–12. The longer endpoint includes 40 weeks after medication ended. Nausea, abnormal dreams, upper respiratory infection and insomnia were common with varenicline. Serious adverse events were infrequent. The trial excluded people with known psychiatric disturbances. [Trial report](https://pubmed.ncbi.nlm.nih.gov/20864613/) · [Registered outcomes](https://clinicaltrials.gov/study/NCT00285012?tab=results)

Dividing the same documented quitters by everyone randomized gives 128.88 extra per 1,000. The FDA reviewer excluded 39 participants who missed the COPD spirometry criterion and two who used prohibited nicotine replacement. The result was 42/221 versus 14/237, or 130.97 extra per 1,000. These analyses preserve the conclusion about sustained quitting. They cannot determine whether varenicline repaired damaged lung tissue. At week 52, mean change in post-bronchodilator FEV1 was −8.10 versus −9.51 mL (p=0.901, last observation carried forward). The Clinical COPD Questionnaire total score changed by −0.62 versus −0.39 points among 174 and 154 observed participants, respectively (p=0.023). Missing questionnaires limit that comparison. [FDA efficacy review, Tables 3–4](https://www.accessdata.fda.gov/drugsatfda_docs/nda/2011/021928Orig1s020.pdf#page=239) · [Registry results](https://clinicaltrials.gov/study/NCT00285012?tab=results)

A separate randomized Lung Health Study offered an intensive cessation program including nicotine gum and maintenance to smokers with early airflow obstruction. At five years, 21.7% assigned to intervention versus 5.4% receiving usual care had quit continuously. Deaths through 14.5 years were 461/3,923 versus 270/1,964 (8.83 versus 10.38 per 1,000 person-years). At 32.5 years, the US-only follow-up of 5,279 participants found an inconclusive all-cause mortality contrast, while non-lung-cancer respiratory mortality remained higher with usual care (HR 1.21, 95% CI 1.04–1.42). Sustained quitters subsequently lost about 31 mL of FEV1 per year versus 62 among continuing smokers, an observational comparison by smoking behavior after randomization. These studies measured different interventions and provide separate evidence about quitting, lung function and survival. [Randomized mortality follow-up](https://pubmed.ncbi.nlm.nih.gov/15710956/) · [32.5-year follow-up](https://academic.oup.com/aje/article/195/4/975/8306442) · [Lung function follow-up](https://pubmed.ncbi.nlm.nih.gov/10673175/)

## How well did the forecasts transfer?

The source panel comprises two bupropion comparisons and one nicotine-tablet comparison, with verified sustained abstinence at six or twelve months. The held-out medication, trial population and abstinence window differ. The equally weighted study mean came closest to the one-year result. These study-level data cannot rank cessation medications for an individual or estimate a varenicline-specific mortality benefit.

| Forecast method | Benefit forecast per 1,000 | Absolute error per 1,000 |
| --- | ---: | ---: |
| No effect | 0.00 | 129.71 |
| Study mean | 114.25 | 15.46 |
| Study median | 86.49 | 43.22 |
| Fixed effects | 85.72 | 43.99 |
| Random effects | 86.20 | 43.51 |
| ParticleGAN primary | 85.98 | 43.73 |
| ParticleGAN challenger | 85.49 | 44.22 |

Positive values indicate a more favorable outcome with the intervention. [Source trials](source_trials.csv) · [Frozen forecasts](https://github.com/difflabai/copd-perturb-gan/commit/9c3cbbb15f035d6ca7d16bc3fc80aea0528525e9) · [All forecast errors](comparison.csv) · [External denominators](external_trial.csv)

## Reproduce the comparison

The experiment used one observation per source trial. It used the same ALZ `unified_v17` formulation and released ParticleGAN 0.16.2 for both transport settings, with seeds 22 and 251 and 3,000 updates per fit. The forecast is the average of the two seed medians, each based on 512 draws. The protocol and then the numerical forecasts were committed before external scoring. All source and target trial reports were already public when this retrospective exercise was designed. Repeated draws and seeds add no independent trials. [Protocol](PROTOCOL.md) · [Shared formulation](../patient_outcomes/formulation.json) · [Fitted weights and training curves](fits/)

From the repository root, install `research/patient_outcomes/requirements.txt`, then run the commands below to reconstruct the training table, reload all four checkpoints and score the external comparison. To retrain, first run `forecast.py prepare`, then `forecast.py fit VARIANT SEED` in the same directory for each variant and seed listed above.

```sh
python research/prevention_offers/forecast.py freeze
python research/prevention_offers/score.py
```
