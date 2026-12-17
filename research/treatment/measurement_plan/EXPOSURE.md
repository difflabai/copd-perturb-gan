# What did the new blood data settle?

**We could check four drug and disease combinations at particular levels. All four missed the gene target.** A fifth needs two lower lab levels. This narrows the next question for five of 152 comparisons originally held for exposure. The other 147 have no qualifying update here.

[See the five results](https://difflabai.github.io/copd-perturb-gan/comparisons/#find?show=updated) · [Peak summaries and matches](peak_checks.csv) · [Lab levels](lab_levels.csv) · [Analysis decisions](ADDENDUM.md)

| Medicine | What changed | Where a repeat is missing |
|---|---|---|
| Carglumic acid | One new source let us check 3.33333 and 10 µM in lung cells and in a cell line used to study bone breakdown. | Both lung levels and the higher bone level. |
| Vismodegib | The earlier project reviews had directly measured free drug in blood. Eight of 12 peaks covered two lab levels in each project. Four peaks were too low. | All four distinct lung pairs had repeats. Both bone pairs lack a repeat at the same 0.02849 µM level. |
| Umeclidinium | The earlier bone review had peaks after inhalation. Every estimate fell below the lowest lab reading of 0.00949668 µM. | Neither of the two lower levels needed for this comparison has been measured. |

**What could we stop doing?** If we keep the existing readings, a repeat cannot turn any of those eight distinct pairs into a pass. We would spend four more readings to complete their technical records. That count shares the missing bone repeat across both vismodegib pairs. Replacing an old reading would ask a different question.

## Where did the levels come from?

* **Carglumic acid.** The [study report, PDF page 22, printed page 26](https://www.accessdata.fda.gov/drugsatfda_docs/nda/2010/022562s000clinpharmr.pdf#page=22) reports the same 12 healthy men after two oral formulations. The average peak concentrations were 2,943 and 2,708 ng/mL. The [product information, sections 11 and 12.3](https://www.accessdata.fda.gov/drugsatfda_docs/label/2024/022562s014lbl.pdf#page=11) gives a parent mass of 190.16 g/mol and reports no plasma protein binding. Using a free fraction of one gives estimated peaks of 15.48 and 14.24 µM. Only one original combined profile per project was available. We used separate lab samples for this check.
* **Vismodegib.** We used [outcome 8 of NCT00968981](https://clinicaltrials.gov/study/NCT00968981?tab=results) and [Table 6, PDF page 33](https://www.accessdata.fda.gov/drugsatfda_docs/nda/2012/203388Orig1s000ClinPharmR.pdf#page=33). We excluded average concentrations over time and the duplicated groups from Table 5. The [earlier study review](../human_observations/README.md) assessed these peaks separately by group and observation period.
* **Umeclidinium.** We took four [single-agent group means in Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC4376748/#pone.0121264.t002) across two visits. The [binding data](https://doi.org/10.1124/dmd.118.082966) and [product information](https://ca.gsk.com/media/0zrpqx2p/incruse_ellipta.pdf#page=14) support an unbound fraction of 0.11. The largest total peak was 759 pg/mL or 0.001771 µM at 428.596 g/mol. Even assuming no binding would leave it below the lowest lab level. This check cannot answer how much drug reaches the airways.

## How sensitive was that result?

We kept six more oral carglumic acid group means from [Tables 3 and 4](https://www.accessdata.fda.gov/drugsatfda_docs/label/2024/022562s014lbl.pdf#page=11) separate. The lowest moves the tested pair down to 1.11111 and 3.33333 µM. Both levels still missed in both projects. Four [additional inhaled umeclidinium means in Table 7](https://www.pmda.go.jp/files/000208866.pdf#page=31) still leave no pair. The people, formulations, study windows and kidney function groups differ or may overlap. We never add them up. These are selected studies and group averages. They do not describe every person or route.

The [source table](peaks.csv) records the eight manual transcriptions. [exposure.py](exposure.py) reads the remaining inputs from the pinned projects. For each group we divide ng/mL by the parent molecular mass in g/mol and multiply by the unbound fraction. We divide pg/mL by 1,000 first. Direct free measurements in µM need no conversion. We keep the largest tested amount no higher than the peak and the largest amount at or below half that level. The [individual sample analysis](../individual_wells/README.md) fixes the gene thresholds, plate membership and order. No cutoff was fitted here. We ran the same checks for both gene patterns on each observed pair.

The [original 710 incomplete comparisons](gaps.csv) keep their original status. These follow-ups use individual samples and specific exposure assumptions. They cannot establish the amount of active drug in lung, bone or brain, sustained exposure, safety or a health benefit. None of the five was in the [29 first tests](../../../docs/comparisons/first-tests.csv).
