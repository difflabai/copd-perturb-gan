# Does giving medicines their own five places help?

**One of our five passed both later lab tests. We would set it aside.** ParticleGAN moved semaxanib from seventh to fourth but dropped vorinostat from third to eleventh. The best starting rule and the original lab score each picked one pass too. A simple regression picked two.

![Semaxanib ranked fourth and passed both checks. The other four choices fell short. Simple regression picked two passes.](../../../docs/prior-use.svg)

## What did the tests actually measure?

Three picks changed a [human bronchial cell reading](https://pubchem.ncbi.nlm.nih.gov/bioassay/743267). Only semaxanib also passed the [rat thyroid cell test](https://pubchem.ncbi.nlm.nih.gov/bioassay/743402). Both measured a protein with an inherited CFTR defect. We need better mucus clearance in airways damaged by smoking. Neither test measures that. Of the 28 compounds, **14** passed the bronchial test and **three** passed both. All three had only one reading in the first screen where our rule requires two.

| Later pass and rank | Half-response in the two tests | What we found when we checked |
|---|---|---|
| **Semaxanib · 4** | 10.84 and 3.24 µM | [Measured RNA](../mechanisms/observed.csv) at 10 µM scored 0.031, below our [minimum of 0.05](../mechanisms/PROTOCOL.md). These were cancer cells. In a separate study the drug [damaged lung tissue in rats](https://pubmed.ncbi.nlm.nih.gov/11104784/). |
| **Vorinostat · 11** | 0.933 and 14.17 µM | Neither of two donors had high [airway cell growth](../wider_tests/outcomes.csv) at 5 µM. Two [free blood estimates](../original_screens/README.md) were 0.35 and 0.92 µM. Its [label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=cd86ee78-2781-468b-930c-3c4677bcc092) warns of blood clots. |
| **Quinestrol · 22** | 3.31 and 25.12 µM | A [separate submission](RECHECK.md) missed an imaging check. A [human study](https://pubmed.ncbi.nlm.nih.gov/4190444/) documents estrogen effects. We have no matched free airway concentration or evidence of sustained benefit. |

Semaxanib has been given by [intravenous infusion in cancer studies](https://pmc.ncbi.nlm.nih.gov/articles/PMC2361651/). A [dose study](https://aacrjournals.org/clincancerres/article/8/9/2798/289189/Results-of-a-Phase-I-Dose-escalating-Study-of-the) reported plasma levels of 3.2–5.6 µg/mL after maintenance infusions. With molecular weight 238.28, that is about 13–24 µM total. This tells us little about free drug in the airway over time. The animal finding raises a concern about the very damage we want to avoid. A historical database link alone would not justify pursuing it.

**Availability check.** Nine had a single-ingredient listing in our US or Canadian snapshots. Only vorinostat passed both tests. It ranked third among those nine. Ten of all 28 had a separate airway growth result at 5 µM, and none met that study’s high-growth rule. We would need a reproducible gain in mucus movement with the airway barrier intact at a tolerable exposure before pursuing a medicine from this screen.

## Did ParticleGAN improve the choices?

With three passes in the whole list and two already picked by one logistic model, even a perfect list could only win by one. The simple model picked vorinostat and quinestrol. The difference against it was −1 pass, with a paired 95% interval from −3 to +2. Drawing five at random from the 28 would pick at least one pass about 46% of the time.

The two seeds both moved from 16 to 17 training passes out of 20. The choices found one pass at each training size, but only one name in the first five with a quarter of the data remained in the final list. Shuffling the training answers found none. Restricting the earlier search to these same compounds would have found one pass. That earlier search could use other candidates’ families during training.

## How we checked

1. We [previously found](ATTAINABLE.md) that some promising lab results could never rank high enough. We set aside **28 compounds from 23 chemical families** before retraining. We kept 25 earlier matches and added 3 through [ChEMBL and DrugCentral](prior_use/candidates.csv). Eligible records can include experimental or withdrawn substances. A literal listing only covers the products and countries searched. [Correcting the structure import](PRIOR_IDENTITY.md) prevented ambiguous chemical matches.
2. We kept 122 other relatives out. On 949 training compounds from 714 families, we rebuilt [16 scores](COMPONENT_PLAN.md) with each training group held out in turn. We used [ParticleGAN 0.19.1](RELEASE.md) to propose combinations of those scores, beginning with 24 strong rules and repeating the search for four rounds. We compared **five choices per method** in one reserved list. The two model seeds give a stability check. They add no laboratory observations.
3. The study is retrospective. We already knew earlier results. We [saved the lists](https://github.com/difflabai/copd-perturb-gan/commit/78746cb4492d9e24189635d10e0ade8712e3b1dd) before joining the reserved grades in this comparison. Our [rule](PRIOR_USE_PLAN.md) required two extra passes over every comparison, no loss of successful families and a gain robust to uncertainty and missing outcomes. We resampled whole chemical families 10,000 times, comparing each pair on the same draws. The intervals describe selection within this panel. They do not measure treatment effects.

[All ranks and results](prior_use/results.csv) · [Tests by step](prior_use/checks.csv) · [Other measurements](prior_use/context.csv) · [All 48 rules](prior_use/pairs.csv) · [Learning curves](prior_use/curves.csv) · [Reproduce](PRIOR_REPLAY.md)
