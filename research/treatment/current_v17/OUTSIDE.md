# Did better airflow mean easier daily life?

**We got the direction right in 18 of 21 trials and still missed every large gap.** Simply choosing the first treatment in our table would have scored 18 too. Among people with a recent flare-up, one direct comparison gave a clearer answer. **About five more people in 100** reported meaningful relief on indacaterol with glycopyrronium than on salmeterol with fluticasone over a year.

![Small survey advantages for indacaterol with glycopyrronium. We forecast 0.83 versus 0.80 measured in LANTERN and 0.73 versus 1.20 measured in FLAME. A separate check in ILLUMINATE gave 1.21 versus 1.23.](../../../docs/outside.svg)

## Which inhalers did the trials compare?

All three compared a once-daily pair of airway openers (indacaterol and glycopyrronium, 110 and 50 micrograms) with an airway opener plus a steroid twice daily (salmeterol and fluticasone propionate, 50 and 500 micrograms). The trials included current and former smokers with at least 10 pack-years of exposure and persistent airflow limitation. Prior flare-ups and severity differed. These results compare the whole treatments. They cannot tell us the effect of removing a steroid or of adding [budesonide to two airway openers](COMPARATORS.md).

We gave ParticleGAN the difference in how much air people could blow out in one second before the next dose. We asked it to predict the difference on the St George’s Respiratory Questionnaire, a 100-point survey covering symptoms and daily life. Below, a positive advantage means a **lower** average survey score with the two airway openers. We excluded both drugs from the training comparisons.

| Study and prior flare-ups | Airflow advantage | Our forecast | Survey advantage |
| --- | ---: | ---: | ---: |
| [LANTERN](https://clinicaltrials.gov/study/NCT01709903?tab=results) · up to one · 26 weeks | 72 mL | 0.83 | 0.80 |
| [FLAME](https://clinicaltrials.gov/study/NCT01782326?tab=results) · one or more · 52 weeks | 63 mL | 0.73 | 1.20 |
| [ILLUMINATE](https://clinicaltrials.gov/study/NCT01315249?tab=results) · none treated · 26 weeks · extra check | 103 mL | 1.21 | 1.23 |

**Who noticed a difference?** In [FLAME](https://www.nejm.org/doi/full/10.1056/NEJMoa1516385), **49.2% versus 43.7%** improved at least four points. That threshold applies to a person's change. The table compares group averages. The annual rate of moderate or severe flare-ups was 0.98 versus 1.19 per person, or about 21 fewer attacks per 100 patient-years (rate ratio 0.83, 95% interval 0.75 to 0.91). People can have several attacks. Participants had 25% to under 60% of predicted airflow after medication and 56% were using inhaled steroids at screening. [Pneumonia](https://pubmed.ncbi.nlm.nih.gov/27181606/) occurred in 3.2% versus 4.8%.

**The two shorter trials are less certain.** [LANTERN](https://pmc.ncbi.nlm.nih.gov/articles/PMC4461092/) included people with 30% to under 80% of predicted airflow. We used the first reported pre-dose result and the observed survey scores at week 26 (340 versus 329 people). Using the paper’s estimates, our forecast shifts to 0.87 and the reported advantage to 0.69 (95% interval −1.00 to 2.38). [ILLUMINATE](https://pubmed.ncbi.nlm.nih.gov/24321804/) required 40% to under 80% of predicted airflow. The registry gave an airflow measure integrated over time. We kept it out of the 21 and then recovered the [pre-dose estimate](https://www.riziv.fgov.be/SiteCollectionDocuments/consensus_literatuur_20170511.pdf#page=158). Its published survey difference was 1.24 (−0.85 to 3.33), close to the 1.23 from subtracting the two posted scores (211 versus 216 people). Both intervals include equal outcomes.

## What happened to people in each group?

The two airway openers come first in each cell. Counts refer to people. The safety and completion analyses used different groups.

| Study | Any serious event | Serious event called pneumonia | Did not finish planned follow-up |
| --- | --- | --- | --- |
| LANTERN | 20/372 vs 35/369 | 2/372 vs 4/369 | 29/372 vs 39/372 |
| FLAME | 308/1,678 vs 334/1,680 | 34/1,678 vs 54/1,680 | 202/1,680 vs 208/1,682 |
| ILLUMINATE | 13/258 vs 14/264 | 0/258 vs 2/264 | 44/259 vs 47/264 |

In FLAME, the difference in any serious event was −1.53 per 100 (95% interval −4.18 to 1.14). The registry term for serious pneumonia alone gave −1.19 per 100 (−2.30 to −0.10). The broader pneumonia figures above include less severe cases. Stopping masked treatment was more common than leaving follow-up (278 versus 320 stopped, including 129 versus 145 for adverse events). The survey analysis included 1,602 versus 1,593 people. See [counts and intervals](outside/arm_events.csv).

**What if airflow was preserved?** In [RETHINC](https://pmc.ncbi.nlm.nih.gov/articles/PMC9741866/), people had symptoms and at least 10 pack-years of smoking but did not have the same obstruction. A different dose of the same airway openers, compared with placebo for 12 weeks, gave **no clear advantage**. Improvement of at least four points without treatment failure occurred in 128/227 versus 144/244 (56.4% versus 59.0%, adjusted odds ratio 0.91, 95% interval 0.60 to 1.37). Serious events affected 4/261 versus 8/274. Twenty-eight versus 26 people did not finish. We kept this population separate.

## What did the model miss?

We screened 1,022 registry records, reviewed 102 closely and found 21 additional comparisons covering 19 distinct treatment contrasts. Even when we kept only the 12 that compared different active regimens, measuring airflow and using the model both got 10 directions right. The three largest survey gaps show why direction alone falls short.

| Treatment and comparison | Airflow | Our forecast | Survey gap |
| --- | ---: | ---: | ---: |
| [Budesonide with indacaterol vs fluticasone with salmeterol](https://clinicaltrials.gov/study/NCT02055352?tab=results) · 24 weeks | +43 mL | +0.53 | +5.26 |
| [Ensifentrine vs placebo](https://clinicaltrials.gov/study/NCT03937479?tab=results) · 4 weeks | +1.7 mL | +0.02 | +4.27 |
| [Umeclidinium with vilanterol vs placebo](https://clinicaltrials.gov/study/NCT02152605?tab=results) · 84 days | +122 mL | +1.60 | +4.03 |

The first result used only people who followed the protocol (108 versus 111). The second used the first active dose in the record (0.375 mg, 75 versus 76 people). The third used 62.5/25 micrograms (212 versus 210, 95% interval for the survey advantage 1.79 to 6.28). Different doses, controls, visits and missing responses make these unsuitable for ranking. A four-point difference here describes the size of a group gap.

We also got the direction wrong for [glycopyrronium versus tiotropium](https://clinicaltrials.gov/study/NCT01119937?tab=results). Airflow favored tiotropium by 59 mL. We predicted a 0.65-point advantage for tiotropium, yet the survey favored glycopyrronium by 3.04. The two other reversals were smaller than half a point and included a comparison of devices giving the same drugs.

**Does ParticleGAN help?** Breaking the training pairs raised our average miss from 1.38 to 1.99 points. A straight line using the actual trials missed by 1.33. Turning off added variation during training brought our error down to 1.28. The small advantage depended on how we compared the models. We would still want a direct measure of symptoms and flare-ups before prioritizing a drug. None of these observations demonstrates repair of damaged lungs.

[Every forecast](outside/graded.csv) · [Why we included each trial](outside/review.csv) · [How we tested the model](OUTSIDE_METHODS.md) · [Treatment report](README.md)
