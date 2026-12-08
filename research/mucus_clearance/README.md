# Which COPD donors should receive a mucus-transport assay?

**Keep donors above and below the untreated CFTR-current cutoff.** Restricting the experiment to people below half the healthy reference current would have excluded all three donors whose cells responded to at least one drug by ≥1 µA/cm². The independent mucus experiment gave a second decision. Ivacaftor is a useful positive comparator for bead movement in cultures. The tested oral regimen showed no clear benefit for lung clearance or respiratory symptoms in people with COPD and chronic bronchitis. [Donor outcomes](donor_outcomes.csv) · [Independent culture experiment](https://doi.org/10.1371/journal.pone.0039809) · [Randomized trial](https://pmc.ncbi.nlm.nih.gov/articles/PMC12091003/)

![Untreated current in seven COPD donors alongside predictions and independent measurements of ivacaftor's effect on mucus bead speed](donors_transport.png)

Shading marks eligibility at 8.275 µA/cm². Labels give the largest measured drug gain over vehicle, or indicate an untested donor. Filled circles mark gains ≥1. On the right, the line spans the effects compatible with reweighting visible endpoint clusters. It describes figure-reading uncertainty. [Measurements](external_donors.csv) · [Transport endpoints](transport_endpoints.csv)

## Which responses would the cutoff miss?

The source study measured stimulated chloride current in bronchial cultures from seven people with GOLD II–III COPD, with 15–112 pack-years of smoking. Four had matched drug and vehicle measurements. The cutoff invited D1, D2, D3 and D6. The first three had no drug assays. D6 gained at most 0.57 µA/cm². The excluded donors gained 1.86, 4.54 and 12.03 with their best drug. Even if all three untested donors respond, the cutoff captures at most 3 of 6 responders. For ivacaftor alone it captures 0 of 2 known responders, or at most 3 of 5 after accounting for missing outcomes. Raising the cutoff to 75% still misses D7, the largest observed response. The original assay used younger nonsmoking controls and acute 5 µM apical drug exposure. Individual cessation durations were unavailable. [All cutoffs and response thresholds](gates.csv) · [Original bronchial study](https://doi.org/10.3390/ijms27198803)

In an independent lab, the same absolute cutoff invited 2 of 7 COPD donors. Half of that lab’s nonsmoker average invited 3 of 7. ParticleGAN forecast 57% eligible. Its predicted mean current was 6.97 µA/cm² against 23.83 measured. Scaling by the ratio of healthy means increased the prediction to 10.45. Using the eight local nonsmokers directly gave 24.82. The respective distribution errors (Wasserstein distance, µA/cm²) were 16.86, 13.38 and 6.70. The labs measured related currents using different protocols, stimulation in the source and inhibition after stimulation in the target. Published identifiers do not link these seven baseline measurements to the drug assays. [Baseline scores](external_baseline_scores.csv) · [Independent study and supplement](https://doi.org/10.6084/m9.figshare.28090886.v1)

## How much did inference add?

We trained separate distributions for untreated current (seven donors), ivacaftor current gain (four) and ivacaftor bead-speed gain (five). We used ParticleGAN 0.16.2, the current PyPI wheel at training, and the ALZ `unified_v17` formulation. Two settings and two seeds per outcome gave 12 fits with 3,000 updates each. We archived forecasts before digitizing the external outcomes. The positive transport abstract and the external current figure were known when choosing this retrospective comparison. [Frozen design](PROTOCOL.md) · [Forecast archive](https://github.com/difflabai/copd-perturb-gan/commit/ec73b66) · [ALZ settings](../replication_priorities/inputs/formulation.json)

| Independent ivacaftor outcome | ParticleGAN | Source donor mean | Measured |
| --- | ---: | ---: | ---: |
| Smoker explant current gain, µA/cm² | 1.91 | 1.82 | 6.8 |
| Nonsmoker explant current gain, µA/cm² | 1.91 | 1.82 | 9.9 |
| Smoke-exposed culture bead-speed gain at 24 h, µm/s | 2.45 | 2.54 | ≈2.36 |

Both current predictions considerably underestimated the explant response to 10 µM ivacaftor. For mucus movement, ParticleGAN improved the point error by about 0.09 µm/s over the source mean. The source used 1 µM apically in five nonsmokers’ cultures. The external experiment used 10 µM basolaterally. We equally weighted the three visible 24-hour marker clusters in each arm. Overlap and missing donor identifiers prevent a donor-level accuracy claim. Possible reweightings fall within 1.23–3.09 µm/s. Both predictions fall inside. A fresh sampling seed gave 2.42 µm/s with the final primary models. [Score every checkpoint](external_function_scores.csv) · [Fresh inference from saved weights](inference_replay.csv) · [Five source donors](https://doi.org/10.1186/s12931-024-02889-w) · [External explant and transport assays, Figures 4–5](https://doi.org/10.1371/journal.pone.0039809)

## What reaches the next experiment?

In another COPD culture experiment, a simple prediction from telmisartan’s own CFTR current estimated that it would prevent 68% of smoke-induced thickening. The measured fraction was 65%. Transferring the effect from nesolicaftor predicted 58%. Telmisartan shortened the fluorescence-recovery half-time from 51.05 to 36.64 seconds, versus 28.93 in air. The viscosity result used four donor lungs, four fields in one culture per lung and condition. The current panel used three lungs. Each drug was applied basolaterally for 24 hours **before** smoke exposure. This single group-level comparison supports testing prevention under these conditions. Repair after established injury and donor-specific prediction remain open. [Source tables and captions](https://doi.org/10.1152/ajplung.00258.2024) · [Observed currents, ciliary beating and viscosity](mucus_assays.csv) · [Frozen cross-drug scores](viscosity_scores.csv)

The nominal 1 µM telmisartan culture exposure exceeds the 0.35 µM mean total plasma peak after a single fasted 80 mg reference dose in 68 healthy men. With >99.5% plasma protein binding, estimated free plasma at that mean peak is <0.0018 µM. Medium binding and free airway exposure were unmeasured. The next informative drug comparison would measure mucus movement and viability across the baseline-current range, including at measured free exposures and after a documented smoke-induced deficit. [EMA pharmacokinetic data, p. 9](https://www.ema.europa.eu/en/documents/assessment-report/tolura-epar-public-assessment-report_en.pdf#page=9) · [Telmisartan label](https://dailymed.nlm.nih.gov/dailymed/lookup.cfm?setid=3bb7bc69-7752-4c16-9c60-e61eb5355a4d)

The 12-week COPD trial randomized 30 people to ivacaftor and 10 to placebo. The investigators reported no significant clearance improvement in 18 people with paired scans. On the registry’s scale, subtracting the two arm-level changes gives +3.8 percentage points. The registry omits visit-specific sample counts and paired-change spreads, so that arithmetic cannot establish a patient-level treatment effect. Published symptom changes in 27 treated and 10 placebo participants gave drug-minus-placebo differences of +0.7 BCSS points (approximate 95% CI −1.21 to +2.61) and +0.3 CAT points (−4.64 to +5.24). Lower scores favor treatment. Adverse events occurred in 19/29 versus 6/10 assessed. Mean peak total ivacaftor in plasma was 695 ng/mL, about 1.77 µM. [Randomized trial](https://pmc.ncbi.nlm.nih.gov/articles/PMC12091003/) · [Registry](https://clinicaltrials.gov/study/NCT03085485) · [Calculations](clinical_outcomes.csv)

## Reproduce the inference and scoring

From this directory, use the project Python environment with ParticleGAN 0.16.2. Set `cache` to a directory for the hash-verified public sources. Commands without `--write` compare regenerated tables or weights with the archive. `infer.py` loads all 12 final models, reproduces their saved draws and samples them again with a different seed. A full training replay also compares every saved weight and all three checkpoints.

```sh
cache=/tmp/copd-mucus-clearance-sources
python -B infer.py
python -B forecast.py
python -B gates.py
python -B figures.py "$cache"
python -B score.py "$cache"
python -B viscosity.py "$cache" --source-only
python -B viscosity.py "$cache"
python -B clinical.py "$cache"
python -B verify.py
python -B fit.py --jobs 4
```
