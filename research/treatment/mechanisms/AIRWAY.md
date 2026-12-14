# The airway growth signal repeated. The concentration order changed.

**AG-1296 merits a check of what the growth assay measures.** The RNA-trained ParticleGAN rule and the average of its best starting examples each picked the same five interventions. Only AG-1296 at 5 µM cleared the original growth threshold. Four other picks missed. The second search seed did not repeat the hit. These are historical data. The drug was already a published hit.

In the [original ENZO screen](https://pmc-oa-opendata.s3.amazonaws.com/PMC12045047.1/joces-138-263487-TableS2.xlsx), the two AG-1296 growth Z scores were +2.20 and +2.78 at 0.5 and 5 µM in donor 1. AG-1295, in the same chemical family, also cleared both (+5.22 and +2.10). Those values are relative to the plate. The two follow-up plots normalize to a control. They answer a different question.

## What does the selected concentration mean?

After observing the shortlists, we compared all nine ENZO drugs shared by [Figure 2A](https://pmc-oa-opendata.s3.amazonaws.com/PMC12045047.1/joces-138-263487-g2.jpg) and [Figure S2B](https://pmc-oa-opendata.s3.amazonaws.com/PMC12045047.1/joces-138-263487-s1.pdf#page=2) in the [published study](https://pmc.ncbi.nlm.nih.gov/articles/PMC12045047/). The entries are approximate percentages of control at the two screening concentrations. Read across each assay separately. The final column records whether the higher-reading concentration agrees across assays.

| Compound | 4 days, 0.5 µM | 4 days, 5 µM | 6 days, 0.5 µM | 6 days, 5 µM | Order |
|---|---:|---:|---:|---:|---|
| AG-1295 | 157 | 194 | 133 | 129 | Reversed |
| AG-1296 | 140 | 169 | 139 | 121 | Reversed |
| Apigenin | 97 | 120 | 139 | 152 | Same |
| Genistein | 97 | 126 | 125 | 113 | Reversed |
| Indirubin-3′-monoxime | 83 | 143 | 139 | 151 | Same |
| Kenpaullone | 169 | 174 | 162 | 155 | Unclear |
| PD-98059 | 146 | 163 | 139 | 137 | Reversed |
| Resveratrol | 106 | 131 | 125 | 116 | Reversed |
| Triacetylresveratrol | 94 | 134 | 125 | 127 | Same |

The four-day luciferase panel used donors 1, 2a and 3. The six-day CellTiter-Glo panel used unmodified cells from donors 3, 7 and 9. That makes **five people**, including the original donor. In [Table S4](https://pmc-oa-opendata.s3.amazonaws.com/PMC12045047.1/joces-138-263487-s1.pdf#page=6), 1 and 2 are former smokers, 3 current, 7 never and 9 former. Donor 2 had dysplasia and emphysema. Only donor 9 is explicitly listed with COPD and emphysema. Six days, a different cell preparation, a different readout and different people all change together. AG-1296 remained above control in both plots, but the stronger concentration switched. There is no independent estimate for a COPD cohort or evidence that time caused the change.

The [reading ledger](function/airway_repeat.csv) keeps the plotted means and coordinate bounds. The original paper abbreviates indirubin-3′-monoxime in its plots. We used the monoxime documented in Tables S1 and S3. The parent indirubin also appears separately in the screen. We never used its Z score. The conclusions are descriptive and limited to a selected set. Individual donor variability could change any ranking.

## What to ask the study team

Can the same donors’ paired measurements clarify which compounds increase cell number as well as light output? For the two AG compounds, do those changes persist when tested against a measure of airway barrier integrity or mucus transport? The AG compounds were absent from the paper’s colony and organoid comparisons in Figure 2B–E. Without viable differentiated cells, relevant tissue exposure, evidence in COPD donors and evidence of clinical function, there is no basis here to propose AG-1296 as a treatment.

## Replay

Run `python -B airway_repeat.py "$DATA"` after the [historical assay replay](REPLAY.md). Put the three linked figure, supplement and workbook files in the same local data directory using their original names. The code checks SHA-256, extracts the original JPEG with Poppler’s `pdfimages`, reads bar tops from color occupancy and fits each plotted line segment away from the donor symbols. The two segments must meet within four native pixels at 1 µM. Repeat the bar reading at three color thresholds and allow two additional pixels in each direction. Allow five pixels on each line endpoint. These are sensitivity bounds for reading a chart. They say nothing about biological uncertainty or clinical dose.
