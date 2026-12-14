# The same two HSP90 inhibitors led the smoking-matched comparisons

**An observation to test in tissue.** We had seen eight positive signs for each of luminespib and BIIB021. The open question was how often a compound could do this by chance or by generic stress. We repeated the calculation for every one of 155 held drugs with measurements in A549 at both nominal 10 and 1–1.2 µM. In [the full comparison](background.csv), 13 had eight positive signs. The two HSP90 inhibitors ranked first and second by mean and by the weakest agreement, in different orders.

| Compound | Mean | Minimum | Rank by minimum | Minimum after removing the PC3 response | Initial growth check |
|---|---:|---:|---:|---:|---|
| Luminespib | 0.112 | 0.061 | 1 | 0.040 | Warning |
| BIIB021 | 0.113 | 0.056 | 2 | 0.029 | Warning |
| Harmine | 0.081 | 0.042 | 3 | Missing | Missing |
| Falnidamol | 0.059 | 0.026 | 4 | 0.026 | No warning |
| Pictilisib | 0.067 | 0.019 | 5 | 0.019 | No warning |
| Alvelestat | 0.051 | 0.013 | 6 | 0.013 | No warning |

Higher means a more similar direction, with zero indicating perpendicular centered RNA vectors. Each contribution is the cosine of one A549 response with the mean difference between people without and with COPD at the same smoking status. The four comparisons of [untreated airway samples](../cessation/FOLLOWUP.md) include bronchial brushings from former smokers (40 without and 24 with COPD) and current smokers (26 and 14), and small airway brushings from current smokers (72 and 22) and former smokers (14 and 8). There were 883, 883, 880 and 869 common landmarks. Excluding the people in our follow-up comparison leaves shared processing and ascertainment. Tissue and cell composition can differ. These analyses do not match individuals on all clinical features.

* The 13 belonged to 13 chemical families by the study's rule. Three had a [growth warning](../mechanisms/CORRECTION.md), seven did not and three lacked coverage. A negative growth screen at about 2.5 µM cannot rule out growth effects, especially at 10 µM. CCT-018159, the third original held HSP90 compound, lacked a second concentration.
* After removing each drug's 10 µM PC3 response from both A549 directions, 11 of 143 scored positive eight times. The first two stayed first and second, even after adjustment for this other cancer line. This cannot identify a causal therapeutic mechanism.
* Both drugs came from inspecting **measurements** after the first study. Each had a separate high-concentration run that missed the original COPD threshold. Neither profile consistently tracked slower subsequent decline in lung function in [the COPD group](../cessation/PATIENTS.md). The four strata and two concentrations are correlated. A binomial chance argument based on eight independent flips would overstate the result.

## A check against patient evidence

Alvelestat inhibits neutrophil elastase. It had eight positive signs but pointed the wrong way against the original basal-cell contrast at both concentrations. In a [12-week COPD comparison on tiotropium](https://pubmed.ncbi.nlm.nih.gov/22458939/), the difference for the 60 mg twice-daily group versus placebo in pre-bronchodilator FEV₁ change was 0.00 L (95% interval −0.05 to +0.04). A [separate CT study](https://pubmed.ncbi.nlm.nih.gov/26043724/) found no corresponding short-term improvement in measured structure.

Two [trials in alpha-1 antitrypsin deficiency](https://pubmed.ncbi.nlm.nih.gov/40967767/) enrolled 161 people. Both studied exposures suppressed blood elastase. Only the higher exposure reduced both activity markers. Headache was common. Genetic loss of an antiprotease and smoking-related disease need separate treatment tests. Blood target engagement warrants a different level of credit from improved breathing or activity. We retain alvelestat as a comparator for a mechanism-directed analysis. The computational result alone does not justify treating a broad COPD population.

[Study design](PROTOCOL.md) · [Calculation](background.py) · [Lower exposure plan](LOWER_PLAN.md) · [Previous donor comparison](../cessation/donors.csv)
