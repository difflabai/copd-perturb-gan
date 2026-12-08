# Choosing a CFTR drug to test in COPD airway cells

**Keep all three drugs in a confirmatory donor experiment.** In cells from four people with COPD, the leading drug differed by donor. ParticleGAN picked the largest measured increase in airway ion current twice. Its choice retained at least 80% of the largest increase in three donors, but only 22% in the fourth. Two separate assays, ivacaftor and icenticaftor, captured at least 89% in all four. That pair emerged after comparing the results and needs a fresh donor test. [Prespecified decision](PROTOCOL.md) · [Observed single drugs and pairs](observed_panels.csv) [Separate drug model comparison](separate/README.md)

With ivacaftor measured first, a two-assay model captured the highest current in all four donors. A model allowed to stop early missed the largest gain. [Second-assay predictions and five paired mucus-transport responses](second_assay/README.md)

![Measured and predicted current changes in four COPD donors](airway_currents.png)

## What actually changed in drug-treated cells?

The source study grew bronchial epithelium from endobronchial brushings from seven people with GOLD II–III COPD and seven healthy controls. COPD donors averaged 70 years of age, 53 pack-years of smoking and FEV₁ of 44% predicted. Control donors were younger and nonsmokers. Individual cessation durations and CFTR genotypes were unavailable. The study measured a deficit in stimulated chloride current in COPD cultures, averaging 6.64 µA/cm² versus 16.55 in healthy controls. It tested three potentiators at an acute nominal 5 µM apical exposure in four selected COPD donors. Each value below is the drug-treated current minus the matched vehicle current from Table S2. Three to four inserts contributed per condition. [Primary study, Figures 2–3](https://doi.org/10.3390/ijms27198803) · [Source tables S2–S3](https://mdpi-res.com/d_attachment/ijms/ijms-27-08803/article_deploy/ijms-27-08803-s001.zip)

| COPD donor | Vehicle | Ivacaftor | GLPG1837 | Icenticaftor | ParticleGAN choice | Share of best measured increase |
| --- | ---: | ---: | ---: | ---: | --- | ---: |
| D4 | 15.39 | **+1.86** | −5.51 | −6.54 | Ivacaftor | 100% |
| D5 | 10.60 | **+4.54** | +1.00 | +0.52 | GLPG1837 | 22% |
| D6 | 2.59 | +0.01 | −0.10 | **+0.57** | Icenticaftor | 100% |
| D7 | 15.80 | +0.87 | **+12.03** | +10.71 | Icenticaftor | 89% |

Two donors with nearly identical vehicle currents had opposite responses to GLPG1837 and icenticaftor. In D6 even the highest response was small. D7's two largest treated means were 27.83 ± 6.15 and 26.51 ± 6.79 µA/cm² (mean ± technical SEM). The 1.32-unit difference is small compared with that within-donor uncertainty. Lowering the leading drug by one SEM and raising all others by one SEM preserved the point-estimate winner in D4 and D5 only. This is a sensitivity check on the published means. Raw paired insert values and their covariance were unavailable for recalculating paired uncertainty. [Means and reported SEMs](measured.csv) · [Margins by donor](measurement_margins.csv)

In a descriptive coverage check, three of the four donors below 4 µA/cm² in the separate baseline Table S3 were never tested with any drug. Three of four tested donors had at least one increase of 1 µA/cm². Across all seven, the compatible count is three to six. Selecting all new donors by low baseline current would emphasize the population with least direct evidence. The study measured acute ion transport. Drug-induced changes in sustained mucus movement, epithelial viability and lung function in those donors remain unknown. [Donor coverage and smoking exposure](donors.csv)

## What did held-out inference add?

Sixteen fits used the current PyPI ParticleGAN 0.16.2 wheel, the shared ALZ Unified v17 specification, two settings, two seeds and four leave-one-donor-out folds. Each fit saw nine donor–drug measurements from three people. No drug measurement from the target donor entered preprocessing or fitting. The input at forecast time was that person's vehicle current. We froze the protocol before extracting Table S2 and committed drug forecasts before computing errors. The publication had already described some individual responses. This retrospective design tests the stated rule within this study. [Formulation](../replication_priorities/inputs/formulation.json) · [Per-drug forecasts](forecasts.csv) · [Training and sampling](fit.py)

| One-slot rule | Exact best picks / 4 | Mean shortfall from best ↓ | Mean absolute error on all 12 effects ↓ | Donors retaining ≥80% / 4 |
| --- | ---: | ---: | ---: | ---: |
| ParticleGAN, 3,000 updates | 2 | 1.22 | 8.94 | 3 |
| Other donors’ mean drug increments | 0 | 5.69 | 4.96 | 0 |
| Closest donor on vehicle current | 1 | 4.77 | 7.79 | 1 |
| Zero increment for all drugs, tie broken by table order | 2 | 2.93 | 3.69 | 2 |

The primary model beat the two informed baselines on mean selection shortfall and found all three donors with a measured 1-unit response. It missed D5's 2-unit response. Omitting each donor from scoring in turn gave mean model shortfalls of 0.44–1.62. Its predicted increments for the three drugs differed by **only 0.0019–0.0041 µA/cm² within each donor**. In D7 it forecast a decrease of about 3.2 for every drug, even though two increased current by more than 10. Testing only drugs predicted to improve current would have excluded the largest response in the dataset. Among 81 ways to pick one drug uniformly per donor, 13 achieved equal or lower mean shortfall. This enumeration describes the small choice set. It does not test clinical efficacy. [Decisions](donor_choices.csv) · [All checkpoint scores](scores.csv) · [Donor influence](donor_influence.csv) · [Uniform-choice comparison](random_choice_reference.csv)

At 750, 1,500 and 3,000 updates, the primary made one, zero and two exact best picks. The two prescribed settings produced identical states and draws at matched fold and seed. The seeds separately chose different drugs in two donors. Moving the vehicle input over 41 equally spaced points within one reported SEM preserved the original choice in 28/41, 40/41, 41/41 and 29/41 points for D4 through D7. These fractions describe an input grid. Table S3 separately reports baseline currents of 11.38 and 1.77 in D4 and D6, which differ from their matched Table S2 vehicles. Using those baseline inputs switched D4 to GLPG1837 and increased its shortfall from zero to 7.37. [Seed forecasts](seed_forecasts.csv) · [Input sensitivity](input_sensitivity.csv)

**Two slots are worth testing prospectively.** With ivacaftor and icenticaftor assayed separately, the larger response was the measured maximum in three donors and 10.71 of 12.03 in D7. Choosing the pair by the smallest worst-case shortfall in the other three donors retained only 0.01 of 0.57 in D6. That leaves a concrete replication question. Freeze the ivacaftor–icenticaftor pair, test all three individually in new donors spanning low and higher baseline current, and measure sustained mucus movement and viability at measured active exposure. Maintain the full panel until the pair reproduces. [Pair chosen without each donor](pair_transfer.csv)

## How far did the airway result translate?

- **Ivacaftor.** In a separate acute smoke-exposure experiment on human bronchial epithelium, measured mucus transport rose from 0.27 to 2.7 µm/s with ivacaftor. In a 40-person randomized chronic-bronchitis COPD trial, 12 weeks of treatment showed no clear improvement in whole-lung mucociliary clearance, spirometry or symptoms. The paired mucus-clearance analysis included 18 participants. Mean peak total plasma concentration was 695 ng/mL, approximately 1.77 µM using molecular weight 392.49. The drug is about 99% plasma protein bound. The acute 5 µM airway application and the unmeasured free concentration at a patient's airway surface cannot be equated. Any adverse event occurred in 19/29 on ivacaftor and 6/10 on placebo, with diarrhea recorded in seven versus zero. [Smoke-exposed epithelial experiment](https://doi.org/10.1371/journal.pone.0039809) · [Randomized trial and exposure](https://pmc.ncbi.nlm.nih.gov/articles/PMC12091003/) · [FDA label](https://www.accessdata.fda.gov/drugsatfda_docs/label/2026/203188s044lbl.pdf)
- **Icenticaftor.** In the 974-person dose-ranging study, the primary 12-week airflow dose–response endpoint was negative. The 300 mg twice-daily arm differed from placebo by +12 mL in trough FEV₁ (90% CI −12 to +35). At week 24 the observed mean changes differed by +36 mL and adjusted cough/sputum changes by −0.40 points. Serious events affected 33/250 in that arm versus 15/251 on placebo. The 92-person earlier trial found a small airflow signal but no improvement in lung clearance index, a measure of ventilation distribution. A 54-person study terminated by sponsor decision estimated a 12-week COPD Assessment Test difference of −1.39 points (80% interval −3.55 to +0.78). These results support testing the cellular response against mucus and symptoms before using it to choose treatment. [Dose-ranging trial](https://pmc.ncbi.nlm.nih.gov/articles/PMC10449083/) · [Earlier trial](https://pubmed.ncbi.nlm.nih.gov/33116455/) · [54-participant registry](https://clinicaltrials.gov/study/NCT04268823)
- **GLPG1837.** Its largest current increase came from D7. A ClinicalTrials.gov search for GLPG1837 in COPD returned no registered patient study on 8 December 2026. Whether this compound improves mucus clearance or symptoms at a tolerable exposure in COPD remains open. [Registry search](https://clinicaltrials.gov/search?cond=Chronic%20Obstructive%20Pulmonary%20Disease&intr=GLPG1837)

For ivacaftor the registry and publication present different airflow estimates and denominators. The registry lists +1.5 versus −0.4 FEV₁ percentage points and 29 versus 10 in its outcome module. The paper gives −1.5 versus −0.4 for prebronchodilator FEV₁ in 19 versus 10 assessed. Serious-event counts also differ between the registry and article. The reports do not establish a common definition for pooling those figures. [Registered summaries](clinical_outcomes.csv) · [Registry safety](registry_safety.csv) · [Clinical contrasts with original interval levels](clinical_contrasts.csv) · [Ivacaftor registry](https://clinicaltrials.gov/study/NCT03085485)

## Replay

Use the repository Python environment, Poppler and the packages in the root requirements. Run these commands from this directory. The supplemental PDF and archive are checked by SHA-256. Registry records are pinned by canonical JSON hash. Default commands recompute and compare outputs. Independent refits compare every saved array and all three checkpoints. [Source extraction](sources.py) · [Clinical extraction](clinical.py)

```bash
python -B sources.py /tmp/copd-cftr-supplement.zip
for donor in D4 D5 D6 D7; do
  for setting in primary challenger; do
    for seed in 22 251; do
      python -B fit.py "$donor" "$setting" "$seed"
    done
  done
done
python -B forecast.py
python -B score.py
python -B sensitivity.py
python -B clinical.py /tmp/copd-cftr-registries
python -B figure.py
```
