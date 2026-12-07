# Can admission measurements identify COPD patients needing closer follow-up?

In a prospective exacerbation cohort, **12 of 22 people with COPD** had treatment failure by day 30. Failure included further systemic steroids or antibiotics, readmission, or death after discharge. It occurred in **4/7** with admission eosinophils ≥300 cells/µL (57%, Wilson 95% CI 25% to 84%) and **8/15** below that threshold (53%, 30% to 75%). These data give little support for using the count alone to decide who receives closer follow-up. There were 104 enrollees with asthma or COPD, 83 with follow-up and 81 with complete records. [Halner et al., cohort and S1 dataset](https://doi.org/10.1371/journal.pone.0254425) · [Observed risks](observed.csv)

The 59 complete asthma records supplied all model training. The evaluation used only the 22 COPD records. A model using eosinophils and any prior-year admission forecast 48.4% failure versus 54.5% observed. Its Brier error was 0.252, compared with 0.248 for a constant asthma event rate, 0.262 for asthma rates by eosinophils alone, and 0.242 for observed asthma rates matched on both features. Fourteen of the 22 people with COPD had taken systemic steroids in the preceding week and 18 received them at the exacerbation. The blood count may already reflect treatment. Clinical allocation of steroids and antibiotics prevents interpreting these prognosis scores as treatment effects. [Model comparison](scores.csv) · [Medication exposure](steroid_exposure.csv)

An exploratory comparison used two symptoms identified by the original investigators, patient-rated breathlessness and sputum purulence at presentation. A logistic model fitted in asthma had Brier error **0.216** and ranked a COPD failure above a success in 72.5% of pairs (ties count half). Its Brier improvement over the constant asthma rate was 0.032 (paired difference −0.032, fixed-fit participant-bootstrap 95% interval −0.110 to +0.051). Feature selection in the original publication had access to both diagnoses. The small COPD cohort and that overlap leave prospective performance unresolved. [Symptom model](symptom_model.csv) · [Paired comparison](symptom_comparison.csv)

The treatment question has stronger evidence from CORTICO-COP. In 318 hospitalized patients randomized to a protocol based on repeated eosinophil counts or standard systemic steroids, median steroid exposure was **2 versus 5 days**. Thirty-day treatment failure occurred in 42/159 and 41/159 (difference 0.6 percentage points, 95% CI −9.0 to +10.3). All participants received systemic steroids on the first day. The trial supports reduced exposure under its protocol and leaves uncertainty about harms. This is a different decision from predicting failure at admission or withdrawing maintenance inhaled steroids. [CORTICO-COP randomized trial](https://pubmed.ncbi.nlm.nih.gov/31122894/)

## Reproduction

The cohort script retrieves the published supplement, verifies its SHA-256 digest and rebuilds aggregate cells. Pass `--source PATH` to verify a local copy. The symptom comparison uses NumPy. The scoring script reproduces the metrics from the saved development fits. Use the [pinned environment](../risk_readout/requirements.txt) for training. Both ALZ Unified v17 settings, seeds 22 and 251, 3,000 updates, and all four readouts are retained. Each development event is sampled eightfold, with generated odds corrected before combining seeds. [Design](PROTOCOL.md) · [Formulation](../inputs/formulation.json) · [Development counts](development.csv)

From the repository root, run the first checks for the cohort and results. The loop refits all four members and checks ParticleGAN against the latest PyPI wheel.

```sh
root=research/replication_priorities
python3 -B "$root/participant_decisions/cohort.py"
python3 -B "$root/participant_decisions/evaluate.py"
for setting in primary challenger; do
  for seed in 22 251; do
    python3 -B "$root/participant_decisions/train_profiles.py" "$setting" "$seed" --check-pypi || exit 1
  done
done
```
