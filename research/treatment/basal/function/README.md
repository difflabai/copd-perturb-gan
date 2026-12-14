# A functional reference for COPD airway cultures

**Keep quercetin as a comparison compound for cell research.** In the published six-donor data, barrier resistance was higher with quercetin in at least five of six possible donor comparisons, regardless of how the points are paired. At the same nominal concentration our [RNA test](../README.md) failed to identify quercetin among eight molecules. A screen that discarded it on that basis would have missed this functional observation.

![Barrier resistance in the six-donor experiment and the separate dose comparison](barrier.png)

## What the plotted points support

[McCluskey and colleagues](https://doi.org/10.1186/s12931-024-02742-0) reported the barrier improvement. Our contribution is an approximate magnitude and a lower bound on consistency across donors. We read the six [open circles per group](dots.csv) in Figure 1 under the [specified plan](../FUNCTION.md). We assume one observation per donor per condition, the same six COPD donors in both arms and higher resistance indicating a tighter barrier.

| Estimate in Ω·cm² | Healthy | COPD vehicle | COPD at 1 µM | Difference vs vehicle | Fraction of gap closed |
| --- | ---: | ---: | ---: | ---: | ---: |
| Median of circle centers | 695 | 454 | 629 | +175 | 73% |
| Mean of circle centers | 711 | 428 | 647 | +218 | 77% |
| Horizontal line in the figure | 708 | 420 | 639 | +218 | 76% |

The caption describes medians. The vehicle line reads about 34 units below the median of the six visible points. We show all three readings so readers can see how much the choice changes the conclusion. Moving each median by up to four pixels in either direction gives 66–79% of the gap closed. This is a reading sensitivity, not sampling uncertainty. The reference comes from healthy nonsmokers. Differences in exposure, donor history or sample source could contribute to the original gap.

The second-lowest treated point is around 556, above even the highest vehicle point at 536. Only the lowest treated point could have failed to improve. [Enumerating all 720 assignments](barrier.csv) gives five to six improvements, even with four pixels of uncertainty per point. There is no basis for choosing one assignment or estimating which person responded. This is an endpoint after differentiation. It cannot demonstrate repair of a measured barrier deficit before exposure.

## Why the concentration matters

The [separate concentration comparison](dose.csv) used three repeats from **one COPD donor** and a separate healthy control. On day eight, the vehicle read approximately 171 Ω·cm², 0.1 µM read 182 and 1 µM read 515. At 5 µM the authors report extensive cell death and did not measure resistance. In Supplementary Figure 1B the day-six LDH signal at 5 µM is about 2.83 optical density units compared with 0.11 for vehicle. No population dose window can be estimated from these repeats.

The [clinical study](https://pmc.ncbi.nlm.nih.gov/articles/PMC12151252/) measured plasma after hydrolysis. It cannot establish whether the same concentration of active, unbound drug reached airway basal cells. Compare this with the [brushing measurements](../brushing/README.md) and [symptoms](../brushing/SYMPTOMS.md). No direct mapping from one person's RNA to their barrier reading or clinical course is available.

## Other readouts in the study

* Table 1 reports ciliated cells increasing from about 26.5% to 34.5% and goblet cells falling from 26.9% to 19.7% in six-donor groups. Actual transport and viable cell yield remain open. Supplementary Figure 2 gates out dead cells. Its section headed “Ciliated cells” appears to contain MUC5AC labels and the block headed “Goblet cells” appears to contain acetylated tubulin labels. The caption assigns those markers in the opposite order. The markers' changes agree in direction with Table 1 when interpreted by the caption. The tiny gate labels give [different approximate averages](gates.csv), including roughly 41% versus 35% for the treated tubulin fraction. Our readings are manual and the denominator or aggregation may differ. Confirm the headings and denominators before using them for training. We did not match columns to donors.
* After four weeks the [approximate bar heights](cytokines.csv) in Figure 4 fall from 4,680 to 1,960 pg/mL for IL-8 and 272 to 82 pg/mL for IL-6. These are concentrations in culture medium from eight COPD donors. Changes in cell number or composition could contribute. Repeated appearances of eight donors do not establish independent replication.

## What would change priority?

A related compound could earn a comparison with quercetin if independent human donor data showed a comparable barrier effect, preserved transport and viable cell yield, and tolerable free airway exposure. We have no such result for a new compound. The [technical questions](../checks/README.md) about the arrays do not invalidate the separate functional measurements.

## Replay

Download the [main PDF](https://pmc-oa-opendata.s3.amazonaws.com/PMC10926630.1/PMC10926630.1.pdf) and [supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC10926630.1/12931_2024_2742_MOESM1_ESM.pdf) under their original filenames. Use the [environment](../../requirements.txt) and Poppler pdfimages and pdftoppm. The script checks both files by SHA-256, fits the circle centers, extracts line and bar positions and checks manual transcription arithmetic. Only the gate percentages and Table 1 are transcribed manually.

```sh
export AIR=/path/to/pdfs
python -B function.py "$AIR"
python -B -m unittest test_function
python -B figure.py
```

Source data from McCluskey et al., Respiratory Research (2024), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Reconstructed and rounded values, new comparisons and a new chart. [Draft note](share.md).
