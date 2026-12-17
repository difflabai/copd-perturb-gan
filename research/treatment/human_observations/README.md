# Did better blood data help us compare more medicines?

**All six later blood measurements let us check vismodegib. It fell short every time.** One study followed three groups across two periods. Each group’s average peak covered two lab readings in each period. Neither the original analysis nor ParticleGAN found the gene change we wanted.

![All six later blood measurements let us check vismodegib. It fell short every time.](../../../docs/exposure.svg)

[Lung fluid and blood data](LUNG.md) · [Check a medicine](https://difflabai.github.io/copd-perturb-gan/#exposure) · [Every result](summary.csv)

For voriconazole we also found a measurement in the fluid lining healthy lungs. Even treating all of it as available, the two readings from individual wells fell short. The lower level had only one plate. We still need evidence in airways damaged by smoking.

## What did this let us compare?

**We recovered a result for one medicine under specific conditions.** Of 69 medicines with missing or uncertain blood data, 44 had two gene readings somewhere in the lab series. Only vismodegib gained matching free peaks in this review. Two of six first-use estimates covered a pair. All six estimates after repeated use covered a pair. In total we could check four distinct pairs. Both tests in each pair had readings from at least two plates.

The same groups were followed over time. We do not have independent replications for each peak. The [earlier range](../parent_levels/current.csv) and some of the new groups still allow too little drug for two readings. Vismodegib stays unresolved overall. [All six later checks and the single-use results](vismodegib.csv) · [Ranges](groups.csv)

## What if the blood level was higher?

For **168 of 170 previously assessable medicines**, both ways of scoring the disease pattern still missed at least one check at every larger blood estimate. We can reach that conclusion even when all we know is a minimum. It assumes that minimum is correct and uses the old rule for picking two lab levels. It says nothing about unmeasured levels, other cell types or breathing or lung function.

Gefitinib could give a different result at 10 µM, far above the earlier 0.1881 µM estimate. Protriptyline would still lack a growth check at the first higher level where ParticleGAN’s score changes the answer.

If we could use *any* tested pair separated by at least a factor of two, **157** still fell short throughout. Using the [revised estimates](../active_parent/README.md) and the original pair rule gave **165 of 167**. A different study with a *lower* peak can still make a pair impossible to check. Crizotinib fit the lab tests in just three of six groups. All three fell short. The other three had too little free drug to check.

## Across the whole list

We searched all 593 distinct medicines in the three projects. We found 50 group summaries for 10 medicines in this project in the [blood comparison](SAMPLES.md). Of those summaries, 17 covered two lab readings for 5 medicines. Every comparison fell short. There were at least two lab plates at each level for 16 of those comparisons. A drug can have several groups, times and studies. These are repeated checks of the same data.

[Blood sources and exclusions](SAMPLES.md) · [Other assumptions](ranges.csv) · [All higher levels](limits.csv) · [How to verify](REPLAY.md) · [Original decisions](../parent_levels/current.csv)
