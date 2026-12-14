# Is there a signal in human airway samples worth verifying?

**Ask the trial team to verify ELF3.** The [published within-arm comparison](https://doi.org/10.1186/s12931-024-02742-0) led us to look at change relative to placebo. In the public figure, all seven treated participants with paired samples showed higher ELF3 RNA at six months. One of four placebo recipients did. This is a selected and approximate biomarker result. It cannot establish improvement in airway function, breathing or daily activity. [Draft inquiry](share.md)

![Estimated paired changes and stability of the group difference](elf3.png)

## What changed after accounting for placebo?

The left column of each arm in Figures 6 and 7 shows a baseline brushing. The right column shows the six-month value for the same person. We [fixed a comparison](../BRUSH.md) before measuring the figures, with prior knowledge of the reported HOXB2 and ELF3 findings. The paper’s within-group tests and our tests between groups ask different questions.

| Marker | Increases on quercetin | Increases on placebo | Additional mean change relative to placebo | Two-sided permutation P | Holm P |
| --- | ---: | ---: | ---: | ---: | ---: |
| ELF3 | 7/7 | 1/4 | +1.03 | 0.009 | 0.118 |
| HOXB2 | 6/7 | 3/4 | +0.093 | 0.430 | 1.000 |

Units are each marker's expression relative to the reported housekeeping transcript. Scale differs by gene. For ELF3 the quercetin mean started at 0.38 and ended at 1.13. The placebo mean went from 0.86 to 0.58. The groups thus started far apart. An outcome regression on arm and baseline estimates an adjusted difference of +1.21. It ranged from +0.71 to +1.78 after omitting each person. Repeating on log2 values gave +1.45 log2 units, adjusted P 0.079. These are additional sensitivity checks. No result met a 5% family threshold on the central readings. [All markers](changes.csv) · [Baseline and omission tests](stability.csv)

The [companion clinical report](https://pmc.ncbi.nlm.nih.gov/articles/PMC12151252/) describes the same trial. Its Table 1 has nine and five participants at baseline. Four treated participants and one placebo recipient were active smokers. We cannot assign smoking histories to points in the figures. One placebo recipient stopped treatment and two treated participants missed the second bronchoscopy. If neither missing treated participant improved on this marker and the missing control did, the increase counts would be 7/9 versus 2/5, two-sided Fisher P 0.266. Changes in magnitude could be larger or smaller. We did not impute any expression measurements. [All six scenarios](missing.csv)

## How reliable is the reconstruction?

* We read the paired lines in the original-resolution [article PDF](https://pmc-oa-opendata.s3.amazonaws.com/PMC10926630.1/PMC10926630.1.pdf), pages 10–11. The [endpoints](endpoints.txt) are approximate vertical pixel coordinates on embedded images, before and after, with the two arms separated by a slash. We estimated marker centers visually, refined against darkness along the connecting lines and rounded to whole pixels. Order has meaning only inside one panel. We never attempt to join markers for an individual.
* The [axis table](axes.csv) uses log10 exponents except for TGF-β, whose scale is linear. For MUC5AC the penultimate label appears to repeat the lower label. We interpolated equal decades between the top and bottom. The ELF5 and VGLL1 control plots contain nearly coincident connectors. Their estimates assume overlapping endpoints and have no reported permutation P. We retain both slots in the correction. [Quality checks and within-arm examples](readback.csv)
* For each other marker we permuted all 330 assignments of seven and four paired changes using the absolute arm difference. This assumes exchangeability among complete pairs. Selective follow-up can violate that assumption. Separately we displaced all endpoints independently by up to three pixels in 10,000 draws. For ELF3 the middle 95% of these readings gave raw P from 0.003 to 0.018. This describes reading error alone. It can change the multiplicity decision, strengthening the case for checking the original data.
* Mixed airway brushings, basal cultures from people with end-stage disease and the clinical trial participants can differ in cell composition, cessation history, disease severity and exposure. The [clinical study](https://pmc.ncbi.nlm.nih.gov/articles/PMC12151252/) measured plasma after hydrolyzing conjugates. The [99.1% protein binding estimate](https://pubmed.ncbi.nlm.nih.gov/9530994/) came from five human plasma samples and a higher concentration range. The apparent numerical match between 1 µM in a dish and the reported six-month mean does not establish a comparable amount of active drug at the airway.

[Can the computational models identify quercetin from these human changes?](TRANSFER.md) The short ranking depends on GAPDH, and a uniform increase matches more directions.

## Did people feel or breathe better?

There is no clear signal in either outcome. The [companion paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC12151252/) reports these same study arms at six months. We [specified this check](SYMPTOMS.md) after reading the group improvement counts. [Figure 3](https://cdn.ncbi.nlm.nih.gov/pmc/blobs/b308/12151252/449f294b5206/nihms-2084102-f0003.jpg) gives individual **relative percentage changes**. We show the difference in these percentages with positive values favoring quercetin. These are neither absolute CAT points nor liters. FEV1/FVC was described as unchanged and has no plotted panel. We had no explicit linkage between participants across panels.

| Outcome | Improved on quercetin vs placebo | Mean advantage | Median advantage | Omit one person, range of mean advantages | Raw P for mean |
| --- | --- | ---: | ---: | ---: | ---: |
| Fewer symptoms (CAT) | 7/9 vs 1/4 | +4.2 | +20.1 | −4.5 to +19.9 | 0.878 |
| Higher FEV1 % predicted | 7/9 vs 2/4 | +3.0 | −2.2 | −1.6 to +5.5 | 0.498 |

Both mean differences could reverse with one omission. Unadjusted two-sided Fisher P values for any improvement were 0.217 and 0.530. Counting the fifth placebo recipient either way would give 0.091–0.266 and 0.266–0.580 respectively. The symptom panel has [one blank placebo slot](slot.csv). We treated this as zero because the authors count four placebo participants. Removing the slot gave a +1.5 symptom advantage (P = 0.959). Even setting it to the worst marked value on the axis yielded P = 0.362. The patient groups are small and unbalanced in smoking status. No subgroup comparison is justified.

We hid one observation per arm in turn. Separate arm means raised the equally weighted mean squared error over the pooled training mean from 1,580 to 1,863 for symptoms and 62.6 to 81.8 for lung function. Predicting zero change did best on both (1,422 and 54.4). We repeated the calculations for all 715 ways to allocate the 13 observed changes, assuming exchangeability among completers. The Holm P for each mean was 0.996. Neither arm label improved held-out predictions. The [table](symptoms.csv) includes 10,000 perturbations of the bar endpoints by up to two pixels, a check of reading precision only. [Bar locations and edge checks](readbars.csv)

These data do not show whether the people with the largest ELF3 increases benefited. Aggregate confirmation of the paired marker measurement would still be useful before asking that question.

## Replay

Download the PDF as `PMC10926630.1.pdf`. Use the [project environment](../../requirements.txt), Poppler pdfimages, Pillow 13.0.0 and Matplotlib 3.10.9 for the chart. The first command checks the PDF hash and samples the interior of all 143 proposed connectors against the original images. The weakest mean darkness on these center lines exceeds 0.93, where 1 is black. The final command generates our chart.

```sh
python -B brush.py /path/to/PMC10926630.1.pdf
python -B robustness.py
python -B -m unittest test_brush
python -B elf3.py
# Save the linked Figure 3 JPEG unchanged as CAT.jpg.
python -B symptoms.py /path/to/CAT.jpg
python -B -m unittest test_symptoms
```
