# How many COPD exacerbations occurred in the first 90 days?

The maintenance trials already contain the follow-up duration used in MISSION. Reading their published recurrent-event curves at day 90 gives about **7 fewer attacks per 100 participants** assigned dupilumab in BOREAS and **9 fewer per 100** in NOTUS. Participants could have more than one attack. Both trials enrolled people with high eosinophils and recurrent exacerbations despite maintenance inhalers. MISSION starts treatment around a hospitalization. [EMA product information, Figures 11a and 11b](https://www.ema.europa.eu/en/documents/product-information/dupixent-epar-product-information_en.pdf#page=53) · [MISSION study](https://clinicaltrials.gov/study/NCT07587658)

| Trial and time | Dupilumab, mean attacks per participant | Placebo, mean attacks per participant | Ratio from the curves | Ratio range allowing for reading the graphic |
| --- | ---: | ---: | ---: | ---: |
| BOREAS, day 90 | 0.17 | 0.24 | 0.72 | 0.63–0.82 |
| BOREAS, week 52 | 0.63 | 0.91 | 0.69 | 0.67–0.72 |
| NOTUS, day 90 | 0.13 | 0.22 | 0.58 | 0.49–0.68 |
| NOTUS, week 52 | 0.62 | 0.83 | 0.74 | 0.72–0.77 |

Scaling each trial's own 52-week difference by 90/364 yields about 7 and 5 attacks averted per 100, respectively. This calculation describes BOREAS fairly closely and understates the early difference in NOTUS. Both the frozen ParticleGAN estimate of 0.7155 and the pooled annual rate ratio of 0.687 fall within the day-90 graphic range for BOREAS. Both exceed the day-90 range for NOTUS. The ranges reflect reading precision only. Quantifying statistical uncertainty would require uncertainty estimates for the early recurrent counts. The model and the empirical estimate (0.7154) are indistinguishable at this resolution. [Locked MISSION forecasts](../prospective/README.md) · [Historical comparisons](historical_distances.csv)

The published adjusted annualized rate ratios are 0.705 and 0.664, respectively. These use a regression model and account for exposure. The figure gives the cumulative mean number of events over follow-up. The two summaries can differ, especially in NOTUS, which used an interim efficacy analysis. The next independent test is the 90-day recurrent-exacerbation contrast after hospitalization. Time to first acute-care visit or death is a separate outcome. [EMA Table 33 and Figure 11](https://www.ema.europa.eu/en/documents/product-information/dupixent-epar-product-information_en.pdf#page=52) · [NOTUS trial report](https://doi.org/10.1056/NEJMoa2401304)

## Reading the figures

The PDF used here has SHA-256 `03cfef0820960157937161ad51a96760d9bff76c2f23c8cca9d5128db312db79`. Extract the two native 581 × 363 images with `pdfimages -f 53 -l 53 -png dupixent.pdf panel` and read from the top-left pixel. The solid line is dupilumab, and the dashed line is placebo. The x-axis runs from pixel 58 to 557 over 364 days. Day 90 lands at pixel 181.4. The y-axis spans 298 pixels per mean event in both panels. At dashed gaps, use the adjacent dashes. Moving each arm up or down four pixels independently yields the displayed worst-case ratio range. The source PDF may be revised. The PMDA submission also reproduces the two panels. [Coordinates and axis anchors](visits.csv) · [PMDA, page 123](https://www.pmda.go.jp/drugs/2025/P20251218003/780069000_23000AMX00015_B100_1.pdf#page=123)

Reproduce both tables using `python3 research/replication_priorities/early_visits/evaluate.py` from the repository root. Intermediate CSVs retain digits for arithmetic. Use the rounded figures above when interpreting the plots.
