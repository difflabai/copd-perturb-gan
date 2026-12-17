# Why entinostat fell short

**None of ten lung cell readings in the estimated blood range reached our gene target.** The two earlier signals used more drug. At the higher level, lung cancer cell growth was about 23% of the control value. Reduced growth can change the gene pattern too.

[All 19 levels](entinostat.csv) · [Exposure calculations](entinostat_peaks.csv) · [Comparison with other drugs](README.md)

## What made it stand out?

In the separate group of 231 drugs, only entinostat met the original gene target both at 10 µM and near 1 µM. The scores were 0.064 and 0.077 against an original cutoff of 0.062. Both models picked it. The original blood reference was empty. We checked it after seeing that result.

## What could the blood studies explain?

[Table 3 in the plasma study](https://pmc.ncbi.nlm.nih.gov/articles/PMC3251867/#tbl3) gives mean total peaks of 114.3 and 109.0 ng/mL in two groups of 14 and 4 people with cancer. The measurements are from the first day. We confirmed the [exact structure and molecular weight](https://pubchem.ncbi.nlm.nih.gov/compound/4261) and used two mean free fractions from a [separate human plasma study](https://pubmed.ncbi.nlm.nih.gov/16028097/), 16.8% and 18.8%.

Dividing each group mean peak by 376.4 and multiplying by each free fraction gives **0.049 to 0.057 µM**. Those are scenarios across studies. Lung concentrations were not measured. Individual values vary. The combination study and plasma binding groups do not tell us what level people with COPD would reach or tolerate.

| Earlier lung cancer cell data | Levels | Readings on separate plates | Above the plate cutoff |
| --- | ---: | ---: | ---: |
| At or below the lower free estimate | 4 | 10 | 0 |
| At or below the higher free estimate | 4 | 10 | 0 |
| Even allowing the entire higher mean total peak | 9 | 34 | 0 |
| Original 10 µM level | 1 | 29 | 3 |

The first three rows overlap. At 10 µM the first plate and the combined remaining plates also fell short. We used [the existing plate rule](../wider_plates/PLAN.md), whose cutoff of 0.112 accounts for greater variation among individual plates. The four lower levels were 0.0095, 0.0285, 0.04 and 0.0412 µM. The first two had only one passing-quality plate each. None of these data establish airway repair, symptom improvement or a safe dose.

## And the one drug that passed the repeat check?

Of 226 additional drugs we could check at the high level, **only rociletinib** repeated. Both high readings passed, with growth at 53% of control in lung cancer cells. It also missed [the check for smoking history](../wider_plates/README.md).

We found the [unbound plasma peak on page 11 of the European assessment](https://www.ema.europa.eu/en/documents/withdrawal-report/withdrawal-assessment-report-xegafri_en.pdf#page=11) for the [matching compound](https://pubchem.ncbi.nlm.nih.gov/compound/57335384). The reported patient peak of 65 nM equals 0.065 µM. The growth warning occurred at over 150 times that concentration. At or below the peak we had exactly three levels, each on two plates. **All six missed the gene target.** This separate retrospective comparison uses one reported exposure, without a patient range or lung measurement. [All levels and sources](rociletinib.csv)
