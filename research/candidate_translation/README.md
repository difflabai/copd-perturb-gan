# Which COPD screen candidates have evidence for better breathing or fewer exacerbations?

The oral sildenafil, IV daptomycin and nasal budesonide entries have no matching smoke-exposed airway-organoid measurement for the Unified v17 functional model. The most directly supported treatment decision in this panel concerns **inhaled combination therapy with budesonide** in patients with a history of exacerbations. The nasal OTC listing and the lung-delivered combination are different products. [Source ranks and routes](../../results/expanded/screen_ranks.csv) · [ETHOS randomized trial](https://pubmed.ncbi.nlm.nih.gov/32579807/)

## Sildenafil and exercise capacity

Sildenafil ranked first in the original transcriptomic screen and missed the direction rule on repeat. Human studies give different answers according to pulmonary hypertension (PH), the comparator and the outcome. None of these trials established alveolar repair. [Repeat results](../../results/expanded/repeat_decisions.csv)

| Placebo-controlled trial | Outcome | Implication for the screen |
| --- | --- | --- |
| CT emphysema and COPD without PH, 10 people, crossover | Six-minute walk distance difference −7.8 m (95% CI −23.2 to +7.5). Resting gas exchange and quality of life worsened. | Direct evidence weighs against general use for exercise limitation in this population. [Lederer et al.](https://pubmed.ncbi.nlm.nih.gov/22360383/) |
| Severe COPD, 37 randomized, 33 completed | Median 12-week change in walk distance was +190 m in 15 sildenafil completers and 0 m in 18 placebo completers. | Preserve this positive result alongside attrition and the other trials. [Rao et al.](https://pubmed.ncbi.nlm.nih.gov/21545068/) |
| COPD with increased pulmonary artery pressure during rehabilitation, 63 randomized | The estimated between-arm difference in cycle endurance change was −7 s (95% CI −540 to +244). | The enrolled rehabilitation population had no demonstrated added endurance benefit. [Blanco et al.](https://doi.org/10.1183/09031936.00176312) |
| Severe PH associated with COPD, 28 in the final study population | At 16 weeks pulmonary vascular resistance was 1.4 Wood units lower relative to placebo. The authors also reported improved BODE index and quality of life. | Keep a separate severe-PH research question. This pilot did not establish an effect on hospitalization or survival. [Vitulo et al.](https://pubmed.ncbi.nlm.nih.gov/27329400/) |

## Budesonide, daptomycin and organoid evidence

- **Budesonide, rank 10.** The catalog’s OTC example was nasal. In ETHOS, among patients with moderate-to-very-severe COPD and a previous exacerbation, the annual rate of moderate or severe exacerbations was 1.08 on the higher-budesonide triple inhaler and 1.42 on the same two bronchodilators without budesonide. The difference was 0.34 fewer events per person-year (rate ratio 0.76, 95% CI 0.69–0.83). Confirmed pneumonia affected 3.5–4.5% across steroid-containing groups and 2.3% on the two bronchodilators. In EUROSCOP, 912 of 1,277 continuing smokers with mild COPD completed three years. Inhaled budesonide produced an early FEV1 change, and the decline from month nine onward was similar between groups. Exacerbation prevention, sustained lung-function decline and structural repair are separate claims. [ETHOS](https://pubmed.ncbi.nlm.nih.gov/32579807/) · [EUROSCOP](https://pubmed.ncbi.nlm.nih.gov/10379018/)
- **Daptomycin, rank 6.** Its directional RNA score passed both runs. Neither run had a measured lung-cell-line row for this ingredient. The marketed product is IV and its label warns of eosinophilic pneumonia. Keep the RNA observation as a screen result. A direct epithelial function measurement with the active drug at a tolerated lung exposure would be required before spending a COPD repair retest slot. [Matched cell-line coverage](../../results/expanded/repeat_decisions.csv) · [Daptomycin label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=5e1f739a-eb81-43d8-9a14-89f32b7e1ba1)
- **Olodaterol, measured reference.** In the additional smoke-exposed mouse organoid panel, the observed alveolar count gain was −1 percentage point, versus +7.7 predicted by v17 and −1.6 by ridge. All missed the +25-point functional threshold. Two human randomized trials found improved postdose FEV1 with inhaled olodaterol, illustrating how a bronchodilator can help airflow while failing the organoid criterion. Keep human airflow and lung repair as distinct decisions. [Organoid measurements](../functional_transfer/followup_scored.csv) · [Replicate human trials](https://pubmed.ncbi.nlm.nih.gov/24966672/)

## Did budesonide restore lung structure?

A separate randomized trial followed 254 current smokers with COPD by annual CT for two to four years. The primary lung-density measure fell by 1.12 g/L per year with inhaled budesonide and 1.81 with placebo (difference +0.69 g/L per year, p=0.09). A secondary measure favored budesonide, with low-density lung increasing 0.4 versus 1.1 percentage points per year. Both groups continued to lose lung density. FEV1 fell 54 versus 56 mL per year. These measurements leave a possible slowing effect unresolved and show no structural recovery in either group. [Randomized CT study](https://doi.org/10.1080/15412550902772593)

## Reproduce the comparison

This retrospective audit used sources checked on December 5, 2026. It starts from the nominated catalog rows in the pinned source table. It compares their exact recorded names, ignoring case, with every development and held-out identity in the functional assay. The panel was chosen for this review. It does not estimate predictive performance across the full catalog. A missing match means that the archived model inputs contain no such record. Each clinical contrast retains its population, endpoint and comparator in the source report. Rounded arm rates yield approximate differences. Blank denominators identify published summary measures and are never used as patient counts. [Panel and source digest](panel.json) · [Arm values and primary sources](clinical.csv) · [Calculated contrasts and matching assay rows](audit.json)

From the repository root, use the pinned environment in [the v17 requirements](../patient_outcomes/requirements.txt) and run the commands below. The first replays both ALZ Unified v17 settings and both seeds with ParticleGAN 0.16.2. The second verifies the formulation and checkpoint input digests and rebuilds the clinical contrasts offline.

```sh
python -B research/functional_transfer/reproduce.py
python -B research/candidate_translation/audit.py
git diff --exit-code -- research/functional_transfer research/candidate_translation
```
