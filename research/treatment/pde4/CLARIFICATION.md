# Reconciling the tanimilast crossover

**Draft for the GSE133513 authors.** The goal is to test a pre-existing treatment signature against directly paired sputum and blood samples, without identifying any participant.

Thank you for making [these data](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE133513) public. In the 495 arrays, seven of 57 participant codes have two recorded ages. Four codes also have a repeated tissue, treatment and pre/post combination. Could you confirm the correct anonymous grouping, or provide a corrected series manifest? We would not need any personal information.

We counted 42, 37 and 38 post-dose sputum profiles for placebo, 800 and 1,600 µg twice daily, respectively. The [supplement, pages 12–13](https://pmc-oa-opendata.s3.amazonaws.com/PMC7085203.1/12931_2020_1329_MOESM1_ESM.pdf) lists 43, 41 and 41. Are there additional arrays or quality flags we should account for?

We understand that when the baseline from a treatment period was unavailable, [your analysis](https://pmc.ncbi.nlm.nih.gov/articles/PMC7085203/) used a baseline from the nearest available period. Would it be possible to share the pre/post accession pairs used in each tissue, including any reused baselines and the selected sputum day? This would help us distinguish a smaller public subset from a difference due to matching.

[Array counts](arrays.csv) · [Exclusion counts](audit.csv) · [Within-person comparisons we can reconstruct](paired.csv) · [Reproduction code](visits.py)
