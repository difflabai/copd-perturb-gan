# At which doses do COPD RNA signals coexist with loss of lung-cell abundance?

Dasatinib and selumetinib halved A549 abundance at both 2.5 and 10 µM. Quercetin alone improved barrier resistance in cultures from six COPD donors at 1 µM. Prioritize quercetin as the single-agent comparison when testing whether dasatinib adds a functional benefit.

All 30 of the preselected A549 24-hour RNA experiments could be matched by plate, drug and concentration to a Broad GEO signature and to the PRISM compound identifier. At 0.12 µM dasatinib, the median RNA direction was positive for both COPD reference cohorts, but the four RNA experiments disagreed. The surrounding PRISM concentrations (0.039 and 0.156 µM) left approximately 61% and 56% of vehicle abundance. These measurements give no margin of safety at the intermediate RNA dose. In the secondary screen, belinostat crossed half-abundance only at 10 µM and albendazole never crossed it on this grid. Their low primary readings at 2.5 µM from the earlier screen therefore need a same-dose repeat. [All RNA doses and measured brackets](rna_doses.csv) · [GEO signature and perturbation IDs](rna_source.csv) · [Prior primary and secondary measurements](../molecular_counterscreen/rna_comparison.csv)

In a separate experiment on differentiated human bronchial epithelium from people with COPD, 0.1 µM dasatinib plus 50 µM quercetin reduced the average relative p16 signal from 1.00 with vehicle to 0.499 (n = 5). In the three cultures used for barrier testing, resistance at 72 hours reached roughly 1.6–1.8 times baseline with the combination versus roughly 1.1–1.3 with vehicle, read from Figure 2D. The marked significance comparison is within the combination group over time. A direct between-group difference in change and each agent’s contribution remain unquantified. The reported donor table gives age and sex but leaves severity, smoking exposure and cessation unresolved for those three cultures. [Primary human study, Figure 2 and Supplementary Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC12066254/)

At the labeled oncology regimen of 100 mg once daily, mean steady-state total dasatinib peak was 82.2 ng/mL (69% coefficient of variation). Using 96% binding and molecular weight 488 gives an estimated free plasma peak of 0.0067 µM. The nominal epithelial concentration was about 15 times that estimate. Culture binding, free airway exposure and the exposure needed for quercetin remain unknown. The label includes fluid retention and pulmonary arterial hypertension. The next treatment decision is whether the combination improves barrier function beyond both individual agents at measured free concentrations, while preserving epithelial cell number, in independent COPD donors. These results provide no human evidence for improved breathing or lung repair. [Dasatinib label, sections 5 and 12.3](https://www.accessdata.fda.gov/drugsatfda_docs/label/2024/021986s028lbl.pdf) · [Exposure calculation](clinical.json)

### How much does dasatinib add to quercetin?

Quercetin alone at 1 µM for three days improved subsequent day-eight barrier resistance in cultures from six COPD donors, compared with vehicle-treated COPD cells. The bronchial basal cells came from explanted COPD lungs, and six healthy nonsmoking donors supplied reference cultures. The combination study used 50 times more nominal quercetin in a different culture system. These independent results make the single agent a credible experimental comparator. They cannot establish that either regimen is superior. [Primary human basal-cell study, Figure 1](https://doi.org/10.1186/s12931-024-02742-0)

In a pilot trial of 14 people with COPD, a smoking history of at least 10 pack-years and elevated CRP, nine were assigned oral quercetin and five placebo. Seven of nine quercetin participants and one of four evaluable placebo participants reported any reduction in COPD Assessment Test score at six months. The unadjusted difference was 52.8 percentage points (95% CI −2.7 to 78.7). This counts any decrease, including potentially trivial changes. Four current smokers received quercetin and one received placebo. The average measured quercetin level after oral treatment was about 1.0 µM, measured after enzymatic hydrolysis of conjugates. Free parent drug at the airway surface remains unknown. The bronchial-brushing analysis in the earlier report used participants from this clinical program, so it supplies no independent replication of patient benefit. [Pilot trial, Table 2 and Figure 3](https://doi.org/10.1016/j.prenap.2025.100252) · [Recalculated symptom contrast](clinical.json)

![Measured concentration series for the named compounds and the response threshold](case_curves.png)

## What can be learned from four concentrations?

Supply four alternating anchors on a seven-concentration grid. Define a crossing as two adjacent concentrations with responses at or below half of vehicle barcode abundance. Every adjacent pair includes an anchor. Starting at the lowest concentration, measure an intervening dose only when at least one of its two neighboring anchors meets the floor. Stop at the first qualifying pair. This identifies the first observed crossing exactly. A solitary low reading can still matter biologically, and a response between sampled concentrations remains unknown. [Study protocol](PROTOCOL.md) · [Exhaustive check on all 128 threshold patterns](score.py)

The four-anchor rule recovered the first measured crossing for every one of the 31 held-out compounds. It used 142 of 217 possible concentration measurements, saving 75 (34.6%) on this retrospective panel. If the question is only whether *any* crossing exists, the primary v17 forecast used 139 concentrations by choosing which informative dose to measure first. Log-dose linear interpolation used 139 under the same stopping rule. Savings count concentrations and assume comparable repeated assays. Turnaround, additional controls, wells and fixed plate costs were not measured. [Counts by policy](verification.csv) · [Every assay decision](assay_cost.csv)

### Use the rule for a new curve

Supply the four observed anchor responses as log2 relative abundance, in ascending concentration order. This example uses rounded measured values for dasatinib. The first command returns the next required concentration, 2.5 µM. The second supplies that measurement and returns the first confirmed pair. For a new compound, repeat with each requested interior reading until the tool returns a decision. The tool covers this seven-dose grid and the study’s fixed threshold. [Decision tool](next_dose.py)

```sh
python research/dose_window/next_dose.py --anchors 0.04 -0.71 -0.71 -2.07
python research/dose_window/next_dose.py --anchors 0.04 -0.71 -0.71 -2.07 --reading 2.5 -2.41
```

## Forecasts on held-out scaffolds

Training used 44 compounds. The 31 evaluation compounds came from 23 scaffolds, with 6 in the largest group. Every compound contributed three withheld observations and four observed anchors. The candidate compounds and every member of their scaffolds were reserved. Both ALZ variants used the same original formulation and produced identical predictions within this study. The primary model missed the promotion rule. Error is in log2 abundance units. [All comparisons, equal-scaffold errors and paired intervals](comparison.csv) · [Predicted and observed dose responses](scored.csv)

| Method | Mean absolute error | Missed crossings | False crossings | Correct onset among observed crossings |
| --- | ---: | ---: | ---: | ---: |
| Development median | 0.568 | 8 | 0 | 0/8 |
| Lower anchor | 0.477 | 4 | 0 | 3/8 |
| Upper anchor | 0.601 | 0 | 7 | 5/8 |
| Linear interpolation in log dose | 0.377 | 1 | 1 | 6/8 |
| Shape-preserving cubic interpolation | 0.365 | 1 | 1 | 6/8 |
| Dose-specific ridge | 0.371 | 2 | 0 | 5/8 |
| ALZ v17 primary | 0.539 | 8 | 0 | 0/8 |
| ALZ v17 challenger | 0.539 | 8 | 0 | 0/8 |

Recover the seven highest nominal concentrations from the Broad PRISM 19Q4 secondary screen for STR-verified A549. The secondary screen selected compounds using prior activity. RNA doses come from the two Broad GEO signature releases. [PRISM data](https://depmap.org/repurposing/) · [GSE92742](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE92742) · [GSE70138](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE70138)

## Reproduction

Run from the repository root with the reference CPU environment. Each variant used seeds 22 and 251 and 3,000 updates. The model conditions on the withheld dose and predicts from its two measured flanks. Baselines include a cubic interpolant using all four anchors. Replay reads model weights and checks the dose predictions before scoring. [Pinned ALZ settings](../patient_outcomes/formulation.json) · [Four fitted models and learning curves](fits/) · [Measured curves](curves.csv)

```sh
python -m pip install -r research/patient_outcomes/requirements.txt rdkit==2025.9.6 scipy==1.16.0 matplotlib==3.10.9
python research/verify_formulation.py --check-pypi
python research/dose_window/prepare.py
python research/dose_window/model.py freeze
python research/dose_window/score.py
python research/dose_window/cases.py
python research/dose_window/clinical.py
python research/dose_window/rna.py
python research/dose_window/plot.py
python research/dose_window/recover.py /tmp/prism-19q4 --out /tmp/dose-rebuild
python research/dose_window/rna_sources.py /tmp/geo-dose /tmp/prism-19q4 --out /tmp/dose-rebuild/rna_source.csv
```

To refit in a separate checkout, run `python research/dose_window/model.py fit VARIANT SEED` with each combination of `primary` and `challenger` and seeds 22 and 251.
