# Who gained function and time alive after lung-volume-reduction surgery?

Among NETT participants with upper-lobe-predominant emphysema and low blood flow to the upper lung zones, the timing of benefit depended on exercise capacity. **Lower-exercise patients assigned surgery averaged 14.4 additional months alive over seven years. Higher-exercise patients averaged 1.8 additional months over seven years, with substantial uncertainty.** In the latter group the surgery arm initially lost survival time, recovered that loss at about 5.4 years, and had more three-year respiratory quality-of-life responders than medical management. Higher perfusion also allowed a functional response. [Chandra et al., Figures 1–3](https://doi.org/10.1164/rccm.201001-0043OC) · [Retrospective protocol](PROTOCOL.md)

## The population and decision

The perfusion analysis included 1,045 of 1,218 randomized NETT participants after excluding high-risk patients and those without complete scans. The figures here cover 688 with visually upper-lobe-predominant emphysema. Low upper-zone perfusion meant less than 20% of total blood flow distributed to the two upper zones. Lower exercise meant a postrehabilitation maximal workload of at most 25 W for women or 40 W for men. The perfusion cutoff was the cohort median. Treatment assignment was randomized, and the perfusion groups and decision comparisons are retrospective. Surgery reduces hyperinflation by removing diseased lung tissue. The trial endpoints are survival and function. [Perfusion study](https://pmc.ncbi.nlm.nih.gov/articles/PMC2970864/) · [Original randomized trial and high-risk exclusions](https://doi.org/10.1056/NEJMoa030287)

![Time gained after surgery and three-year quality-of-life response by perfusion](perfusion.png)

## Survival over different horizons

The table integrates the published curves for death from any cause. A positive entry gives the average additional months alive per person assigned surgery, counting **only** time between randomization and the stated horizon. Years of expected lifetime beyond follow-up are unknown. [Extracted steps](mortality_steps.csv) · [Horizon-specific survival and time alive](survival.json)

| Baseline exercise | Upper-zone perfusion | People | Through 1 year | Through 3 years | Through 5 years | Through 7 years | Approx. interval at 7 years, months |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Lower | Low | 202 | +0.46 | +3.98 | +9.26 | +14.40 | +6.5 to +22.3 |
| Lower | Higher | 82 | −0.19 | +2.23 | +4.92 | +6.24 | −7.4 to +19.9 |
| Higher | Low | 278 | −0.38 | −0.99 | −0.22 | +1.81 | −4.2 to +7.8 |
| Higher | Higher | 126 | −0.20 | +0.04 | −0.35 | −1.54 | −11.6 to +8.5 |

In the higher-exercise, low-perfusion group, survival at 1 year was about 4.3 percentage points lower with surgery. At 5 years it was 5.7 points higher. By that time the early losses still outweighed the later gains in accumulated time alive. The last crossing into a sustained pointwise survival advantage through year 7 was around year 3.3. Accumulated time turned positive at 5.4 years. Sampling variability makes both timing estimates uncertain. The authors’ test for a treatment-by-perfusion interaction across upper-lobe patients gave p = 0.23 at 5 years and p = 0.01 at 7 years. [Original survival analysis](https://pmc.ncbi.nlm.nih.gov/articles/PMC2970864/) · [Graph integration](survival.py)

**The risk table has an internal discrepancy.** At year 4 the lower-exercise pooled panel lists 81 surgery and 98 medical patients at risk. The perfusion-specific rows sum to 99 and 82 respectively. Even in the higher-exercise panels the year-4 sums exceed each pooled row by one. The arm assignments here follow the curve labels and stroke colors. At year 4 the pooled mortality curves agree with the weighted split curves to within 0.1 of a person in all four arm-by-exercise combinations. The pooled risk-table rows do not enter the intervals. [Transcribed risk rows and discrepancies](survival_uncertainty.json)

The approximate intervals use the wider normal interval from a grouped Greenwood calculation. At each jump we bracket the unknown risk set between neighboring published two-year counts, allowing one person of slack in either direction. This is a sensitivity analysis for incomplete risk-set information. Exact participant-level intervals and individual survival predictions require the underlying event and censoring records. A uniform half-percentage-point vertical displacement of each arm in opposite directions would change the seven-year area difference by at most 0.84 months. Independent numerical integration and checks against the rendered curves verify the extraction. [Variance calculation](uncertainty.py) · [Verification](verify.py)

## Three-year quality of life and the model test

The functional endpoint was an improvement of at least eight points on the St George’s Respiratory Questionnaire (SGRQ). Within the eligible follow-up group, deaths and missing assessments counted as failure. Fewer participants had enough calendar follow-up to enter year 3. For example, 243 of the 404 higher-exercise participants were eligible. The observed responder rates therefore describe a different follow-up set from the survival curves. Each displayed arm bar in the primary comparison supported a unique integer count within ±0.5 percentage points. [Figure-derived functional rates at all visits](functional.csv)

| Exercise stratum | Perfusion | Surgery responders | Medical responders | Extra responders per 100 (95% CI where held out) |
| --- | --- | ---: | ---: | ---: |
| Lower, training | Low | 19/54 | 7/66 | +24.6 |
| Lower, training | Higher | 7/27 | 3/25 | +13.9 |
| Higher, held out | Low | 27/78 | 11/90 | +22.4 (+9.7 to +34.6) |
| Higher, held out | Higher | 7/32 | 2/43 | +17.2 (+1.9 to +34.4) |

The difference in the two held-out treatment effects was +5.2 points (approximate 95% interval −16.2 to +24.8). Higher perfusion alone would exclude some candidates who could gain respiratory quality of life. The trial does not establish how to select an individual responder. [Counts, Wilson-based difference intervals and decisions](scores.json)

Four ParticleGAN fits learned only from the lower-exercise participants, using ParticleGAN 0.16.2 and the ALZ Unified v17 settings. The final primary readout gave the same 18.5% probability in all four held-out arms. The source arm rates missed the two surgical benefits by only 2.2 and 3.3 percentage points. Brier loss was 0.15607 for the primary, 0.15601 for the challenger, 0.14402 for the empirical source rates, 0.14508 for source rates pooled over perfusion, and 0.14434 for shrinkage halfway toward those pooled rates. With source and target figure rates perturbed by ±0.5 points, the primary remained worse by 0.0107–0.0133 on Brier loss at all 256 corners. Neither advancement criterion was met. The observed model forecasts were the same at 750, 1,500 and 3,000 updates within each variant after averaging the seeds. [Weights and draws](weights/) · [Shared ALZ formulation](../replication_priorities/inputs/formulation.json)

At a minimum of ten extra three-year responders per 100 surgeries, ParticleGAN offered surgery to nobody. The simple source rates supported surgery in both higher-exercise groups. Using the published perfusion mix of all 404 higher-exercise candidates gave an estimated 20.8 additional responders per 100 candidates under that policy. At a twenty-point minimum, the simple rule selected the low-perfusion group, or 69 of every 100 candidates. Its estimated net value was +1.65 per 100 after subtracting that illustrative treatment burden, versus +0.78 for offering surgery to all. These are threshold sensitivities. Operative death, recovery time and patient preferences remain separate decisions. [All thresholds and forecasts](scores.json)

Across the 688 upper-lobe participants, choosing surgery on lower exercise alone selected 41 per 100, with estimated gains of 8.9 three-year responders per 100 candidates and 5.0 months alive per candidate through seven years. Choosing by low perfusion alone selected 70 per 100, with 16.3 additional responders and 5.0 additional months through seven years. This comparison applies each group’s eligible responder estimate to its randomized subgroup size. It includes the training group. Joint patient-level survival and quality of life are unavailable from these margins. [Policy estimates across six selection rules](scores.json)

## Independent clinical evidence

In a Swedish randomized trial of 106 people, surgery plus training produced a 14.7-point greater one-year mean SGRQ improvement among assessed patients than training alone (95% CI 9.8–19.7). Six of 53 assigned surgery died in hospital, with one further death during follow-up and two deaths among 53 controls. In a UK randomized trial of 48 people, median six-month shuttle walking distance changed by +50 m with surgery and −20 m with medical treatment. Five of 19 surgical survivors experienced no benefit. Neither report establishes a randomized treatment-by-perfusion interaction at the NETT threshold. [Swedish trial](https://pubmed.ncbi.nlm.nih.gov/16304304/) · [UK trial](https://pubmed.ncbi.nlm.nih.gov/10911005/)

In a separate 103-person surgical cohort, preoperative upper-lobe predominance on scintigraphy correlated with improved airflow among 96 survivors (r = 0.38). The seven people who died had less maximally perfused lung preoperatively, 25% versus 34% in survivors. That measure differs from the fraction of total blood flow in the upper zones. The UK registry subsequently recorded 11 deaths within 90 days of surgery and three after endobronchial valves. Its Table 3 reports 11 as 5.5%, although the table header lists 118 surgeries. The registry had no medical comparison group. A decisive replication would ascertain pretreatment upper-zone perfusion, early mortality, patient-reported respiratory function and several years of survival in an independent randomized surgical comparison. [Independent scintigraphy cohort](https://pubmed.ncbi.nlm.nih.gov/9314992/) · [UK registry, Table 3](https://doi.org/10.1136/bmjresp-2023-002092)

## Reproduce

Use Python 3.11, ParticleGAN 0.16.2, PyTorch 2.14.1, NumPy 1.26.4, SciPy, Matplotlib, Pillow, PyMuPDF 2.2 and Poppler. Starting from this directory, download the original article PDF. The functional extractor checks its SHA-256. The archived protocol and fitted source draws precede target scoring in Git.

```bash
curl -fsSL 'https://europepmc.org/api/getPdf?pmcid=PMC2970864' -o /tmp/chandra-nett.pdf
python functional.py /tmp/chandra-nett.pdf
python survival.py /tmp/chandra-nett.pdf
python uncertainty.py
for variant in primary challenger; do
  for seed in 22 251; do
    python fit.py "$variant" "$seed"
  done
done
python score.py
python verify.py /tmp/chandra-nett.pdf --external
python figure.py
```
