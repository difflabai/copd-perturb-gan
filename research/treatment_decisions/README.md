# Exacerbation prevention, pneumonia and function in COPD

In IMPACT, symptomatic patients with COPD and an exacerbation history received a triple inhaler containing fluticasone furoate, umeclidinium and vilanterol, or dual therapy. Against the same two bronchodilators, the triple inhaler produced approximately **29 fewer people with a moderate or severe exacerbation and 30 more with investigator-reported pneumonia per 1,000** over 52 weeks. Seventy-one percent entered IMPACT on an inhaled corticosteroid. Its treatment comparison includes the effect of removing that component in some patients assigned dual bronchodilators. [Randomized IMPACT trial](https://doi.org/10.1056/NEJMoa1713901) · [Pneumonia and exacerbation analysis](https://pmc.ncbi.nlm.nih.gov/articles/PMC8086537/) · [Previous inhaled treatment](https://pmc.ncbi.nlm.nih.gov/articles/PMC7605201/)

| People with at least one event at 52 weeks | Triple inhaler | Dual bronchodilators | Difference per 1,000 (95% CI) |
| --- | ---: | ---: | ---: |
| Moderate or severe exacerbation | 1,959/4,151 | 1,036/2,070 | −28.5 (−54.9 to −2.2) |
| Investigator-reported pneumonia | 317/4,151 | 97/2,070 | +29.5 (+16.9 to +41.4) |
| Severe exacerbation | 447/4,151 | 272/2,070 | −23.7 (−41.4 to −6.7) |
| Pneumonia resulting in hospital admission, prolonged admission or death | 199/4,151 | 57/2,070 | +20.4 (+10.4 to +29.7) |

A person could appear in more than one row. The published time-to-first analysis accounts for this overlap. For a moderate/severe exacerbation or pneumonia, the triple-versus-dual hazard ratio was 0.87 (95% CI 0.81–0.94), and for severe exacerbation or serious pneumonia it was 0.83 (0.72–0.96). The model’s initiation trial set contained no triple-therapy class and it had no pneumonia outcome. Treatment history, exacerbation frequency and eosinophils are relevant to the separate decision to withdraw an established steroid. [Arm counts](arms.csv) · [Composite endpoint analysis](https://pmc.ncbi.nlm.nih.gov/articles/PMC8086537/) · [Initiation forecasts](../patient_outcomes/README.md) · [COPE, WISDOM and SUNSET withdrawal comparisons](../treatment_withdrawal/README.md)

An earlier trial of the same drug forecast five confirmation trials more accurately than ParticleGAN on average. In the rehabilitation study, conflicting group labels prevented attribution of a daily-function benefit to supervised care. Independent randomized trials support structured home rehabilitation as a practical option. The combined evidence addresses exacerbations and function. Evidence of lung repair would require recovery from documented structural or functional damage. [Drug-program replication](../trial_replication/README.md) · [Rehabilitation allocation and independent trials](../participant_outcomes/README.md)

The model ranked a nasal budesonide listing, while clinical exacerbation trials evaluated lung-delivered combinations. None of the three reviewed catalog candidates had a matched smoke-exposed airway-organoid measurement. For the next retest, use direct epithelial function at a tolerated lung exposure and retain an evidence-based comparator. [Product and route audit](../candidate_translation/README.md) · [Functional forecasts and measured outcomes](../functional_transfer/README.md)

## Oral steroids by eosinophil count during an exacerbation

The blood-eosinophil strategy reduced steroid prescribing in STARR2. ParticleGAN trained on an earlier trial predicted almost no difference in treatment failure for low-eosinophil episodes. [Subgroup forecasts and independent trial outcomes](../subgroup_transfer/README.md)

## How the comparisons can be checked

Each risk difference is the active-arm event proportion minus the comparator-arm proportion, scaled to 1,000 people. The intervals use Newcombe’s independent-arm score method. They are marginal, unadjusted estimates. The source trials also report covariate-adjusted or time-to-event results. One row counts people with the stated outcome during the trial horizon. [Inputs and primary sources](arms.csv) · [Calculated differences](effects.csv) · [Calculation](effects.py)

All six study attempts use ParticleGAN 0.16.2 and the ALZ Unified v17 formulation. From the repository root, the following commands install the pinned research dependencies and replay the models, simple baselines and clinical comparisons.

```sh
python -m pip install -r research/participant_outcomes/requirements.txt
python -B research/replay_treatment.py
```

The replay uses a temporary copy, regenerates the archived result tables and checks them byte for byte. On first use it downloads the public participant dataset and verifies its SHA-256. Set `PARTICIPANT_SOURCE_CACHE` to reuse a local copy. Checkpoints and model draws are technical replicates. [ALZ formulation](../patient_outcomes/formulation.json) · [Research report and next experiment](../../RESEARCH.md)
