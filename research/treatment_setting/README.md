# How much does maintenance azithromycin help people with frequent COPD exacerbations?

In COLUMBUS, people treated for at least three COPD exacerbations in the previous year experienced 1.94 exacerbations per person-year on maintenance azithromycin and 3.22 on placebo. The observed difference was **1.28 fewer exacerbations per person-year** over one year. Nine of 47 taking azithromycin and one of 45 taking placebo reported diarrhoea, an excess of 169 per 1,000 treated (95% CI 41 to 304). The trial supports an exacerbation-prevention effect in a selected group despite standard care. It did not test structural repair or preservation of lung function over years. [COLUMBUS randomized trial](https://pubmed.ncbi.nlm.nih.gov/24746000/) · [Adverse-event estimates](clinical.csv)

| One-year placebo-controlled study | MACRO | COLUMBUS |
|---|---:|---:|
| Randomized participants | 1,142 | 92 |
| Studied regimen | 250 mg daily | 500 mg three times weekly |
| Exacerbations per person-year, active and placebo | 1.48 and 1.83 | 1.94 and 3.22 |
| Published rate ratio (95% CI) | 0.83 (0.72–0.95) | 0.58 (0.42–0.79) |

MACRO enrolled smokers or former smokers at increased exacerbation risk and excluded people with baseline hearing impairment or apparent risk of QT prolongation. Audiogram-confirmed hearing decrements occurred in 27% versus 21% of assessed participants. Among initially uncolonized participants with newly acquired respiratory isolates available for testing, macrolide resistance was detected in 81% versus 41%. Those percentages have a selected microbiological denominator. A post hoc MACRO analysis estimated a hazard ratio of 0.99 (95% CI 0.71–1.38) in current smokers. Eligibility and schedules differed between the trials, which precludes a direct comparison of regimens. [MACRO trial and safety assessment](https://pmc.ncbi.nlm.nih.gov/articles/PMC3220999/) · [Smoking subgroup](https://pubmed.ncbi.nlm.nih.gov/24779680/)

### How much benefit might treatment selection retain?

A published causal-forest model trained on 1,025 MACRO participants used baseline respiratory symptom score, white cell count, haemoglobin, C-reactive protein and forced vital capacity. Its external analysis included 83 of the 92 COLUMBUS participants. The authors’ Q-score for ranking benefit fell from 0.54 on internal splits to 0.07 on external validation. Published one-year rate differences in its three groups were 2.28, 1.04 and 0.50 fewer exacerbations per treated person-year. The table weights those point estimates by the number of eligible people in each group. [Model and complete-case comparison](https://doi.org/10.1136/thorax-2025-223095) · [Published Figure 3](https://pmc-oa-opendata.s3.amazonaws.com/PMC12703347.1/thorax-80-12-g003.jpg)

| Groups receiving treatment | People exposed out of 83 | Estimated exacerbations prevented per 100 eligible person-years | Share of estimated benefit from treating all |
|---|---:|---:|---:|
| Highest predicted benefit | 28 | 77 | 60% |
| Highest and middle | 55 | 111 | 87% |
| All three groups | 83 | 128 | 100% |

These are retrospective estimates for hypothetical treatment rules. The participants were randomized to drug or placebo, while the choice of rule was never randomized. Each group had just 12–16 participants per arm. On the point estimates, limiting treatment to the top third gives up about 51 prevented exacerbations per 100 eligible person-years while sparing 55 of 83 people exposure. Whether that exchange is worthwhile depends on treatment harms and preferences. The validation sample cannot establish an individual prescribing cutoff or a smoking-status rule. [Group sizes and rate contrasts](tertiles.csv) · [Weighted calculations](selection.csv)

### Does selecting by baseline exacerbation risk do as well?

At roughly one-third treatment capacity, targeting the highest predicted *baseline risk* with ACCEPT retained an estimated 34% of that analysis’s treat-all benefit. Its treatment-benefit score retained 33%. The corresponding estimate using the causal forest was 60%. At two-thirds capacity, the two treatment-benefit rankings gave similar absolute estimates, about 109 and 111 prevented exacerbations per 100 eligible person-years. The ACCEPT panels each contain 81 people, versus 83 in the forest analysis. The patient-level overlap and covariance are unavailable. Even the treat-all estimates can differ because each calculation averages within differently balanced subgroups. These figures support a prospective comparison of selection rules. They cannot establish which rule produces better outcomes in practice. [Supplementary Figure E4, panels A and B](https://pmc-oa-opendata.s3.amazonaws.com/PMC12703347.1/thorax-80-12-s001.pdf#page=6) · [Calculations with a uniform-allocation reference](selection.csv)

For reproducibility, the extraction uses the rate differences and group sizes printed under each panel. Figure E4A’s caption gives different rate ratios from the plot labels. The absolute-benefit calculations use the printed rate differences throughout. [Transcribed figures](tertiles.csv)

### Did the earlier trial forecast the later one?

ParticleGAN v17 forecast a rate ratio of 0.93, the empirical historical reference forecast 0.84, and carrying forward MACRO gave 0.83. All underestimated the observed benefit in COLUMBUS. The model had 27 historical pairs from six inhaled treatments. Moving the earlier effect across its approximate 95% interval kept the v17 forecast between rate ratios 0.931 and 0.932. At the later placebo rate, applying v17 implies 0.22 prevented exacerbations per person-year. Applying MACRO’s published ratio implies 0.55. The observed reduction was 1.28. Using the *crude* arm rates, the increase in absolute benefit between studies was 0.93 per person-year. A symmetric arithmetic decomposition attributes 0.41 to the higher control rate and 0.52 to the different crude rate ratio. This calculation cannot distinguish eligibility, regimen or chance as explanations. [All forecasts](scored.csv) · [Input sensitivity](forecasts.csv) · [Recurrent-event rates and decomposition](absolute.csv) · [Between-trial contrasts](shifts.csv)

### Reproduce the comparison

The four historical checkpoints use the original ALZ Unified v17 primary and challenger settings and seeds 22 and 251 on ParticleGAN 0.16.2. Forecasts were committed before scoring the later-trial estimates. Some published results were visible during study selection. Run these commands from the repository root in the reference Python 3.11 environment. [Protocol](PROTOCOL.md) · [Earlier inputs](anchors.json) · [Later sources](later.json) · [Checkpoint receipts](checkpoints.csv)

```sh
python -m pip install -r research/patient_outcomes/requirements.txt scipy==1.16.0
python research/verify_formulation.py --check-pypi
python research/treatment_setting/freeze.py
python research/treatment_setting/score.py
python research/treatment_setting/clinical.py
python research/treatment_setting/absolute.py
python research/treatment_setting/selection.py
```
