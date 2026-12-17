# Check the two-study comparison

[Decision](README.md) · [Recorded plan](PLAN.md) · [Additional source checks](FORMS.md) · [Individual estimates](effects.csv) · [Two-study results](combined.csv)

17 December 2026. This is a retrospective comparison of specific candidates. The [33 lists](../../rounds/2026-12-15-products/picks.json) were already fixed. These clinical findings do not replace missing gene measurements or score model predictions against new clinical labels.

## Sources

* Start with the two trials of simvastatin that reported an annualized exacerbation rate in [Table 2 and Figure 3D](https://pmc.ncbi.nlm.nih.gov/articles/PMC13362045/). The third trial studied a different drug and shorter period. Do not use the review’s hospitalization count as an individual risk. We used the original reports and [trial registry](https://clinicaltrials.gov/study/NCT01061671?tab=results) for the measures here.
* [Criner et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC4375247/) give the endpoint definition, smoking exposure, early stopping and 965 and 1,017 flare-ups. [Posted measures 1–4](statcope.csv) give the annual mean with standard deviation, days to first event, change in lung function and hospitalization rate. The [flow and serious-event groups](participants.csv) use the full assigned counts. The [serious flare-up term](serious.csv) gives events as well as affected people. Serious events can have a different reporting definition from disease exacerbations or hospital admissions. Deaths in the write-up use the published paper. The registry death fields were empty in this snapshot.
* [Schenk et al.](https://pubmed.ncbi.nlm.nih.gov/33574076/) give annual rates, the reported incidence rate ratio, median time to first event, hazard ratio and withdrawal counts. The [full report](https://doi.org/10.1183/13993003.01798-2020) provides smoking history, flow in Figure 1, the definition of moderate and severe worsening, totals in Table 2 and deaths on follow-up. We used [these aggregate inputs](published.csv). Of 250 events, 103 and 147 were in the two arms. The fractions of those 250 events **are not individual risks**. We did not have a comparable all-cause serious-event count for both studies.
* Both trials counted episodes serious enough for systemic steroids or antibiotics. Only STATCOPE explicitly required two symptoms and three days in the definitions we used. The studies differ in eligibility, follow-up, centers and endpoints. In STATCOPE the annual rate was primary. In Austria time to first flare-up was primary, with a reported hazard ratio of 0.51 (0.34 to 0.75). We did not combine a hazard ratio and a rate ratio. The STATCOPE registry gives one group ID for the time test. We checked the two median times against the paper.
* For STATCOPE approximate the ratio by 1.36 / 1.39. Its log variance is the sum over arms of (SD / mean)² divided by the number contributing in that arm. This treats the published rates and SDs as participant summaries. It cannot reproduce the investigators’ negative-binomial regression with variable follow-up. The trial reported p = 0.54. For Austria use the published 0.77 (0.60 to 0.99). The two-study summary is conditional on combining those estimates. With different effects, the rate ratio estimate is 0.89 with an interval from 0.20 to 3.97. An average would not explain why the results differ.

## How we combined the studies

The same effect in both trials is a simplifying assumption. [analysis_core.py](analysis_core.py) compares two estimates with inverse-variance weights. For published intervals we approximate the standard error by their width divided by 3.92. We use the natural log scale for ratios and the original scale for differences. The first-versus-second columns give the difference between the two trials’ treatment contrasts, or their ratio for ratios. Uncertainty in that contrast uses the sum of the study variances. Each original estimate also gives the result when the other trial is left out.

For different true effects, solve the Paule–Mandel equation with two studies. Subtract the sum of the two sampling variances from the squared difference in estimates. Use half of the positive part for the between-study variance. Add that to each sampling variance and recompute the weights. The modified Hartung–Knapp interval uses the weighted residual sum of squares per degree of freedom, floored at one. With one degree of freedom the two-sided critical value is about 12.71. Very wide limits reflect weak information. Even two similar point estimates cannot settle whether the effects really agree. See the [Cochrane handbook on meta-analysis](https://training.cochrane.org/handbook/current/chapter-10). All intervals are nominal, with no control across outcomes. No individual records were used.

## Run locally

With Python 3.11, run these commands in this directory. The first check uses only the aggregate files here. The next command downloads the specified public reports into a private working directory and regenerates tables after checking the hashes. The Austrian paper inputs are transcribed in the repository. Registry downloads use the field selection and canonical JSON format of the [earlier search](../direct_trials/fetch.py). The input records match the 15 December ClinicalTrials.gov snapshot. Online records can change. If they do, inspect the update before mixing versions. [Registry terms](https://clinicaltrials.gov/terms-conditions)

```sh
python3 -B verify.py
cache=$(mktemp -d)
python3 -B compare.py "$cache"
git diff --exit-code -- '*.csv'
```
