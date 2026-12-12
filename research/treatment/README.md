# COPD treatment decisions

**First, test whether the extra breathing practice itself helps people walk farther and feel better.** The strongest lead here comes from a randomized rehabilitation study. No drug or personal treatment rule from these models has demonstrated a patient benefit.

[Clinical comparison](activity/README.md) · [Figure and replication request](activity/share.md) · [What to share across all three projects](SHARE.md)

## What could change care?

In our secondary analysis, 17 of 25 people assigned extra breathing training walked at least 25 m farther in six minutes **and** improved by two or more points on the COPD Assessment Test. Four of 26 controls did both. Counting every missing outcome against the extra training arm gives 17/29 versus 7/29. Raising the symptom threshold to three points reduces the observed result to 6/25 versus 1/26.

The program added 30 minutes a day. A useful replication would keep practice time equal, specify both outcomes in advance and track harms. Verify [eligibility, smoking history and withdrawals](activity/share.md). The earlier walking analysis used the same trial. Neither of two trials supported choosing who gets the intervention from baseline models.

## Which compound is worth comparing?

[Compare ACY-1083 and compound 21](hdac6/share.md). They show similar target engagement in bronchial cells. With ACY-1083, [transport in cultures from three people with COPD](hdac6/functional/README.md) averaged 9% of reference with vehicle, 25% at 1 µM and 73% at 10 µM. Compound 21 lacks that comparison. Use [quercetin](basal/function/README.md) as a separate barrier reference.

Require a functional change across independent donors, viable cells and credible free airway exposure. Record smoking, cessation, severity and sampling site. Increased growth alone cannot show repair. A repair claim also needs a measured deficit before treatment and recovery beyond the untreated course.

## What did ML add?

* [Two of five chemistry picks met the growth threshold](airway/README.md) on the second screen. [CellGemma ranked quercetin sixth of eight](basal/README.md) against its measured RNA response.
* [Independent ParticleGAN fits](current_v17/FULL_RNA.md) missed the best simple reference on whole-expression error. [The cilia comparison](cilia/README.md) shows why a model trained on both groups can lose their separation.
* [Measured drug RNA](lincs/PROTOCOL.md) and [CellGemma with different cell profiles](cell_state/PROTOCOL.md) are being tested against the observed dose-specific growth results.

[Full evidence and replay](EVIDENCE.md) · [Earlier research PRs](previous.csv) · [Scoring rules](../PROTOCOL.md)
