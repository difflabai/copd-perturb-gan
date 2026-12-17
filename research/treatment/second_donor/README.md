# Which airway signals held up?

**We can compare all 1,277 entries across two donors.** The earlier model comparison needed chemical structures and covered 691. Reading the original lab results by their exact sample labels recovered five growth signals among the other 586. Only one of those five, luteolin, also had larger clusters. Three of the five had no reported cluster test.

![Thirteen entries increased the signal in both donors. Seven of the thirteen repeated with a fresh supply. Of six tested for cluster size, three produced larger clusters.](../../../docs/second-donor.svg)

**The three strongest initial readings failed with fresh material.** Dyclonine, chlorothiazide and pinacidil ranked first through third in both donors. Each fell short on repurchase. Two donors can agree and still point us in the wrong direction. A larger cluster does not tell us whether an airway clears mucus, keeps a protective barrier or helps someone breathe.

**What did the models add?** We could now compare 817 compounds with both donors and gene data. The first reading found five high results in the other donor in five choices. The ParticleGAN and CellGemma combination found zero. [See what happened when we used both](MODELS.md).

## Could we do less work?

Each person’s cells gave 1,277 readings. We used the first to decide which results we would pay to repeat. This is a replay of an existing study. We ordered donor 1 first and then checked both directions.

| Second measurements to buy | Total readings | Growth signals retained | Compounds with a low reading spotted |
|---|---:|---:|---:|
| Just the 14 high first readings | 1,291 | 13 of 13 | 54 of 57 |
| All 68 high or low first readings | 1,345 | 13 of 13 | 54 of 57 |
| 125 readings beyond one standard deviation | 1,402 | 13 of 13 | 56 of 57 |
| All 1,277, as in the lab | 2,554 | 13 of 13 | 57 of 57 |

The first rule saves 1,263 second readings here. It preserves all two-donor hits **by definition**. A sample can only pass if its first reading passes. A high reading means a growth signal more than 1.96 standard deviations above the plate reference. A low reading falls more than 1.96 below it. It calls for checking cell health, without establishing toxicity. We count a warning when **either** donor has a low reading. The 14-test rule misses all 47 low readings in donor 2a. Of those, 44 already had a low reading in donor 1.

The two donors disagreed about two early signals. Oxfendazol passed only in donor 2a and still cleared the two-donor mean. Quetiapine passed only in donor 1. Neither repeated with fresh material. Taking just the five highest readings in either donor recovered five of the 13 initial signals, yet only two of those five repeated.

We explored the 125-test rule **after seeing the results**. It checks values more than one standard deviation in either direction. It missed a warning for lamivudine. Reversing the order took 121 repeats and missed warnings for bezafibrate and proglumide. All 13 initial hits remained. A random audit of 10% of skipped samples would have only about a one-in-ten chance of finding the single overlooked warning in the forward comparison. Keep full coverage when a missed warning would matter. These counts refer to compound–donor results, not plates, costs or numbers of people. We cannot test how the rule generalizes beyond these two people here.

## Which compounds deserve a closer look in the lab?

| Compound | What held up | Why the question stays open |
|---|---|---|
| **Luteolin** | Growth, colony formation and larger clusters. It was absent from the 691 because its structure had no link there. | A different cell line had [higher barrier resistance but slower growth at higher levels](https://www.mdpi.com/1422-0067/25/22/11999). We need to see function and growth at the same exposure in airway cells from people with COPD. |
| **Abacavir sulfate** | Growth and larger clusters. The [supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC12045047.1/joces-138-263487-s1.pdf#page=2) also compares related drugs. | Its salt has two parent molecules. The nominal level may exceed a short-lived free blood peak. It carries a [warning for potentially fatal allergic reactions](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=e3961e38-20d5-4014-a9d5-1ab13611abb9). |
| **Leflunomide** | Growth and larger clusters. | [Very little of the parent compound circulates](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=e85c4eed-794c-409b-aed5-3c857b14b1fb) after oral use. Its metabolite is a separate question. |

Phenazopyridine increased colony formation but did not give larger clusters. Nabumetone and rabeprazole repeated for growth only among the measured outcomes. Ethinylestradiol repeated, with no reported cluster-size result. A missing result stays unknown.

The growth measurements use light from an enzyme as a proxy. We checked [two public enzyme screens](READOUT.md) for a possible measurement artifact. Of 15 entries with fresh-supply tests, ten were comparable. None had an active inhibitor result at 10 µM or below. Results for leflunomide and nabumetone conflicted at higher levels. This check cannot rule out other interference or differences between lots. **The next useful comparison is whether mucus moves better while the airway barrier stays intact.** None of these results supports a new treatment.

## Why the counts changed

* **1,277** paired labels give the full comparison. All 15 that passed in either donor had a fresh-supply test. Six had a cluster-size result. Those 15 were already selected, so their retest rate is not the rate for all 1,277.
* **913** have usable chemical structures under the new rules. We kept 494 earlier links, added 419 and set aside 197. With only two-source matches, 874 remain. A separate [salt check](multiple.csv) identifies 15 more without assuming a dose basis. We did not add them to the 913.
* **817** have comparable gene data. Of the 13 growth signals, eight remain, up from seven before the new check. Four growth signals remain among 259 compounds with verified product matches. None of the seven with an exact 5 µM gene profile passed. All comparisons use the original two donors.

[All 15 signals](all_signals.csv) · [Costs and missed readings](options.csv) · [Five and ten picks](cost.csv) · [Fresh supply](fresh.csv) · [Structure checks](identity.csv) · [Coverage by source](counts.csv) · [Reporter checks](fresh_enzyme.csv) · [Active form and exposure](EXPOSURE.md) · [Reproduce](REPLAY.md)

We used the [Ishii, Orr and colleagues study](https://doi.org/10.1242/jcs.263487), Table S2 and Figure S2, under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Our contribution is the full comparison, measurement budget and checks above. The [earlier model results](../wider_tests/README.md) remain available.
