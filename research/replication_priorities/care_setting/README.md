# Can outpatient steroid forecasts be used after admission for a COPD exacerbation?

In the Danish CORTICO-COP trial, eosinophil-guided treatment reduced **median systemic steroid exposure from five days to two**. At 30 days, treatment failure occurred in 42/159 guided patients (26.4%) and 41/159 controls (25.8%). The trial reported a difference of +0.6 percentage points (95% CI −9.0 to +10.3). Nine guided patients and six controls died by day 30. Steroid sparing was measurable, while the failure and mortality estimates leave uncertainty about harm. [CORTICO-COP primary report](https://pubmed.ncbi.nlm.nih.gov/31122894/)

Glycemic control offers one reason steroid exposure matters. Among the 39 participants with pre-existing diabetes, HbA1c rose between baseline and day 30 in 2/24 guided patients and 10/15 controls. This small secondary comparison counted any increase in HbA1c. New diabetes was recorded in six people in each arm among the other 279 participants. Changes in FEV₁, COPD Assessment Test scores and dyspnea showed no between-arm difference at the measured visits. [CORTICO-COP, Table 2 and Figure 4](https://coptrin.dk/wp-content/uploads/2020/01/Eosinophil_guided_COPDexa_Sivapalan_et_al_LancetRespMed2019.pdf)

Even the most unfavorable mixture of the earlier outpatient low- and high-eosinophil groups predicted much lower failure rates than the hospital observed. The table gives the range across every possible common mixture of those two groups. The last column compares active minus comparator within the same mixture. These ranges vary composition only and omit sampling uncertainty. [Full results with both settings and STARR2](case_mix.csv)

| Forecast | Guided 30-day failure risk | Routine 30-day failure risk | Difference in percentage points |
| --- | ---: | ---: | ---: |
| Direct outpatient subgroup rates | 2.4–6.8% | 9.8–15.4% | −13.00 to −2.94 |
| Original primary model | 3.23–3.25% | 3.25% | −0.01 to 0.00 |
| Source-calibrated primary model | 7.94–8.27% | 8.67–8.90% | −0.96 to −0.40 |
| Observed in hospital | 26.4% | 25.8% | +0.63 |

At the observed outpatient source mix, calibration predicted 8.1% guided failure and 8.8% routine failure. Its near-zero contrast hides errors of about 18 and 17 points in absolute risk. The hospital trial and primary-care STARR2 have materially different treatment decisions. Danish inpatients all received IV methylprednisolone on day one. Later doses depended on daily absolute eosinophil counts or a routine five-day course. Median baseline FEV₁ was 32% and 30% predicted, and 312 of 318 were current or former smokers. The primary outcome was days alive and out of hospital through day 14, averaging 8.9 versus 9.3. STARR2 used a percentage threshold at presentation, antibiotics in both groups and a 14-day regimen. It observed failure in 14/73 versus 23/71 episodes overall. Recurrent episodes and differences in severity, failure definition and treatment limit direct extrapolation. [Hospital methods and Table 1](https://coptrin.dk/wp-content/uploads/2020/01/Eosinophil_guided_COPDexa_Sivapalan_et_al_LancetRespMed2019.pdf) · [STARR2](https://doi.org/10.1016/S2213-2600(23)00298-9) · [Outpatient source trial](https://pmc.ncbi.nlm.nih.gov/articles/PMC3400995/)

Run `python3 research/replication_priorities/care_setting/evaluate.py` from the repository root to verify the case-mix calculations. The analysis uses the saved ParticleGAN 0.16.2 ALZ Unified v17 forecasts. [Design](PROTOCOL.md) · [Source fits and release check](../risk_readout/README.md)
