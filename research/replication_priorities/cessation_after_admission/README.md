# Does starting varenicline in hospital help people with COPD stay off cigarettes?

The French SAVE trial randomized 81 people admitted with a COPD exacerbation to 12 weeks of varenicline or placebo, both with intensive counselling. Participants averaged about 23 cigarettes per day before admission. The trial enrolled fewer than its planned 276. **At one year, 10 people in each arm met its abstinence definition.** Three people assigned varenicline and one assigned placebo died during follow-up. The authors judged these deaths unrelated to study treatment. Sleep problems were reported in 24 versus 14 participants. [SAVE trial and flow diagram](https://doi.org/10.1080/15412555.2019.1703928)

| Follow-up | Documented quitters / randomized, varenicline | Placebo | Additional documented quitters per 100 offers (95% CI) |
|---|---:|---:|---:|
| 12 weeks | 19/42 | 10/39 | +19.6 (−1.3 to +38.1) |
| 26 weeks | 13/42 | 9/39 | +7.9 (−11.5 to +26.2) |
| 52 weeks | 10/42 | 10/39 | −1.8 (−20.4 to +16.6) |

Table 2 of the paper reports 19/38 versus 10/37 at week 12 and 25.6% in both arms at week 52, implying 39 assessed per arm at one year. Its flow diagram shows 37 versus 32 attending the one-year visit. We therefore score **documented quitters among everyone randomized**, separately from assessed-case rates. If the diagram accounts for all missing visits and deaths, two versus six living outcomes are unknown. Assigning each unknown either outcome gives −17.2 to +2.9 points for being alive and meeting the cessation definition at one year in this sample. This range covers missing-status uncertainty only. [Trial counts and binomial intervals](contrasts.csv) · [Flow counts](week52_flow.csv) · [Denominator sensitivity](missing.csv)

## Can the outpatient trial forecast the hospital result?

The earlier Tashkin trial randomized 250 versus 254 smokers with stable mild-to-moderate COPD. Using full randomized denominators, 105 versus 22 were documented abstinent at weeks 9–12 and 46 versus 14 at weeks 9–52. SAVE started treatment during an exacerbation and continued counselling after the medication course. Its one-year definition allowed fewer than six cigarettes after week 12, with none during the final week and carbon monoxide verification. The trials therefore test related cessation outcomes in different settings. SAVE itself had used roughly 19% versus 6% as planning assumptions. [Outpatient trial](https://pubmed.ncbi.nlm.nih.gov/20864613/) · [Registry results](https://clinicaltrials.gov/study/NCT00285012?tab=results) · [SAVE methods](https://doi.org/10.1080/15412555.2019.1703928)

| Development group or endpoint | Evaluation difference | Source rates | Common-risk baseline | ParticleGAN |
|---|---:|---:|---:|---:|
| 12-week abstinence | +19.6 | +33.3 | +0.0 | +32.6 |
| 52-week abstinence | -1.8 | +12.9 | +0.0 | +16.3 |

The table gives differences per 100 randomized. At week 52 the primary ParticleGAN forecast missed the observed difference by 18.2 points, versus 14.7 for the source frequencies and 1.8 for a common risk. Its arm-weighted Brier error was 0.2149, versus 0.2078 and 0.2026 respectively. Stable-outpatient rates overstated the extra documented quitters after hospitalization, especially at one year, when the hospital control arm did much better than the outpatient control arm. Keep the outpatient evidence of sustained quitting and the hospital evidence of early quitting distinct. SAVE leaves the added one-year effect over intensive counselling uncertain. The trial reported no clear one-year differences in walking distance or lung function. [All 12-week model scores](week12/scores.csv) · [All 52-week scores](week52/scores.csv)

## Would continuing treatment help people who had already quit?

A separate trial randomized people who had completed 12 weeks of varenicline and abstained during the final week. After another 12 weeks of varenicline or placebo, continuous abstinence through week 52 was **263/603 (43.6%) versus 224/607 (36.9%)**. This was a general smoking population selected for early success and tolerability. Another trial randomized treatment duration at the start of a quit attempt. At one year, 154/622 assigned 24 weeks and 153/629 assigned 12 weeks reported no smoking in the previous seven days. For the hospital population, the decision worth testing is whether to offer additional treatment to people who quit and tolerated the initial course. Assess sustained quitting, sleep problems and continued use after discharge. [Maintenance trial in early quitters](https://pubmed.ncbi.nlm.nih.gov/16820548/) · [Duration trial in unselected starters](https://pubmed.ncbi.nlm.nih.gov/34665204/)

## Reproduction

From the repository root, verify the clinical calculations and stored forecasts offline. To repeat the training loop, install the pinned dependencies. Both source arms use ParticleGAN 0.16.2, ALZ Unified v17, 3,000 updates, two seeds and ordinary or eightfold event-enriched sampling. The target outcomes were public during design and excluded from the fits. [Shared formulation](../inputs/formulation.json) · [Dependencies](../risk_readout/requirements.txt)

```sh
root=research/replication_priorities
data="$root/cessation_after_admission"
python3 -B "$data/followup.py"
for cohort in week12 week52; do
  python3 -B "$root/clinical_events/evaluate.py" --data-dir "$data/$cohort" || exit 1
  for sampling in ordinary enriched; do
    for setting in primary challenger; do
      for seed in 22 251; do
        python3 -B "$root/clinical_events/train_arms.py" "$sampling" "$setting" "$seed" --data-dir "$data/$cohort" --check-pypi || exit 1
      done
    done
  done
done
```
