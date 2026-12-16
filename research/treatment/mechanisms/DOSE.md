# When the growth assay changes the interpretation

**All eight two-concentration RNA hits fell below 80% of the control signal on at least one required follow-up growth comparison.** Only AZD8055 and dactolisib had every required measurement. The absence of a full panel cannot overturn a measured drop. The 80% boundary is a screening choice. It has no known equivalence to clinical toxicity. These are cancer cell lines and the signal depends on growth, survival and metabolism.

![Growth relative to control on the left and observed association of RNA similarity with later lung function on the right. Growth fell in every candidate under at least one condition.](dose/growth.png)

[Rules before scoring](DOSE_PLAN.md) · [Eight decisions](dose/decision.csv) · [All concentrations](dose/two_doses.csv) · [Read the lung analysis](../cessation/PATIENTS.md)

## What changed at a lower concentration?

The [first corrected check](CORRECTION.md) flagged seven of eight at a stronger threshold, a drop by half at about 2.5 µM. In follow-up we kept the half-signal warning and asked a different question. Could a signal closer to the lower RNA condition survive a stricter requirement for growth retention?

* **Linsitinib is borderline.** In the preferred [PRISM repeat](https://ndownloader.figshare.com/files/20238123) the relative signal in A549 was 90.0% at 0.625 µM and 77.7% at 2.5 µM. Across 438 lines the corresponding medians were 97.0% and 103.8%. At 10 µM A549 was at 79.1% in the repeat versus 12.4% in the old experiment. We used the source's preferred repeat, not the more dramatic result. [CTRP](https://pmc.ncbi.nlm.nih.gov/articles/PMC6563933/) has a linsitinib entry with unspecified stereochemistry. It gave 96.8% at 1 µM in A549. We show it separately. The full-key comparison remains missing. The [human analysis](../cessation/PATIENTS.md) gives further reasons to hold.
* **Different HSP90 drugs behaved differently.** At 0.625 µM the preferred PRISM result in A549 was 16.8% for luminespib versus 90.5% for BIIB021. For BIIB021, the panel median was 63.7% and A549 fell to 24.0% at 2.5 µM. A specific effect at lower exposure deserves a test in noncancerous cells. We [check this mechanism](../hsp90/PROTOCOL.md) with independent human airway measurements on a different inhibitor.
* **AZD8055, dactolisib and TW-37** gave 39.5%, 45.6% and 55.2% respectively in A549 at 1 µM in CTRP. The last has PRISM measurements outside the allowed concentration tolerance. **Midostaurin** gave 18.7% at 0.625 µM in PRISM. These strong changes make it hard to interpret the RNA signal without a simultaneous functional measurement.
* **Vistusertib** was the sole THP1 hit at both RNA concentrations. The preferred PRISM panel median was 91.6% at 0.625 µM and 73.1% at 2.5 µM. These estimates describe other cells. At 0.625 µM the earlier plate gave 34.1%. The same-line sensitivity below also raises concern. Reduced expansion of proliferating cells is different from useful inhibition of bone loss by viable mature osteoclasts.

## Is this just a problem with selected examples?

Among 174 airway compounds with both measurements in the primary study, 13/29 high-dose RNA hits crossed the A549 half-signal threshold compared with 17/145 other drugs. The overall correlations are more modest. The lower-dose association is stronger in both follow-ups.

| A549 RNA | Growth comparison in A549 | Drugs / families | Spearman ρ with suppression | 95% family resampling bounds |
|---|---|---:|---:|---:|
| 10 µM | PRISM primary ~2.5 µM | 174 / 167 | 0.09 | −0.07 to 0.25 |
| 1–1.2 µM | CTRP near 1 µM | 44 / 42 | 0.39 | 0.09 to 0.65 |
| 1–1.2 µM | PRISM follow-up 0.625 µM | 82 / 78 | 0.29 | 0.07 to 0.48 |

Positive means higher RNA opposition tended to accompany less growth. Only 44 of the 155 lower-dose profiles had a full CTRP match in A549. PRISM selected active drugs for follow-up. The screens overlap and the table is a subset of the [full exploratory analysis](dose/associations.csv). We cannot estimate how often an unseen compound will cause harm from these results. The original [confounding concern](https://academic.oup.com/nar/article/47/19/10010/5573547) is sufficient reason to measure cell number together with function.

## Sanger raw wells

**Correction, 16 December 2026.** We incorrectly reported missing solvent controls. The [file guide](https://cog.sanger.ac.uk/cancerrxgene/GDSC_release8.5/GDSC_Raw_Data_Description.pdf) shows a valid NC-1 control with ID 4000. Our reader required an empty ID. The corrected reader recovered 10,098 solvent-control records in the two cell lines. That restored 721 plate measurements from 44 plates, covering 79 drug, cell and concentration combinations. GDSC1 still had no solvent controls in these lines. [Correction details](GDSC_AMENDMENT.md) · [Original plan](GDSC_PLAN.md)

**No exact match filled the primary gap near 1 µM.** Of the two restored A549 comparisons in the [primary table](dose/sanger_one.csv), linsitinib lacked stereochemical detail and the deposited luminespib key differed. Vistusertib had a reading in the wrong cell line. The corrected comparisons with [solvent controls](dose/sanger_points.csv) are shown separately from untreated controls. Technical plates do not add donors.

| A549 parent | GDSC2 level in µM | Relative to solvent | Plates | Identity |
|---|---:|---:|---:|---|
| Linsitinib | 1.0002 | 84.5% | 40 | Stereochemistry unknown |
| Luminespib | 1 | 15.7% | 17 | Different deposited key |
| AZD8055 | 0.6325 | 16.8% | 2 | Full, below the primary window |
| TW-37 | 0.5001 | 29.5% | 3 | Full, below the primary window |

### Sensitivity check with untreated cells

Every untreated-control result and every GDSC1 result stayed the same after the correction. The following readings are relative to NC-0 cells after subtracting the medium blank. The studies had different assays and durations.

| A549 parent | Study | µM | Relative signal | Plates | Identity |
|---|---|---:|---:|---:|---|
| AZD8055 | GDSC1 | 1 | 15.9% | 2 | Full |
| TW-37 | GDSC1 | 1.25 | 12.8% | 2 | Full |
| Linsitinib | GDSC1 | 1.28 | 74.3% | 1 | Stereochemistry unknown |
| Linsitinib | GDSC2 | 1.0002 | 86.3% | 40 | Stereochemistry unknown |
| Luminespib | GDSC2 | 1 | 15.8% | 17 | Different deposited key |

For GDSC2 linsitinib the plate range was 54.4% to 111.3%. Leaving the blank in place changed the median from 86.3% to 86.5%. [Identity audit](dose/sanger_drugs.csv) · [All eligible plates](dose/sanger_plates.csv)

THP1 had no vistusertib measurement close enough to 1 µM. The [actual observations](dose/sanger_curves.csv) on one GDSC1 plate were 67.7% at 0.625 µM and 57.1% at 2.5 µM, relative to untreated controls. Neither can fill the prespecified gap. Keep the original decision. There was no corresponding neural hit at both concentrations in the first place.

## Replay

Set the [family-test environment](REPLAY.md) and use a writable cache called `$DATA/independent`. Both scripts check SHA-256 for each download. The first reads the [CTRP archive](https://d1hp0ufb0xxisr.cloudfront.net/CTD2/Broad/CTRPv2.0_2015_ctd2_ExpandedDataset.zip) and four [PRISM v4 files](https://doi.org/10.6084/m9.figshare.9393293.v4). Keep the original primary PRISM data in `BRIDGE`. The second reads the [GDSC 8.5 release](https://cellmodelpassports.sanger.ac.uk/downloads/gdsc), checking the two line models and the mapping of wells to scans. To build the chart first reproduce the [airway analysis](../cessation/PATIENTS.md). Use `--write` to rebuild, omit for verification.

```sh
python -B dose.py "$DATA/independent" --download
python -B gdsc.py "$DATA/independent" --download
python -B dose_chart.py
python -B -m unittest test_dose
```

[CTRP identity links](dose/ctrp_links.csv) use 770 unique SNP-confirmed experiments. Date rows cannot count twice. [Secondary PRISM links](dose/secondary_links.csv) exclude eight failed STR identities, leaving 481 possible cell lines. Of the primary matrix's 578 line rows, 568 have passing STR designations. [Removing the ten failed identities](dose/identity.csv) changed no original decision. Neither cell-line count includes barcode controls.
