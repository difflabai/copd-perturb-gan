# How does adding an inhaled corticosteroid change pneumonia and exacerbation risk?

For exacerbation-prone COPD, ETHOS compared a budesonide/glycopyrrolate/formoterol triple inhaler with dual glycopyrrolate/formoterol. In the 320 µg budesonide arm, 90/2,144 had confirmed pneumonia versus 48/2,125 with dual therapy, **1.94 more people per 100** (95% CI 0.88 to 3.02). Serious confirmed pneumonia affected 64/2,144 versus 28/2,125. At least one moderate or severe COPD exacerbation affected 1,026/2,137 versus 1,056/2,120 in the efficacy population. The adjusted time to a first exacerbation favored triple therapy (HR 0.880, 95% CI 0.807 to 0.959). Recurrent rates were 1.08 versus 1.42 per person-year. The counts, time-to-event analysis and recurrent rates answer different questions about what patients experience. [ETHOS randomized trial](https://doi.org/10.1056/NEJMoa1916046) · [Registered event counts](https://clinicaltrials.gov/study/NCT02465567?tab=results) · [FDA pneumonia adjudication, PDF page 99](https://www.accessdata.fda.gov/drugsatfda_docs/nda/2021/212122Orig1s000MultidisciplineR.pdf#page=99)

In the 160 µg arm, 75/2,124 had confirmed pneumonia, 1.27 more per 100 than with dual therapy. The two dose comparisons share a control. A descriptive direct comparison of the randomized 320 and 160 µg groups gives 0.67 more confirmed pneumonias per 100 (95% CI −0.50 to +1.84) and 0.25 more people experiencing an exacerbation (−2.75 to +3.25). These estimates leave the preferred dose uncertain. [All observed effects and denominators](effects.csv)

The 52-week IMPACT study used different inhaler ingredients. People receiving fluticasone furoate/umeclidinium/vilanterol had more radiographically confirmed pneumonia (154/4,151 versus 40/2,070) and fewer first moderate or severe exacerbations (1,959/4,151 versus 1,036/2,070) than those on umeclidinium/vilanterol. The time to the first investigator-reported pneumonia or moderate/severe exacerbation favored triple therapy, HR 0.87 (95% CI 0.81 to 0.94). For first serious pneumonia or severe exacerbation the HR was 0.83 (0.72 to 0.96). These composites directly use event timing and overlap. In an exploratory analysis counting both outcomes, the point estimate favored triple therapy when a confirmed pneumonia was weighted less than 1.61 times a person having a moderate/severe exacerbation. The conservative uncertainty interval spanned zero at all three example weights. Trial data support discussing both hazards in exacerbation-prone patients. Individual treatment choice also depends on baseline risk and how the person values these outcomes. [IMPACT benefit and risk analysis](https://pmc.ncbi.nlm.nih.gov/articles/PMC8086537/) · [Exploratory weights](weighted_burden.csv)

## External risk prediction

| Method | Source-only active risk | Active risk using the external comparator | Forecast error per 100 (95% interval) |
|---|---:|---:|---:|
| Equal risk in both arms | — | 2.26% | -1.94 (-3.68 to -0.19) |
| Source trial counts | 3.71% | 4.32% | +0.13 (-2.20 to +2.59) |
| ParticleGAN primary | 3.49% | 4.19% | -0.01 (-2.30 to +2.41) |

The primary model forecast a 4.19% confirmed pneumonia risk in the 320 µg ETHOS arm once supplied the ETHOS comparator risk. The actual risk was 4.20% and the source arm counts gave 4.32%. With the same control input, the model gives the same forecast at the lower steroid dose, where the observed risk was 3.53%. A post hoc external check in KRONOS found 12/639 with pneumonia on the 320 µg triple inhaler versus 10/625 on the dual inhaler. The model forecast 2.98% versus 1.88% observed on triple therapy. KRONOS followed people for 24 weeks and did not require a prior exacerbation. IMPACT used radiographic confirmation, while the ETHOS and KRONOS clinical endpoint committees used additional clinical criteria. The close high-dose ETHOS match provides limited evidence about transfer across treatment settings. [KRONOS randomized trial](https://doi.org/10.1016/S2213-2600(18)30327-8) · [FDA KRONOS pneumonia counts, PDF page 376](https://www.accessdata.fda.gov/drugsatfda_docs/nda/2021/212122Orig1s000MultidisciplineR.pdf#page=376)

The first forecast uses only the development trial. The second transports its odds ratio to the observed comparator risk in the external trial. The latter risk would have to be supplied independently for a new population. Error is forecast minus observed active-arm risk. Its conservative interval propagates 97.5% exact binomial intervals for the two external arm risks while holding the source prediction fixed. A separate calculation propagates source-arm sampling uncertainty while holding the supplied comparator risk fixed. These intervals quantify sampling error under their stated assumptions. Differences in clinical setting and ascertainment can add further error. [Source-effect uncertainty](source_effect.csv) · [Sensitivity to the source estimate](source_uncertainty.csv) · [Source-only scores](direct.csv) · [All anchored forecasts and scores](anchored.csv)

## Reproduction

The comparison was specified before fitting and used published evaluation trials. Both transport settings use ParticleGAN 0.16.2 with the original ALZ Unified v17 formulation. Each arm has an independent fit on source counts with eightfold sampling of events. The readout undoes the sampling odds before averaging across seeds. The first command checks the saved results offline. With the pinned training dependencies installed, the loop reproduces each member and verifies that the installed package matches the current PyPI release. [Protocol](PROTOCOL.md) · [Source counts](development.csv) · [Evaluation counts](observations.csv) · [ALZ settings](../inputs/formulation.json) · [Requirements](../risk_readout/requirements.txt)

Run `burden.py` in the same directory to reproduce the illustrative two-outcome calculation. Each example counts both events for someone who experienced both. Four simultaneous binomial bounds give a conservative 95% interval without assuming independent outcomes within a person. The weights are examples chosen for sensitivity analysis.

```sh
root=research/replication_priorities
python3 -B "$root/regimen_decisions/evaluate.py"
for setting in primary challenger; do
  for seed in 22 251; do
    python3 -B "$root/clinical_events/train_arms.py" enriched "$setting" "$seed" --data-dir "$root/regimen_decisions" --check-pypi || exit 1
  done
done
```
