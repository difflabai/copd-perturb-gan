# How well did BOREAS predict the people who had a severe attack in NOTUS?

During available NOTUS follow-up, **21/470** on dupilumab and **32/465** on placebo had at least one severe exacerbation. That is **2.41 fewer people per 100** (95% CI 5.49 fewer to 0.59 more). In the development study, BOREAS, the matching counts were 20/468 and 28/471. Both trials enrolled exacerbation-prone COPD with blood eosinophils of at least 300/µL and chronic productive cough despite maintenance inhalers. Severe attacks required hospital admission, prolonged intensive observation or resulted in death. This endpoint counts each affected person once. [BOREAS counts, PDF page 110](https://www.g-ba.de/downloads/92-975-7827/2024_07_25_Modul4J_Anhang4_H_Dupilumab.pdf#page=110) · [NOTUS counts, page 282](https://www.g-ba.de/downloads/92-975-7827/2024_07_25_Modul4J_Anhang4_H_Dupilumab.pdf#page=282) · [Trial population and pooled analysis](https://doi.org/10.1016/S2213-2600(24)00409-0)

**The pooled trials support delaying a first severe attack.** Time to first severe attack favored dupilumab (hazard ratio 0.611, 95% CI 0.409 to 0.912). Recurrent attacks brought different uncertainty. BOREAS recorded 28 versus 37 attacks over 458.2 versus 454.8 person-years, and NOTUS recorded 26 versus 39 over 422.5 versus 417.3 person-years. The pooled adjusted recurrent severe-attack rate ratio was 0.674 (95% CI 0.438 to 1.037). These analyses combine the same two trials. The sponsor’s on-treatment sensitivity analysis restricted to people with the opportunity to reach week 52 gave a recurrent rate ratio of 0.581 (95% CI 0.359 to 0.938). [Pooled randomized analysis](https://doi.org/10.1016/S2213-2600(24)00409-0) · [Recurrent counts and exposure, PDF pages 460–461](https://www.g-ba.de/downloads/92-975-7827/2024_07_25_Modul4J_Anhang4_H_Dupilumab.pdf#page=460) · [Sponsor sensitivity analysis, page 9](https://www.nice.org.uk/guidance/ta1142/evidence/final-draft-guidance-committee-papers-pdf-15664157101#page=9)

NOTUS used an interim cutoff. Of 935 randomized participants, 721 were included in the week-52 analysis. The proportions above use all randomized participants and events observed during the treatment period, including events after drug discontinuation. Final registry flow records 28 versus 37 people who did not complete BOREAS and 42 versus 43 in NOTUS, in active then placebo order. Registry all-cause deaths in the respective safety populations were 8/469 versus 9/470 and 14/469 versus 8/464. Both incomplete follow-up and death limit interpretation as a full one-year individual risk. [NOTUS primary report](https://pubmed.ncbi.nlm.nih.gov/38767614/) · [BOREAS flow and safety](https://clinicaltrials.gov/study/NCT03930732?tab=results) · [NOTUS flow and safety](https://clinicaltrials.gov/study/NCT04456673?tab=results)

## Predictions in NOTUS

| Forecast | Active risk | Comparator risk | Predicted difference per 100 | Mean arm error per 100 | Brier difference ×10,000 (95% interval) |
|---|---:|---:|---:|---:|---:|
| Source trial counts | 4.27% | 5.94% | -1.67 | 0.57 | 0 (reference) |
| Halfway to pooled risk | 4.69% | 5.53% | -0.84 | 0.79 | +0.48 (-1.61 to +2.56) |
| ParticleGAN, ordinary sampling | 2.36% | 2.21% | +0.15 | 3.39 | +12.69 (+0.19 to +29.31) |
| ParticleGAN, enriched sampling | 4.61% | 5.73% | -1.12 | 0.65 | +0.22 (-1.18 to +1.51) |

Source counts predicted 1.67 fewer affected people per 100 in NOTUS. The event-enriched model predicted 1.12 fewer. The paired interval includes zero and supports no clear gain in absolute risk prediction. Ordinary sampling reversed the direction of the contrast. In NOTUS, current smokers had 8/142 versus 9/134 people affected and former smokers had 13/328 versus 23/331. They partition the evaluation trial. A single source forecast applied to both groups supplies no individualized selection rule. [Smoking subgroup counts](../external_populations/severe_attacks.csv)

The Brier score measures squared error in the two arm probabilities with equal weight per arm. Negative differences favor the forecast over direct use of the source counts. The paired difference is linear in the two target risks. Its reported interval propagates 97.5% exact Clopper–Pearson intervals for each target arm, giving at least 95% joint coverage under the binomial model. This conditions on the fixed forecasts and uses available outcome counts. It does not account for model selection, source-trial sampling or differential follow-up. The observed treatment difference has an unadjusted 95% Newcombe interval. The evaluation outcomes were public when the comparison was designed. [Observed effects](effects.csv) · [All scores, settings and readouts](scores.csv)

## Reproduce the comparison

Both transport settings use the released ParticleGAN 0.16.2 and the shared ALZ Unified v17 configuration. Train each randomized arm separately using source counts only, preserving the original two-condition architecture. Enriched sampling represents each source event eight times and each nonevent once. Dividing the generated odds by eight before averaging the two seed forecasts returns them to the original sampling scale. The primary readout is the proportion of positive draws. Each arm fit uses 3,000 updates and 4,096 draws. Clinical denominators count trial participants. [Protocol fixed before training](PROTOCOL.md) · [Development counts](development.csv) · [Evaluation counts](evaluation.csv) · [ALZ configuration](../inputs/formulation.json) · [Training dependencies](../risk_readout/requirements.txt)

From the repository root, the first command reproduces all scores offline. With the pinned training dependencies installed, the loop refits every member and checks each saved forecast and the current PyPI release.

```sh
python3 -B research/replication_priorities/clinical_events/evaluate.py
for sampling in ordinary enriched; do
  for setting in primary challenger; do
    for seed in 22 251; do
      python3 -B research/replication_priorities/clinical_events/train_arms.py "$sampling" "$setting" "$seed" --check-pypi || exit 1
    done
  done
done
```
