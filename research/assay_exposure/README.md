# Which airway result merits a COPD retest?

Prioritize an exposure-matched, post-smoke test of telmisartan in primary COPD airway cells. Keep ivacaftor as a mechanistic comparator. Ivacaftor had an encouraging result in smoke-exposed cultures, but a randomized trial in people with chronic bronchitis found no benefit at the studied oral regimen. Telmisartan has direct evidence from COPD donor cells, with the drug given before smoke exposure. The decision concerns an experiment. Clinical efficacy and repair of established damage remain open. [Original screen](../../results/expanded/screen_ranks.csv) · [Rank and exposure calculations](case.json)

### Ivacaftor

Ivacaftor ranked 33rd of 355 entries and failed the RNA direction criterion. At 10 µM basolateral ivacaftor, mucus transport in smoke-exposed primary human bronchial epithelium rose from 0.27 to 2.70 µm/s. A separate study tested 5 µM apical ivacaftor in cultures from four selected COPD donors. Three had reported current increases of 0.87–4.54 µA/cm² versus vehicle. The authors found no statistically significant improvement. Seven COPD donors were characterized in that study, and only four contributed to the potentiator comparison. [Smoke experiment, Figure 5](https://doi.org/10.1371/journal.pone.0039809) · [COPD donor experiment, Figure 3](https://doi.org/10.3390/ijms27198803)

The 12-week clinical trial randomized 30 patients with COPD and chronic bronchitis to oral ivacaftor and ten to placebo. Mean systemic peak concentration was 695.4 ng/mL, or 1.77 µM. The earlier culture exposure was 5.64 times that total peak. Local free epithelial exposure was unmeasured. Whole-lung clearance did not improve. Day-84 COPD Assessment Test changes were −0.7 and −1.0 in 27 and ten evaluable patients, respectively. Diarrhea was the most common adverse event with ivacaftor. These findings weigh against advancing this oral regimen for unselected chronic bronchitis. [Randomized trial and pharmacokinetics](https://doi.org/10.1164/rccm.202407-1302OC) · [Molecular weight](https://www.accessdata.fda.gov/drugsatfda_docs/label/2026/203188s044lbl.pdf)

### Telmisartan

Telmisartan emerged during review of the human airway evidence, after the ivacaftor analysis was specified. It ranked fourth in the original catalog and missed the RNA direction criterion. Primary COPD bronchial cells were pretreated with 1 µM telmisartan for 24 hours. Four hours after smoke exposure, treatment improved CFTR conductance (three donors), BK conductance (six) and a fluorescence measure of mucus viscosity (four). Different outcomes used potentially overlapping donors. A human pharmacokinetic study in the product monograph reports a mean total plasma peak of 245 ng/mL after a single 80 mg tablet, about 0.48 µM. The nominal culture exposure was about 2.1 times that peak. At the label’s greater than 99.5% plasma binding, that mean peak implies less than 2.4 nM unbound in plasma. This provides a low-exposure anchor for a dose series. Free concentration at the airway epithelium still needs measurement. [COPD donor study, Figure 7](https://pmc.ncbi.nlm.nih.gov/articles/PMC12188546/) · [Single-dose pharmacokinetics, Table 4](https://pdf.hres.ca/dpd_pm/00071588.PDF) · [Product information](https://www.accessdata.fda.gov/drugsatfda_docs/label/2022/020850s045lbl.pdf)

A two-week before-and-after study in 15 men with obstructive lung disease and hypertension reported spirometric improvement. It lacks a concurrent control for estimating the pulmonary treatment effect. The next informative comparison would start treatment after documenting a mucus-transport deficit, measure free medium and epithelial drug concentrations, and assess mucus transport, hydration and viability per donor against vehicle. A response confined to pretreatment would support prevention of an acute smoke effect. [Clinical study](https://pubmed.ncbi.nlm.nih.gov/16117430/)

### What the organoid model can decide

When each of the original five reserved compounds was held out of error calibration in turn, Unified v17 correctly put all five below the +25 percentage-point alveolar organoid threshold. On a separate four-compound cAMP panel, an interval calibrated on those original five deferred all four. Ridge put three below threshold and deferred one. None of the four met the threshold. The v17 radius at nominal 80% coverage was 21.10 percentage points. The human results above measure mucus movement and ion transport. Neither supplies the paired smoke-exposed mouse airway organoid count required to predict an alveolar count for these candidates. [Decisions by compound](decisions.csv) · [All methods](validation.csv) · [Interval radii](radii.csv)

## Reproduce the comparison

The original functional forecasts used ParticleGAN 0.16.2 and the ALZ Unified v17 formulation, with two configurations and two seeds. This analysis reuses those frozen fits and keeps the same assay cutoffs. All doses of a compound contribute one calibration score, its largest absolute error. The reserved panel is small and chemically selected. At nominal 90% coverage the finite-sample rank exceeds the number of available compounds, giving an unbounded interval. Nine exchangeable calibration compounds would be the minimum for a finite 90% interval by this rule. A larger sample alone cannot resolve differences between assays or establish coverage in another population. [Analysis protocol](PROTOCOL.md) · [ALZ formulation](../patient_outcomes/formulation.json) · [Conformal method](https://arxiv.org/abs/1604.04173)

From the repository root, the following commands regenerate model forecasts from the original weights, check decisions, and calculate the exposure comparisons. The project-wide replay also checks these outputs against their recorded hashes. [Numeric source values](measurements.json) · [Replay](../replay_treatment.py)

```sh
python -m pip install -r research/patient_outcomes/requirements.txt
python research/verify_formulation.py --check-pypi
python research/functional_transfer/reproduce.py
python research/assay_exposure/calibrate.py
python research/assay_exposure/exposure.py
```
