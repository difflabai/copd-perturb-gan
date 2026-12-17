# Can we check any of the 359 medicines that lacked data?

**We could check three more medicines under specific study conditions. All three missed the gene target.** We matched lab tests to blood levels in individual studies. Only melphalan still fit when we required larger groups, repeat tests and lower estimates.

![Study summaries covering two lab levels. Melphalan 2 of 3, chlorambucil 1 of 5 and cobimetinib 1 of 55.](../../../docs/study-peaks.svg)

[See the 9 medicines](https://difflabai.github.io/copd-perturb-gan/#peakgroup) · [Study groups](readings.csv) · [Lab results](levels.csv) · [What changed for each medicine](medicines.csv)

## Which three?

* **Melphalan** had the clearest comparison. In a [crossover study](https://clinicaltrials.gov/study/NCT00925782?tab=results), two preparations given by vein to the same 24 adults with myeloma both covered two gene measurements. The [clinical review](https://www.accessdata.fda.gov/drugsatfda_docs/nda/2016/207155Orig1s000_Orig2s000MedR.pdf#page=55) confirms the peaks. An [oral study](https://clinicaltrials.gov/study/NCT00985959?tab=results) didn’t reach the pair. Even at half the lower free estimate, the two intravenous results still gave a comparison. The gene pattern fell short throughout. Some higher levels also had growth warnings.
* **Chlorambucil** barely qualified. Just one of five summaries reached both levels. A [group of four people with leukemia](https://clinicaltrials.gov/study/NCT01808326?tab=results) had a day-four geometric mean of 884 ng/mL in serum. Assuming [1% free](https://www.accessdata.fda.gov/drugsatfda_docs/label/2010/010669s030lbl.pdf#page=1) as in plasma gives 0.0291 µM. The second lab reading was at 0.0285 µM. The lower end of the reported 95% confidence interval would give only 0.0223 µM. All four plate readings missed the gene target.
* **Cobimetinib** qualified in just one of 55 summaries across the binding estimates. Another was borderline. Only three people contributed to the [qualifying peak](https://clinicaltrials.gov/study/NCT00467779?tab=results). That group received more than the [study found tolerable](https://pmc.ncbi.nlm.nih.gov/articles/PMC6863157/) on that schedule. Both lab levels also had growth warnings. This is a poor treatment lead.

## Can we tell which model did better?

Eight of the 33 lists chose cobimetinib. Two others chose chlorambucil. Neither drug appeared on the final two ParticleGAN lists, although earlier runs picked them. Melphalan appeared on none. Treating the three as misses **under these study conditions** would narrow 246 of 528 list comparisons. Sixteen would lose two unknown differences and 230 would lose one. None would be settled. Requiring larger groups, repeated plates and half the estimated free amount leaves only melphalan, which doesn’t separate any lists.

**The better question for the model comparison is still [riluzole](../active_parent/README.md).** The two gene readings are missing. Growth results and another blood study can’t supply them.

## What counts as a comparison?

We looked for studies that reported how much of a medicine reached blood. For each group, we estimated how much was free to act. We asked whether even the lower estimate covered two lab concentrations at least twofold apart. We checked the gene response against the same two patterns, one from measured cells and one from ParticleGAN. Both use the same drug readings.

Of 359 incomplete cases, 184 had a peak lead in this search. After review we kept **170 group or visit summaries across 20 studies for 9 medicines**. People can appear more than once. 4 summaries covering 3 medicines gave a comparison. Every pair missed the gene target against both patterns. A separate calculation using individual wells gave 40 comparisons across four medicines and no passes.

**The main count hasn’t changed.** A peak in one group can answer a narrower lab question. It cannot erase lower measurements, demonstrate sustained exposure in the affected tissue or tell us whether a medicine helped people.

[Original question](PLAN.md) · [Counting rules](CRITERIA.md) · [Sources and checks](REPLAY.md) · [Back to the report](https://difflabai.github.io/copd-perturb-gan/)
