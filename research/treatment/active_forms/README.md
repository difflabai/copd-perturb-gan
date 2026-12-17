# Did testing the active form help?

**We could compare five products the body makes from these medicines. All five fell short.** Fludarabine gave us a new comparison. One of two published gene readings looked promising. We checked the underlying plates and none of the 13 cleared the target for those measurements.

![None of 13 fludarabine plates cleared the gene target.](../../../docs/drug-forms.svg)

[Check each medicine](https://difflabai.github.io/copd-perturb-gan/#formmatch) · [See the lab readings](levels.csv) · [Trace the blood studies](sources.csv)

## The one genuinely new comparison

The [blood study](https://www.medicines.org.uk/emc/medicine/4240) reported fludarabine after an infusion of fludarabine phosphate. We used [binding for the circulating product](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=ac76aca8-e718-4232-92ab-399166ce9e46). Both reported groups put the lab levels of 0.1 and 1 micromolar within reach at the peak.

**At the lower level, the combined profile cleared our gene target. At the higher level, it went the other way.** The measurements from seven plates at the first level and six at the second all missed their own target. The two growth checks were clear. A brief peak in patients treated for cancer tells us little about the amount in damaged airways over a day.

| Medicine people took | Chemical we checked | Did the comparison hold up? |
|---|---|---|
| [Fludarabine phosphate](https://www.medicines.org.uk/emc/medicine/4240) | Fludarabine | Missed on repeat plates |
| [Capecitabine](https://www.medicines.org.uk/emc/product/14545/smpc) | Fluorouracil | Missed on repeat plates. Growth also slowed. |
| [Erythromycin ethylsuccinate](https://pubmed.ncbi.nlm.nih.gov/6334070/) | Erythromycin | Missed on repeat plates |
| [Valacyclovir](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=e59f15d0-c32a-4848-bdd5-fc2542e561c0) | Acyclovir | The pair missed. Needs repeats. |
| [Mycophenolate mofetil](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=b414303f-e6f3-4e22-a537-96be352b59a4) | Mycophenolic acid | The pair missed. Needs repeats. |

For [famciclovir](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=eeeee9c4-8566-4100-8ca4-3df936a3365d) we could also check the circulating product penciclovir in the original samples. It missed. The published data have just one lab level. We keep this partial result out of the five. We checked [calcitriol in the separate airway experiment](../clinical_overlap/directions.csv) by name. A single concentration there cannot supply a pair.

## Two older conclusions need a qualification

Two earlier misses need a blood check. If we set those aside, 168 medicines fell short and 361 still need data. The two are **fludarabine phosphate and mycophenolate mofetil**. The first changes rapidly into fludarabine. The second was [below the limit of quantification after oral use](https://pubmed.ncbi.nlm.nih.gov/8728345/). This does not rule out low levels or measurements taken during infusion. We cannot verify the earlier estimates for the original forms from these sources.

Using the lower estimates for [albendazole](../active_parent/studies.csv) and [flutamide](https://dailymed.nlm.nih.gov/dailymed/downloadpdffile.cfm?setId=328910be-4d0e-4d7b-a062-e3ce0cf793b9#page=1) would leave two more comparisons open. Neither clears two levels in these studies. For ramipril [one study](https://pdf.hres.ca/dpd_pm/00042682.PDF#page=26) fell below the level we needed and [another](https://pdf.hres.ca/dpd_pm/00046876.PDF#page=26) reached it. Keep the conditions separate.

**Effect on the rankings.** None of those four uncertain misses was on any top-ten list. One shorter ParticleGAN run chose irinotecan. Its product SN-38 was [measured in blood](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=e518dfc6-7e93-4fee-a66c-51e1ab71c056), but even our larger free estimate was below the first lab test. No comparison between lists was settled.

## How much did this add?

| What we can compare | All 529 medicines | 359 missing lab data |
|---|---:|---:|
| Matched a product in the right cells | 16 | 12 |
| Two levels fit both sets of measurements | 5 | 3 |
| At least two plates at each level too | 3 | 2 |
| Cleared both gene checks | 0 | 0 |

We found conversion records for 108 medicines. A record can describe a product that is inactive or appears only inside cells. We checked the exact chemical in the lab against a blood measurement for that product after people took the original medicine. We never assigned a lab result to a different molecule. We scored the readings against both the measured disease pattern and ParticleGAN’s version. Neither found a two-level signal. The two scores share data.

Across the three projects we recovered **eight comparisons** for these products. Seven used a molecule already assessed separately in the same project. Fludarabine in lung cells was new to the listed screen. No product supplied a passing result for the original drug.

[Earlier decisions](../parent_levels/current.csv) · [Exposure checks](checked.csv) · [Compare all 33 rankings](coverage.csv) · [How we counted](REPLAY.md) · [Back to the main question](../../../README.md)
