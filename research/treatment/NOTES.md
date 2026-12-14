# COPD treatment study notes

[What to test next](README.md) · [Project overview](../../README.md) · [Data and methods](EVIDENCE.md)

**Separate prevention of attacks from everyday activity.** In [21 placebo comparisons](trial_effects/README.md), two of nine exacerbation outcomes and seven of twelve lung-function outcomes favored treatment. The clearest population-specific question concerns persistent exacerbations with elevated blood eosinophils despite maintenance therapy. [The linked networks](transfer/README.md) recovered three favorable comparisons in four choices. Fingerprints and pharmacology each found four.

[Trial results and serious event counts](trial_effects/TRIALS.md) · [Populations and exposures](trial_effects/populations.csv) · [Model comparison](transfer/comparison.csv)

[Mucus treatments](human_use/README.md) raise a more specific question. In the [acetylcysteine analysis](acetylcysteine/README.md), later episodes accounted for 72% of the crude gap in treated flare-ups. Each arm had 41 people with a hospital admission for an attack. Verify the [two subgroup counts](acetylcysteine/CLARIFICATION.md) and test recurrent events on current inhaled therapy. In [PANTHEON](acetylcysteine/pantheon/README.md) most of the estimated gap through the third attack came after the first. Its curves cover any severity.

[A smoke exposure check](cessation/README.md) found that CYP1B1 fell after quitting in eight of eight people. At fixed smoking status, the basal-cell model ranked the person with COPD higher in only 27–43% of pairs. Require a functional benefit before advancing a compound that reverses that score. [Figure](cessation/airway.png)

[Inhaled tanimilast](pde4/CLINICAL.md) reached high total sputum concentrations in one trial. Neither dose reduced attacks clearly in the later 3,024-person main comparison. The [severe episode rate](pde4/attacks.png) warrants an independent check. The two doses share one comparator. [Questions about event counts](pde4/COUNTS.md) · [Airway RNA test](pde4/PROTOCOL.md)

## Can the models make a better short list?

We [linked our networks to CellGemma](mechanisms/README.md) and used ParticleGAN twice. It created cell profiles and [proposed 16 preferences](feedback/README.md) that rank follow-up experiments. Different preferences often led to the same choices. Using the game settings increased the variety of choices, but the initial measurement did as well or better in the airway growth test. [Another 51 compounds](feedback/extension/README.md) supported keeping that benchmark.

[Training on the same airway assay](feedback/within/README.md) did not improve on the initial measurement. The two game controllers missed all three growth hits. Regression found the same two related compounds even without the neural forecasts.

The [human exposure check](reach/README.md) traced the only two-level airway RNA hit to a single project series. [Diazoxide](reach/diazoxide/README.md) lacks convincing human ciliary evidence. [BIIB021](hsp90/README.md) needs a credible separation of mucus transport from growth suppression. For established treatment questions, keep patient outcomes first.

## Earlier follow-up priorities

**First, test whether the extra breathing practice itself helps people walk farther and feel better.** The strongest lead here comes from a randomized rehabilitation study. No drug or personal treatment rule from these models has demonstrated a patient benefit.

[Clinical comparison](activity/README.md) · [Figure and replication request](activity/share.md) · [What to share across all three projects](SHARE.md)

**[Request a phenotype review](human_targets/MAPPING.md).** In Open Targets 26.12, a cardiac arrhythmia study supplied the only qualifying evidence for 57 of 213 targets at our COPD GWAS cutoff. We dropped vernakalant from consideration. [Model comparison](human_targets/README.md) · [Draft for curators](human_targets/share.md)

## What could change care?

In our secondary analysis, 17 of 25 people assigned extra breathing training walked at least 25 m farther in six minutes **and** improved by two or more points on the COPD Assessment Test. Four of 26 controls did both. Counting every missing outcome against the extra training arm gives 17/29 versus 7/29. Raising the symptom threshold to three points reduces the observed result to 6/25 versus 1/26.

The program added 30 minutes a day. A useful replication would keep practice time equal, specify both outcomes in advance and track harms. Verify [eligibility, smoking history and withdrawals](activity/share.md). [PR 56](https://github.com/difflabai/copd-perturb-gan/pull/56) already reported the same joint counts at 30 m in this trial. With [three points of breathlessness relief as well](activity/README.md#did-the-same-people-also-feel-less-breathless) the counts fall to 11/25 versus 2/26, and with six points to 1/25 versus 0/26. Neither of two trials supported choosing who gets the intervention from baseline models.

## Which compound is worth comparing?

[Compare ACY-1083 and compound 21](hdac6/share.md). They show similar target engagement in bronchial cells. With ACY-1083, [transport in cultures from three people with COPD](hdac6/functional/README.md) averaged 9% of reference with vehicle, 25% at 1 µM and 73% at 10 µM. Compound 21 lacks that comparison. Use [quercetin](basal/function/README.md) as a separate barrier reference.

Require a functional change across independent donors, viable cells and credible free airway exposure. Record smoking, cessation, severity and sampling site. Increased growth alone cannot show repair. A repair claim also needs a measured deficit before treatment and recovery beyond the untreated course.

## What did ML add?

* [ALDH2 declined in held basal arrays](human_targets/cells/README.md) but rose in the external alveolar comparison. A four-gene score failed to improve prediction of subsequent lung-function loss over clinical variables alone.
* The [genistein calibration](https://github.com/difflabai/osteoporosis-perturb-gan/blob/c49c502/research/treatment/genistein/model/README.md) matched one of four measured concentrations. Both primary airway scores placed triciribine ahead of quercetin.

[Simulated follow-up](https://github.com/difflabai/alz-perturb-gan/blob/4b8bd4b/research/treatment/monitoring/README.md) reached 19 of 30 people who missed the study goal in 20 slots. Logistic regression did as well. Splitting slots equally between programs reduced both counts to 17. The selected group had **lower symptom burden** at follow-up. Do not use this score to allocate help.

* [Two of five chemistry picks met the growth threshold](airway/README.md) on the second screen. [CellGemma ranked quercetin sixth of eight](basal/README.md) against its measured RNA response.
* [Independent ParticleGAN fits](current_v17/FULL_RNA.md) missed the best simple reference on whole-expression error. [The cilia comparison](cilia/README.md) shows why a model trained on both groups can lose their separation.
* In the [cell-profile test](cell_state/README.md), ParticleGAN and CellGemma with chemical structure returned zero of five growth hits across the 115-parent screen. [Reference profiles](cell_state/GENES.md) and [RNA plus chemistry](lincs/README.md) provide separate baselines. [Three-screen figure](cell_state/share.md)

[Full evidence and replay](EVIDENCE.md) · [Shared sources](EVIDENCE.md#where-the-evidence-overlaps) · [Earlier reports by commit](previous.csv) · [Scoring rules](../PROTOCOL.md)
