# Could a better estimate inside the lung change the answer?

**Better concentration data alone won’t turn these five drugs into two-level hits.** Even with no upper limit, none of 28 repeated pairs passed our original gene test across plates. Two of the drugs had only one concentration tested.

| Medicine | Levels with two or more plates | Pairs at least twofold apart | Passed on every plate |
|---|---:|---:|---:|
| Itraconazole | 6 | 15 | 0 |
| Fluticasone propionate | 5 | 10 | 0 |
| Salmeterol | 3 | 3 | 0 |
| Albuterol | 1 | 0 | Unknown |
| Budesonide | 1 | 0 | Unknown |

We used the original drug identity and A549 series. For both levels we checked the mean profile and every plate against the earlier measured cutoff (0.1115). With the separate ParticleGAN cutoff (0.1141) the count was also zero. Cell growth was unknown at these matched levels. A miss on this test cannot tell us whether an inhaler works in people.

## Can we make two levels comparable?

* **Itraconazole.** [Tables 1 and 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC521869/) report oral parent drug in lung lining fluid in healthy volunteers. At 4, 8, 12, 16 and 24 hours the means were 0.3, 0.3, 0.5, 0.3 and 0.2 µg/mL, from groups of 5, 6, 5, 5 and 5. We excluded the metabolite. Using 705.65 g/mol for [the parent](https://www.ebi.ac.uk/chembl/explore/compound/CHEMBL64391) gives 0.283 to 0.709 µM. Treating each total mean as a generous upper limit allowed three pairs at each of the first four times and one at 24 hours. None passed. We could use the same levels at several time points, so these counts overlap.
* **Fluticasone propionate.** We used [the observation markers in Figure 4e and 4h](https://pmc.ncbi.nlm.nih.gov/articles/PMC12001274/) after inhalation. Early samples from lavage and from absorption strips were broadly in the 100–1,000 nM range. These methods differ. [Lavage can collect undissolved particles](https://bpspubs.onlinelibrary.wiley.com/doi/full/10.1111/bph.15621). We used an illustrative range of ceilings, keeping them separate from observed values. At 0.001, 0.01 and 0.1 µM we had no repeated pair. At 1 µM the repeated levels 0.04115, 0.12346 and 0.37037 µM gave three pairs. None passed.

We cannot infer sustained unbound concentration at the site of action from these measurements. The point of removing the ceiling is to test whether **any** possible ceiling could change the answer with the current data. We keep the original exposure decisions.

## Does the cell response resemble the tissue response?

At 10 µM, the highest repeated level, the fluticasone profile in seven plates correlated +0.157 with six-month changes in the COPD biopsies. Dropping one plate at a time gave +0.148 to +0.163. The corresponding comparisons were +0.190 for budesonide in two plates against the healthy crossover, and −0.003 for salmeterol in ten plates against its addition to fluticasone at month six. The different times, cell types and exposures limit transfer. These are correlations across genes, with no new participants.

[Every pair](pairs.csv) · [Exposure assumptions](exposure.csv) · [Every plate comparison by level](transfer.csv) · [The control in patients](README.md)
