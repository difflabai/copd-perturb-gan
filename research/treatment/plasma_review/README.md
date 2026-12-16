# Did a blood study let us check another COPD medicine?

**Yes. Pritelivir fell short.** We now have enough data to compare 169 of 529 medicines. None passed both lab checks. We still need measurements for 360.

A [study in 12 volunteers](https://journals.asm.org/doi/10.1128/aac.02641-14) gave us a peak blood level. We used [two estimates of protein binding](binding.csv) to calculate how much drug was free. The same pair of lab readings fit both estimates.

| Pritelivir in lung cells | Published gene data | ParticleGAN | Individual samples |
|---|---|---|---|
| Lower level, 0.0285 µM | Met target | Met target | Missed |
| Higher level, 0.0855 µM | Missed | Missed | Missed |

We needed both readings to meet the target. Each came from one plate. The individual samples are another way to summarize that experiment. This is weak evidence about a lab response and tells us nothing about easier breathing in people.

## What else did we learn?

| Medicine | What would make a comparison possible? |
|---|---|
| Alitretinoin, nisoldipine, trimebutine | The estimated free drug levels were below all the gene tests. We need lower readings. |
| Mecamylamine | Even if all the drug in blood were free, only one reading would fit. |
| Armodafinil, cyproheptadine | We found peaks. We still need to know how much drug was free. |
| Daunorubicin | [A binding study](https://pubmed.ncbi.nlm.nih.gov/32889347/) narrowed the range. It still includes levels that put one or both readings out of reach. |

**Which measurements would be useful?** In 52 cases the first reading already fell short. Adding just a lower reading would leave that result unchanged. [27 pairs of new gene measurements](../missing_levels/comparisons.csv) could reuse growth data we already have.

## How much depended on the source?

Of 118 medicines with two estimates, switching sources **added two comparisons** for fluvoxamine and vandetanib and **lost six** for acetaminophen, amoxapine, efavirenz, fluorouracil, pyrimethamine and sitagliptin. The two added pairs missed the gene target.

For acetaminophen, a limit between the two estimates selected two favorable readings. Neither database selected that pair. Growth was missing there. One of the two readings missed when we used the individual samples. Check the [original label, table footnote a](https://www.accessdata.fda.gov/drugsatfda_docs/label/2018/021123s016s017lbl.pdf#page=36) before interpreting units. It uses micrograms for acetaminophen and nanograms for the other compounds in the same row. The database records lack enough detail to establish the cause of the difference.

## What changed across all three searches?

We targeted 48 medicines that already had a pair somewhere but lacked a usable blood limit. Seven gained a limit. Pritelivir in the COPD screen was the only new complete comparison. The same 48 medicines appear 85 times across the projects. Blood measurements can carry across for the same drug and route. Gene responses stay with the cell type where we measured them.

We checked two other explanations for missing data.

* **A useful result filed under a different measurement.** A total blood peak can rule out levels that are too high even if protein binding is unknown. Among 7,820 records in [ChEMBL](https://www.ebi.ac.uk/chembl/) for our wider list of 108 medicines, 145 concerned peaks or binding. We excluded 81 as nonhuman and reviewed the remaining records for the substance, route, units and population.
* **The wrong blood estimate.** [Two sources](database.csv) covered 131 distinct medicines. Total peaks differed at least 20-fold for 10, free estimates for 11. Across the 236 drug–disease comparisons, changing sources gained five usable pairs and lost ten. All five additions missed. We reproduced the [earlier coverage counts](../clinical_overlap/alternatives.csv) and checked the units, new human reports and individual samples separately.

We never counted a total alone as a free level, averaged different studies or chose the source that produced a better gene result. A missing measurement stays open. These are retrospective comparisons using the existing ParticleGAN 0.18.1 scores. We did not use a predicted value as an observation.

[Current results](current.csv) · [All remaining gaps](gaps.csv) · [What each source changed](results.csv) · [Database comparison](agreement.csv) · [Local inventory](inventory.csv) · [What we left out](reviewed.csv) · [Methods and checks](REPLAY.md) · [Plan](PLAN.md)
