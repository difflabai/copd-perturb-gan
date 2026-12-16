# Did either group breathe better?

[**Follow-up** · One group reported less trouble on stairs. The walking results were different.](../daily_function/README.md)

**Atorvastatin and simvastatin users had similar average lung function.** After adjustment, the atorvastatin group blew out 3 mL more in the first second (95% interval −91 to +98 mL). That difference changed direction among people reporting at least a year of use. The later survey period alone failed the balance check.

Of 245 atorvastatin and 404 simvastatin users, 159 and 257 had usable breathing tests. Just 13 and 27 respectively had a qualifying post-inhaler test showing persistent airflow obstruction. Only some people were eligible to take that second test. These results cover people with a history of smoking. They can’t tell us which medicine would help people with COPD.

The biggest difference, −188 mL for rosuvastatin compared with simvastatin, did not meet our rule after allowing for all 28 pairs (adjusted p = 0.081). Different underlying health or prescribing patterns could explain it. We found no reason here to prefer a statin for COPD.

[See the differences and intervals](https://difflabai.github.io/copd-perturb-gan/exams.html) · [All results](results.csv) · [Plan](PLAN.md) · [Data checks and replay](REPLAY.md)

## How many questions could we answer?

US adults aged 40–79 who had smoked at least 100 cigarettes, 2007–12. We used the test before a survey inhaler. We compared people who reported using one of two medicines for at least six months. We gave more weight to people with similar measured health and backgrounds.

| What we had | Count |
| --- | ---: |
| Pairs of medicines chosen before comparing exam results | 28 |
| At least 50 current users in each group | 15 |
| Enough comparable exams | 3 |
| Unresolved medicines included in those comparisons | 3 of 360 |
| Of those, no comparison in our earlier trial search | 2 |
| Of those, also no separate cell test | 0 |
| On the list for two new gene measurements and in a usable comparison | 0 |

The first ParticleGAN top ten in the product screen had no medicine in a usable comparison. The repeat run had 2. [Coverage for every ranking](coverage.csv) tells us which predictions could be studied in these exams. These groups share people. They cannot score a model trained to predict changes in gene activity.

**What’s missing?** We have one exam per person. We lack a before-and-after comparison, complete prescription reasons and dose, and a reliable measure of who stopped a drug because of harm. Compare changes in breathing over time in people with confirmed COPD, including those who quit smoking. Record flare-ups and side effects. These observations give no reason to change medication.

[Look up a medicine](medicines.csv) · [Count users](pairs.csv) · [See the groups we left out](details.csv) · [Check the survey sources](sources.csv)
