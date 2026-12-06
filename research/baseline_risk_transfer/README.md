# Does early noninvasive ventilation reduce deaths during an acute COPD admission?

During an acute COPD admission with respiratory acidosis, hospital mortality was 12/118 with noninvasive ventilation plus usual treatment and 24/118 with usual treatment alone in the ward trial. That is 10.2 fewer deaths per 100 (unadjusted 95% CI 0.9 to 19.4).

## What changes the treatment decision?

In the earlier intensive-care trial, Brochard and colleagues randomized 85 selected patients admitted for an acute COPD exacerbation. In-hospital deaths were 4/43 with noninvasive ventilation (NIV) plus standard treatment and 12/42 with standard treatment alone. Eleven versus 31 underwent intubation, and seven versus 20 had at least one complication. The trial excluded patients requiring immediate intubation. [Brochard randomized trial](https://pubmed.ncbi.nlm.nih.gov/7651472/) · [Eligibility and complications](https://www.nejm.org/doi/abs/10.1056/NEJM199509283331301)

Plant and colleagues randomized 236 people with mild-to-moderate respiratory acidosis on respiratory wards at 14 UK hospitals. Beyond the difference in deaths, 18/118 versus 32/118 met prespecified criteria for intubation. These counts measure protocol-defined failure and do not establish that all 50 underwent intubation. The mortality point estimate corresponds to about one fewer hospital death per ten patients in this setting. In follow-up of the same participants, median survival was 16.8 versus 13.4 months (P=0.12). Longer-term survival and recovery of lung function remain separate questions. Neither arm-level report used here supports a treatment-effect estimate by individual smoking exposure or cessation. [Plant ward trial](https://pubmed.ncbi.nlm.nih.gov/10859037/) · [Follow-up of the same trial](https://pubmed.ncbi.nlm.nih.gov/11514692/) · [Absolute effects](clinical.csv)

The actionable setting is acute hypercapnic respiratory failure with acidosis during a COPD exacerbation. The ERS/ATS guideline recommends bilevel NIV in this population, with close monitoring and rapid access to invasive ventilation if the patient fails to improve. These trials studied assisted breathing during hospitalization. They supply no estimate of the benefit of routine home ventilation in stable COPD. [ERS/ATS clinical practice guideline](https://www.thoracic.org/statements/resources/cc/niv-guidelines.pdf)

## What could the earlier trial predict?

ParticleGAN predicted 11.8 deaths among 118 people, compared with 12 observed. It assigned the highest probability to the observed count. Carrying forward the earlier treated risk predicted 12.1 and had a slightly smaller individual Brier loss. The model predicted 17.8 deaths when the later control rate was withheld. One accurate count forecast offers little evidence about which individuals benefit.

The earlier trial’s two arm counts and the later trial’s control count were available at forecast time. Only the later treated count was held out of the calculation. The alternative forecast omitted the later control count. Both sets of forecasts were committed before scoring. All results were publicly available when the studies were chosen. [Trial inputs](design.json) · [Frozen count distributions](https://github.com/difflabai/copd-perturb-gan/commit/6fac2768b560a74587b73a16727b2e357935bd2e) · [Protocol](PROTOCOL.md)

| Forecast with later control available | Expected treated count | 95% predictive count range | Count log loss | Individual Brier loss |
| --- | ---: | ---: | ---: | ---: |
| Earlier treated risk | 12.1 | 2–26 | 2.778 | 0.091353 |
| Transfer risk difference | 5.3 | 0–24 | 3.798 | 0.094548 |
| Transfer risk ratio | 9.1 | 1–23 | 3.072 | 0.091969 |
| Later control risk alone | 24.3 | 13–37 | 4.859 | 0.102207 |
| Transfer log odds ratio | 8.6 | 1–23 | 3.191 | 0.092190 |
| Half earlier log odds ratio | 14.2 | 5–27 | 2.652 | 0.091701 |
| Linear regression | 12.9 | 5–22 | 2.362 | 0.091417 |
| Observed-data kernel | 12.5 | 4–24 | 2.590 | 0.091371 |
| ParticleGAN primary | 11.8 | 5–21 | 2.337 | 0.091355 |
| ParticleGAN challenger | 11.8 | 5–21 | 2.337 | 0.091355 |

The count log loss is the negative log probability of the exact observed count. The Brier loss scores the mean event probability for each participant. Lower values are better. The model trained on eight prior drug programs in the other two disease areas and reused four ALZ Unified v17 checkpoints on ParticleGAN 0.16.2. Both settings gave the same projections to recorded precision. The source’s standardized log odds ratio was within the training range. Across simulated source effects, 81.6% were inside. People in the new trial supplied no training examples. [Training cohorts and recipe](../vitamin_d_transfer/PROTOCOL.md) · [Support check](support.json) · [Results with and without the later control](scores.csv)

The predictive ranges allow for sampling in the three known arms and binomial variation among the later treated participants. They omit differences in treatment effect between settings beyond those represented by each rule. For an illustrative five-per-100 absolute benefit, ParticleGAN assigned 100.0% probability, conditional on its assumptions. That number can be overconfident. The separate clinical intervals use the actual randomized groups. [Model-based threshold probabilities](forecasts.csv) · [Thresholds against the observed contrast](thresholds.csv)

The original integration used 2,048 Sobol points. After the hip-fracture tail miss, we independently integrated the same predictions with increasing orders of Gauss–Jacobi quadrature in all three projects. At 64 nodes per arm, the primary count log loss was 2.338, compared with the frozen approximation of 2.337. The model comparison on the two prespecified scores gave the same decision. [Numerical sensitivity](quadrature.csv) · [Advancement result](decision.json)

## Reproduce

From the repository root, run the following commands with the pinned dependencies. Both forecast commands run without the later treated results. The later evaluation and quadrature sensitivity use the observed count.

```sh
python -m pip install -r research/participant_outcomes/requirements.txt
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B research/baseline_risk_transfer/forecast.py
python -B research/baseline_risk_transfer/without_local.py
python -B research/baseline_risk_transfer/evaluate.py
python -B research/baseline_risk_transfer/quadrature.py
python -B research/verify_formulation.py --check-pypi
```
