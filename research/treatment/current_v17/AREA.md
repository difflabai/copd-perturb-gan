# Which airway result is worth checking next?

**We'd take luteolin into a test of airway function. We found no reason for people with COPD to take it.** It was missing from our earlier ParticleGAN screen because we couldn't link the compound lists. We recovered the link and found that it passed two different checks in primary airway cells. The amounts differed. Neither check measured mucus clearance.

![Luteolin alone had both reported increases. Follow-up on colony formation was unavailable for three of the six compounds.](../../../docs/airway-clusters.svg)

**The result that could change our mind** is better mucus transport with an intact protective barrier in airways damaged by smoking, across independent donors at a tolerable exposure. We'd include [quercetin as a comparison](../basal/function/README.md). Those cells showed a barrier change even though our RNA ranking missed it. Neither compound has demonstrated repair here.

## What did we find in the data?

The [original study](https://doi.org/10.1242/jcs.263487) reported the growth signals. We connected its follow-up plots to the predictions, read the sizes of the changes, and checked how much compound might have reached the cells. Our [earlier comparison](FIRST.md) included **9 of 15** compounds tested with a fresh supply. The [revised structure list](../second_donor/identity.csv) added four and dropped three. Luteolin and three compounds that missed the growth retest came in. Abacavir sulfate, ezetimibe and quetiapine left. Phenazopyridine and ethinylestradiol still had conflicting records.

* **The ranking missed a relevant compound before it started.** Luteolin was absent from the 691-compound study. Two structure sources agreed on its identity in the revised list. It had RNA readings near the test amount for nine cell lines, none exactly at 5 µM. A [separate model ranking](../second_donor/repurchased.csv) using a generated cell profile and CellGemma put it 130th of 817, well outside its first five. Checking the two growth readings directly was more informative.
* **Only one of the top three repeated.** ParticleGAN 0.19.0 and the first reading chose dyclonine, chlorothiazide and leflunomide from the earlier nine. Only leflunomide passed with fresh material. Our search kept the initial weights in every full-training group. It put all the weight on the first donor. Without that reading, the top three were nabumetone, rabeprazole and dyclonine. None has a demonstrated increase in cluster size.
* **A strong light signal can be misleading.** At 5 µM, abacavir sulfate and nabumetone produced about 183% and 182% of control light. Only abacavir sulfate had a reported increase in cluster area. The original study used light as a proxy for growth. The [enzyme checks](../second_donor/fresh_enzyme.csv) did not cover abacavir and disagreed for nabumetone. A further abacavir comparison in the same paper gave about 269%. We kept those readings separate.

| Compound | Light after 4 days, % of control at 5 µM | Cluster area, center of box at 5 µM in added liquid | At 10 µM | Increased colony formation |
|---|---:|---:|---:|---|
| Luteolin | 136 | **1.09×** | 1.00× | Yes, at 1 µM |
| Leflunomide | 204 | **1.35×** | Unknown | Unknown |
| Abacavir sulfate | 183 | **1.10×** | 1.10× | Unknown |
| Phenazopyridine | 202 | 1.08× | 1.08× | Yes, at 1 µM |
| Nabumetone | 182 | 1.05× | 1.03× | No clear increase |
| Rabeprazole | 154 | 1.07× | 1.01× | Unknown |

These are approximate readings from [Figure S2](https://pmc-oa-opendata.s3.amazonaws.com/PMC12045047.1/joces-138-263487-s1.pdf#page=2) and [Figure 2](https://pmc-oa-opendata.s3.amazonaws.com/PMC12045047.1/joces-138-263487-g2.jpg). **Bold** means a reported difference from control at that level. The center of the box summarizes wells normalized to the control for their donor. It is not the average of five donor effects. No bracket means we lack evidence of a difference. Luteolin and phenazopyridine illustrate why the center alone cannot decide. Only three compounds had a reported colony comparison. We used the study's sample labels for these observations.

## Why hold the others back?

**Luteolin** also needs an exposure check. A [study of two extracts](https://pubmed.ncbi.nlm.nih.gov/15693705/) detected conjugates. A [separate study](https://pubmed.ncbi.nlm.nih.gov/9827549/) detected unmodified luteolin in serum. Neither tells us how much unbound parent reached the airways. In a [bronchial cell line](https://pmc.ncbi.nlm.nih.gov/articles/PMC11594214/), electrical resistance improved at higher levels but scratch closure slowed. Check both functions together. At the higher of the two levels shown here the cluster signal returned to about control.

**Leflunomide** gave the largest apparent change. The [published supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC12045047.1/joces-138-263487-s1.pdf#page=2) labels its three levels 0, 1 and 5 µM. An [earlier illustration in the review history, p. 6](https://pmc-oa-opendata.s3.amazonaws.com/PMC12045047.1/joces-138-263487_review_history.pdf#page=6) labels them 0, 5 and 10. The figures also summarize different units. We used the published levels and show the alternate labeling only as a sensitivity check. The [product information](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=e85c4eed-794c-409b-aed5-3c857b14b1fb) says the parent drug is rarely detectable in plasma and warns of potentially fatal lung disease. Levels of its metabolite teriflunomide cannot establish exposure to the tested compound.

**Abacavir sulfate** at 1 µM gave a light signal around 135% and a cluster center near 1.05× without a reported difference in area from control. The higher level did show a difference. [Detection in human lung washings](https://pmc.ncbi.nlm.nih.gov/articles/PMC2861507/) leaves the amount at the airway surface unknown. The [label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=e3961e38-20d5-4014-a9d5-1ab13611abb9) warns about potentially fatal hypersensitivity. A short serum peak cannot establish that the active airway exposure is tolerable.

## What did 5 µM mean?

In the cluster experiment, 5 µM was the stated concentration in the **added liquid**. The [methods, p. 8 of the article](https://kclpure.kcl.ac.uk/ws/files/344521278/jcs263487.pdf#page=9) describe 65 µL in each well above a 30 µL gel coating. The researchers added 50 µL on days 3, 10 and 17 and imaged on day 21. The [authors' reply, pp. 4–5](https://pmc-oa-opendata.s3.amazonaws.com/PMC12045047.1/joces-138-263487_review_history.pdf#page=4) says dilution lowered the level between additions for kenpaullone in that assay. We calculated what the same schedule would mean for the other compounds.

| What mixes and persists | Day 3 | Day 10 | Day 17 | Time average from day 3 to day 21 |
|---|---:|---:|---:|---:|
| Liquid, earlier compound retained | 2.17 | 3.03 | 3.49 | 2.80 µM |
| Liquid and gel, retained | 1.72 | 2.56 | 3.06 | 2.35 µM |
| Liquid, earlier compound gone at next addition | 2.17 | 1.52 | 1.16 | 1.69 µM |
| Liquid and gel, earlier compound gone | 1.72 | 1.28 | 1.02 | 1.40 µM |

These scenarios assume no fluid withdrawal, complete mixing in the stated volume and constant concentration between additions. The first calculation is 5 × 50 ÷ (65 + 50). The average weights the three periods by 7, 7 and 4 days. The last two rows remove the previous drug just before each new addition. The four values are examples, **not limits on exposure**. Uptake, binding, loss in the intervals and mixing with the gel are unmeasured. The higher leflunomide label would double these numbers.

For abacavir we also checked [both salt conventions](../second_donor/EXPOSURE.md). If the label counts sulfate formula units, each unit contains two parents, doubling every value in the table. The supplement's validation supplier table does not identify the abacavir product. Using group values from [section 12.3](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=e3961e38-20d5-4014-a9d5-1ab13611abb9), the rough steady-state free serum average is **0.88 µM** (6.02 µg·h/mL ÷ 12 h × 1,000 × 0.5 ÷ 286.33). The corresponding approximate free peak is **5.24 µM**. All four averages at the positive level exceed the serum average even under the single-parent interpretation. None of this measures free drug in the well or the lung.

## How consistent could the cluster increase be?

Five people supplied the cells in Figure S2D, three current smokers, one former smoker with emphysema and one never-smoker according to [Table S4](https://pmc-oa-opendata.s3.amazonaws.com/PMC12045047.1/joces-138-263487-s1.pdf#page=6). Smoking cessation time, a common severity score and treatment of established COPD were not reported here. Each person's 12 wells per condition are technical repeats. The four-day test used three donors per compound. Donor 2a appears in both types of test.

**Under the usual rank test, the reported increases require at least four of five donors in the same direction.** This is a conditional calculation. We cannot read each donor's average from the figure. If the three-level comparisons had no tied donor means, all five would need to agree for leflunomide and luteolin. This uses the reported direction, the five matched donor means, all shown levels and the [standard Nemenyi comparison](https://github.com/cran/PMCMRplus/blob/master/R/frdAllPairsNemenyiTest.R) with no extra tie correction. The exact implementation wasn't specified. At three levels the required mean gap is 1.48 ranks. Four increases of two ranks and one loss of one rank give only 1.4. A tie instead of that loss makes 1.6. At four levels the critical gap is 2.10. For a six-compound correction the critical values rise to 1.88 and 2.59. The printed stars cannot establish that the results survive that adjustment.

## Verify the reconstruction

[Plan](https://github.com/difflabai/copd-perturb-gan/blob/d89155d79dee5dbbc9ad34da46c2419ff6c052c9/research/treatment/current_v17/AREA_PLAN.md) · [15 entries and previous choices](area/matches.csv) · [All bars](area/light.csv) · [All boxes](area/area.csv) · [Concentration scenarios](area/feed.csv) · [Rank bounds](area/ranks.csv)

Moving each box line and both axis anchors by up to two pixels changes the estimated center by about 0.02. The repeated control centers range from 1.00 to 1.01. The nine repeated box centers agreed with Figure 2D within 0.02. S2A and Figure 2A repeat 42 bars. A donor marker covered the top of the S2A abacavir bar at 1 µM. We used the visible color edge at y=340 and retained the mask reading at 344. After this correction, repeated bars differed by at most 3.4 percentage points. These are reading errors, not measures of biological uncertainty.

From this directory use the [treatment environment](../requirements.txt). The first three commands work offline. For a reconstruction from the original images put the three source files above (supplement, Figure 2 and review history) in `SOURCE` with their original filenames and install Poppler's `pdfimages`. We check the files and embedded images by SHA-256. Data adapted from [Ishii, Orr et al., 2025](https://doi.org/10.1242/jcs.263487), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The plot readings and calculations here are ours.

```sh
python -B area_measure.py --check
python -B area_chart.py --check
python -B -m unittest test_area
python -B area_measure.py --source "$SOURCE" --check
```
