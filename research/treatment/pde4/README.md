# Can a drug prediction recognize treatment in the same patient?

**Keep direct airway measurements.** A linked RNA model agreed with the sign of the measured sputum response in 10 of 17 people at the higher tanimilast exposure and 6 of 16 at the other exposure. The same model using measured cell states instead of ParticleGAN made the same number of correct calls. A chemical fingerprint did better numerically. Adding the model to data from two airway experiments did not establish an advantage.

[Patient outcomes](CLINICAL.md) · [Design](PROTOCOL.md) · [Frozen predictions](https://github.com/difflabai/copd-perturb-gan/commit/50db575) · [Decision](decision.csv) · [Reproduce](REPLAY.md)

## The clinical and molecular questions are different

In the [earlier crossover study](https://pmc.ncbi.nlm.nih.gov/articles/PMC7085203/), participants with COPD and chronic bronchitis took the inhaled PDE4 inhibitor or placebo on top of maintenance triple therapy. The authors reported local molecular effects. In a [different, longer comparison](CLINICAL.md) neither dose reduced the rate of moderate and severe attacks. The result below tests whether we can distinguish RNA responses. No person was linked between studies. This is not a prediction of who would experience an attack.

For each person within one tissue we used the post-treatment change in the active period minus the corresponding change in the placebo period. A positive projection means the profile moved in the direction predicted by that method. It can reflect cell mixture or generic drug effects. The two doses overlap in people and share placebo measurements. They cannot be counted as independent replication.

| Source of the predicted direction | Sputum, 1,600 µg twice daily | Sputum, 800 µg twice daily |
| --- | ---: | ---: |
| Linked ParticleGAN, CellGemma and chemistry | 10/17 | 6/16 |
| Replace ParticleGAN with measured state | 10/17 | 6/16 |
| Chemical fingerprint | 12/17 | 11/16 |
| Roflumilast N-oxide added to salmeterol in an airway line | 11/17 | 11/16 |
| GSK256066 added to indacaterol in an airway line | 7/17 | 9/16 |
| Combined results of both cultures | 10/17 | 9/16 |
| Add the linked forecast to the cultures | 11/17 | 9/16 |
| Add measured-context forecast to the cultures | 11/17 | 9/16 |
| Add fingerprint forecast to the cultures | 12/17 | 10/16 |
| Learn from other patients in this trial, leave one out | 12/17 | 13/16 |
| Three markers reported in the publication | 9/17 | 14/16 |

[Every projection, learning curve and sign interval](paired_rna.csv) · [Other patients only](other_people.csv) · [Comparisons on the same people](gains.csv)

The primary forecast used a 24-hour A549 cell response model for this new drug family, with 1,054 training compounds. It used a severe COPD basal-cell context in CellGemma and the three assay networks plus ChemBERTa. A549 is a cancer line. Sputum is a mixed human sample on background treatment. Even an apparently similar [total local concentration](CLINICAL.md) cannot establish equivalent active exposure. The comparison used 865 matched landmarks. Where available we also retained broader gene sets for culture references.

* The higher-dose primary fraction was 59% (Wilson 95% interval 36–78%, exact sign P = 0.629), below the planned 75%. Cosine with the group response was 0.018 and fell to −0.019 at the other concentration. Its difference against fingerprint was −11.8 percentage points (paired bootstrap interval −41.2 to +17.6).
* Adding the forecast to the culture directions increased higher-dose agreement by one person. The paired interval versus cultures alone ran from zero to +17.6 points. The combined direction still missed the activity test (65%, P = 0.332). The result with the original three markers varied sharply by exposure. Those markers were selected with prior outcome knowledge.
* In 14 people with both tissues at the higher dose, the linked model agreed in 8/14 sputum and 8/14 blood comparisons. The combined culture and model direction agreed in 11/14 versus 5/14 (difference +42.9 points, bootstrap interval +21.4 to +71.4). Replacing the generated state with measured context produced the same counts. The difference for the combined direction at the other exposure was only 2/13 and the interval included zero. The prespecified activity and local specificity requirements did not pass. [Tissue comparisons](specificity.csv)

### What can explain the strongest-looking responses?

An exploratory pattern points to a **shared airway response**. Two-hour salmeterol and indacaterol profiles, with no PDE4 drug added to the cells, each agreed in 14/17 higher-dose sputum comparisons. They also agreed in 11/16 and 13/16 at the other dose. Both can engage [overlapping cAMP signaling](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE106710). Participants were already taking maintenance drugs. This comparison cannot identify the cause or support changing therapy.

After seeing these numbers, we [specified additional checks](SPECIFICITY.md). On the common genes those two references had cosine 0.634. Removing their top 20 contributors left 14/17 and 12/17 higher-dose matches. CEBPD and RGS2 contributed strongly to both. Removing the component shared with the two bronchodilator directions from the combined forecast reduced agreement from 11/17 to 10/17. This projection is descriptive. It cannot assign molecular mediation.

Most importantly, we searched **130 correlated directions**. Flipping each person's sign independently but together across all directions gave minimum within-dose adjusted P values of 0.507 and 0.255. None stands out after this check, even before considering that two exposures were studied. This calculation assumes joint sign symmetry and cannot restore missing period assignments. [Sign reversal checks](simultaneous.csv) · [Sensitivity to leading genes](shared.csv) · [Contributions](leading.csv)

## Who was included?

The [public series](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE133513) has 495 arrays from 57 nominal IDs. Seven have discordant ages, including four with repeated combinations, so we excluded all seven IDs before requiring complete periods. Incomplete or abbreviated source labels were checked against detailed fields. Even perfect agreement would not resolve all identity questions. The study included current and former smokers, but individual smoking, severity and sequence could not be recovered. [Audit](audit.csv) · [Counts](paired.csv)

Requiring full short labels yielded 9/15 and 5/14 for the linked model. Comparing post samples alone gave 16/29 and 13/27. Allowing every available pre-sample for missing baselines yielded 57% at the higher and 41–44% at the other dose among 28 and 27 people. Post-only patients with neither strict comparison included 12 and 9 people respectively. Their results are not independent confirmation given prior access to the aggregate comparisons.

[Complete labels only](full_labels.csv) · [Baseline bounds](substitutions.csv) · [Post-only subsets](post_cases.csv)

The practical next test would compare a fixed prediction with independent airway measurements using the same background treatment, free exposure and a functional outcome such as mucus transport. An association in sputum cannot establish symptom relief, repair or fewer important attacks.
