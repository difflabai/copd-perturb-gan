# Smoking-related COPD treatment research

In a randomized nicotinamide riboside trial, nasal CXCL8 expression in 32 patients with paired brushes showed an estimated 45% reduction relative to placebo after six weeks (95% CI 75% lower to 19% higher). ParticleGAN predicted an increase and selected the same 18 people as ordinary ridge. Carrying baseline expression forward gave the smallest prediction error. The trial measured lower sputum IL-8, with uncertain effects on lung function and symptoms. [Frozen forecasts and randomized airway measurements](https://github.com/difflabai/copd-perturb-gan/tree/research/nicotinamide-airway-v17/research/nicotinamide_airway)

Thirteen of 49 COPD patients gained at least three chair rises from practice on only one of two randomized follow-up tests. Three of those 13 used identical seat heights both days. In 23 held patients, ParticleGAN and ordinary regression chose exactly the same setups and matched the 46 cm chair on average. A separate randomized trial of home strength training after rehabilitation found 2.6 more rises at one year, with uncertain improvement in breathlessness. [Frozen individual choices, test repeatability and randomized training](https://github.com/difflabai/copd-perturb-gan/tree/research/chair-transfer-v17/research/chair_transfer)

Across two randomized COPD inhaler trials, fluticasone furoate/vilanterol 100/25 versus vilanterol alone produced seven fewer people with a recorded flare-up and about two more with serious pneumonia per 100 treated. Increasing the steroid dose to 200 µg gave opposite flare-up results across trials. ParticleGAN predicted the wrong direction for the standard dose in the held trial. [Randomized dose comparisons and frozen replication](https://github.com/difflabai/copd-perturb-gan/blob/research/fluticasone-dose-replication-v17/research/fluticasone_dose/README.md)

Among 100 held-out Danish patients on long-term oxygen, ParticleGAN and logistic regression agreed on 29 of 30 home high-flow device offers. The model showed no advantage over prioritizing previous admissions. An unexplained pattern in control hospital counts changes the apparent treatment benefit under an alternative reading of the data. Two randomized trials support fewer flare-ups with high flow. [Frozen device offers, admission audit and independent trial](https://github.com/difflabai/copd-perturb-gan/tree/research/home-high-flow-v17/research/home_high_flow)

After discharge for a COPD exacerbation, 20/26 patients assigned ambroxol and 9/26 assigned acetylcysteine reported no daytime or nighttime cough at day 15. Starting cough and background inhalers differed. In 26 later patients, half of each arm improved in both cough and COPD health status. Frozen ParticleGAN choices showed no advantage over a fixed drug choice. [Randomized drug comparison, cough relief and held-out choices](research/mucolytic_choice/README.md)

At a held-out Japanese hospital, ParticleGAN identified 86 of 316 patients who lacked documented stability by day three after admission for COPD exacerbation with pneumonia, using 133 review slots. A four-item severity score identified about 87. Among patients still in hospital after day three, 26/309 without documented stability subsequently died, compared with 1/217 who had stabilized. Wheeze did not establish whom to treat with systemic steroids. [Admission forecasts, day-three outcomes and steroid comparisons](research/pneumonic_steroids/README.md)

In a test on 11 held-out people with COPD, ParticleGAN assigned everyone a 100% probability of gaining an eight-minute cycling interval when a handheld ventilator was used during breaks. Five trajectories in the study figure reached that mark. The model could not prioritize four supervised trial slots. In separate walking trials, mean distance with the handheld device increased by 14.5 m among people new to ventilation and fell by 33.1 m among people already using long-term ventilation. [Frozen patient predictions, source discrepancies and measured activity](research/portable_niv/README.md)

Luteolin slowed wound closure at 50 µM in a human bronchial cell line. At six hours about 92% of the original wound remained versus 62% in control. ParticleGAN detected the delay, but its average error against manual traces was 42 percentage points, compared with 23 for a texture threshold. Drop 50 µM as a candidate exposure for speeding closure. The 1 and 5 µM growth findings still lack a direct closure test. [Airway microscopy, frozen estimates and functional outcomes](research/luteolin_airway/README.md)

Among 160 matched compounds, the alveolar and airway-growth ParticleGANs missed the only growth hit in an emphysema donor’s bronchial cells. Across the full 1,277-entry library, all five compounds picked from the first donor’s measurements repeated in the second. Two increased growth after repurchase and one increased bronchosphere size. Luteolin met growth, colony and organoid readouts in the larger library and supplies a control for airway growth. [Frozen compound rankings, growth and differentiated airway function](research/basal_growth/README.md)

In a randomized six-week home rehabilitation study, ParticleGAN and the training averages chose the same program code for all 30 held patients. Fourteen of 15 assigned to that group finished daily tasks faster, compared with none of 15 in the other group. The published sources leave the program coding unresolved. In the separately labeled iTrain trial, 17/32 rated patients reported favorable change with supervised training versus 8/33 with independent training at six months. [Held treatment choices and the independent randomized comparison](research/supervised_home_rehab/README.md)

After 16 people with advanced COPD switched home ventilation mode, 13 walked at least 30 m farther and three of those also had a rise of at least 5 mmHg in morning capillary CO₂. ParticleGAN assigned a probability of one to combined success for all six who missed that endpoint. The findings support measuring both outcomes in a controlled comparison. [Held-out forecasts and paired measurements](research/ventilation_mode/README.md)

Among 111 smoking-exposed adults with baseline airflow obstruction, 45 crossed the 0.70 FEV₁/FVC threshold after albuterol. In 12, that crossing required a smaller recorded FVC, including six whose FEV₁ did not rise. The same pattern appeared in both earlier survey waves. In 37 confirmatory tests, a simple baseline volume-gap rule reached 30 crossings and ParticleGAN reached 26.5 after sharing ties. [Frozen individual forecasts, paired maneuvers and maintenance-inhaler outcomes](research/bronchodilator_spirometry/README.md)

High exhaled nitric oxide predicted a larger biomarker fall on a steroid-containing inhaler in two randomized trials. An earlier 4.61-point advantage in symptom relief for the high versus low group was −0.30 points in the second trial. Among 20 people given budesonide, five improved in both symptoms and recorded airflow, and four of those five had inconsistent spirometry reference volumes. [Frozen patient forecasts and randomized inhaler comparisons](research/steroid_feno/README.md)

In 28 people with COPD walking on room air, the end reading missed five of 22 whose oxygen saturation fell to 88% or lower on a repeat walk. With 14 repeat-test slots, ranking by the first end reading found 14 low walks and ParticleGAN found 13.26 after tie sharing. A separate blinded oxygen trial showed why exercise testing alone cannot establish home benefit. Six of 13 people who did not respond during acute testing had a meaningful quality-of-life improvement later. [Held-out walk predictions and randomized home oxygen outcomes](research/exertional_oxygen/README.md)

Adding a pedometer and an individualized target to encouragement increased daily walking by an estimated 640 steps relative to encouragement alone at six months. Among 24 treated participants with exact paired data, ten gained at least 600 steps/day and none of those ten improved their COPD Assessment Test score by two points. Seven targets asked participants to maintain their baseline steps. With eight progress reviews, the smallest prescribed increases found seven activity shortfalls, compared with 6.4 for ParticleGAN. [Participant forecasts, randomized comparison and symptom outcomes](research/activity_targets/README.md)

Among people with severe COPD, low inspiratory flow and the ability to use both devices, nebulized revefenacin produced 23 mL less mean airflow improvement than dry-powder tiotropium at day 85 (95% CI −61 to +14). ParticleGAN predicted a 55 mL advantage and underestimated the dry-powder response. Measured gains of at least 80 mL occurred in 63/189 versus 83/191. Low flow alone gives no basis for a routine switch between these treatments. [Frozen forecasts and independent randomized outcomes](research/inspiratory_delivery/README.md)

For oral icenticaftor, pooling four doses with ParticleGAN predicted cough and sputum effects in a separate 54-person COPD trial about as well as the original same-dose result (1.844 versus 1.845 points mean absolute error). The independent symptom intervals included zero. A new donor experiment can test whether mucus moves faster at clinically plausible free exposures across the baseline-current range. [Trial forecasts, symptoms and measured drug exposure](research/icenticaftor_symptoms/README.md)

A cutoff at half the healthy reference current would exclude all three COPD donors with a measured drug response of at least 1 µA/cm². Keep both sides of the cutoff in a new mucus-transport experiment. For ivacaftor, ParticleGAN predicted a 2.45 µm/s bead-speed gain, close to the independent culture figure (about 2.36) and the source donor mean (2.54). A 12-week randomized trial found no clear improvement in lung clearance or symptoms. [Donor selection, inference and measured mucus transport](research/mucus_clearance/README.md)

Among selected emphysema valve recipients who initially walked ≤140 m, 26/54 gained at least 26 m and 8/54 had a pneumothorax. A ParticleGAN using pretreatment walking distance predicted 100% response in this group and 97% in stronger walkers, compared with 48% and 24% observed. Baseline distance alone is a poor basis for closing specialist assessment. [Walking forecasts, procedural harms and the limits of a 140 m cutoff](research/valve_assessment/README.md)

In people with severe emphysema and little or no collateral airflow, 41.8% gained at least 25 metres on the six-minute walk test with valves versus 19.6% on standard care at one year. Serious pneumothorax occurred in 34/128 valve recipients by day 45. A model trained on 17 UK valve recipients forecast 92.0% would gain at least 25 metres and none would gain 54 metres. The trial observed 30.5% at the larger threshold. Use trial rates for group discussions. [Valve forecasts, walking outcomes and procedural risk](research/valve_walking/README.md)

In COPD donor cultures, measuring ivacaftor and one model-selected alternative captured the largest current in four of four people. Letting the model stop early missed the largest gain. In an independent five-donor airway experiment, SK-POT1 increased mucus bead velocity over ivacaftor in every donor. Keep both functional measurements in a new panel. [Second-assay predictions and paired transport outcomes](research/cftr_airway_function/second_assay/README.md)

In a COPD pilot, a large sweat-chloride drop captured one of six measured symptom improvements. ParticleGAN matched the arm-only rule under the published labels and missed five improvements under the only two-label exchange consistent with the other figures. The predicted symptom advantage also failed to recur in a separate 12-week trial. Keep measuring symptoms regardless of the sweat result. [Held-out symptom predictions and independent trial comparison](research/ivacaftor_symptom_gate/README.md)

Separate drug models recovered the ivacaftor response in D5 but picked the strongest measured COPD airway response in only one of four donors. In D4 the selected drug reduced current. Keep the three-drug panel for independent donors. [Held-out drug comparison](research/cftr_airway_function/separate/README.md)

In airway cells from four COPD donors, a held-out model picked the strongest CFTR drug twice. Ivacaftor and icenticaftor tested separately captured at least 89% of the largest current increase in all four. Three other donors had no drug measurements. The two-drug comparison is a candidate for a new donor experiment. [Measured airway function, model predictions and randomized evidence](research/cftr_airway_function/README.md)

Across four held-out lung drug exposures, ParticleGAN identified the correct retinoid label once and the same-compound measured mean identified it three times. In COPD capillary profiles, 16 of 42 drug and solvent prompts produced a complete response. No retinoid qualified for a repair study from these predictions. [Drug-specific inference and held-out measurements](research/retinoid_repair/README.md)

Across 114 held-out COPD donors, the lowest lung osteoglycin expression group captured nine of 41 with FEV₁ below 50% predicted. In five of six COPD lungs, more damaged regions had higher OGN RNA. The human organoid response supports testing across the expression range and measuring recovery after a documented functional deficit. [Osteoglycin donor selection and lung function](research/osteoglycin_lung_function/README.md)

ParticleGAN trained in a breathing-exercise trial would offer added inspiratory training to nobody at a ten-point minimum benefit. In the independent 35-man pilot, 15/17 versus 10/18 gained at least 30 m. A larger sham-controlled trial found no added mean walking benefit. A separate stable-COPD trial supports home delivery for access. [Randomized offer comparison and service costs](research/replication_priorities/rehabilitation_offers/README.md)

Among 32 assessed men, all five walking below 350 m at baseline remained below it at eight weeks, while all 27 starting at or above 350 m stayed above or at it. Four of the five nevertheless gained at least 30 m. ParticleGAN reached the same five as the baseline walk. [External rehabilitation trial](research/replication_priorities/functional_checkpoint/README.md)

Five days met REDUCE’s prespecified noninferiority criterion, with a mean cumulative prednisone dose 414 mg lower than after fourteen days. Re-exacerbation was documented in 56/156 versus 57/155. A ParticleGAN fit to an earlier three-versus-ten-day trial overpredicted risk after the five-day course by about 12 percentage points. The same result held using REDUCE’s published time-to-event estimates. [Reduced-course evidence and forecasts](research/replication_priorities/shorter_course/README.md)

For 116 HOT-HMV participants with persistent hypercapnia after an acute COPD admission, adding home ventilation to oxygen gave about 87 additional days before the first readmission or death during one year. The primary ParticleGAN forecast underestimated the later-half gain by 13 days. Simpler forecasts were more accurate. [Trial curves and forecast results](research/replication_priorities/time_before_event/README.md) [Uncertainty and timing of the gain](research/replication_priorities/time_before_event/README.md#how-much-gain-is-supported)

Can a drug preserve breathing capacity and everyday activity after smoking-related lung injury? Daptomycin repeated a small predicted RNA shift. The immediate decision is whether any candidate can recover function in damaged human alveolar cells.

For exacerbation-prone COPD, three inhaler trials measured both attacks and pneumonia. Home ventilation after an admission addressed time to readmission or death. Forecast errors varied with the treatment setting. [Treatment decisions and cross-trial forecasts](research/replication_priorities/treatment_forecasts/README.md)

The home-ventilation study recorded fewer early readmissions. Its one-year mortality results differed from stable outpatients, and forecasts for inhaler-associated pneumonia also changed across trial settings. [Local outcomes and forecasts](research/replication_priorities/local_outcomes/README.md)

In IMPACT, 51.7% on triple therapy and 49.6% on dual bronchodilation had neither a recorded moderate/severe exacerbation nor confirmed pneumonia. The published overlap allows a direct check of the model forecast. [Joint treatment outcomes](research/replication_priorities/joint_outcomes/README.md)

At eight weeks, 6/17 participants on added inspiratory training and 0/18 on endurance training alone met both walking and balance thresholds. The signal weakened with a stricter balance threshold or a self-rated confidence outcome. [Paired rehabilitation outcomes](research/replication_priorities/paired_rehabilitation/README.md)

Training the shared ALZ formulation on actual alveolar cells recovered 1.1–4.5% of the measured COPD–control separation. A positive budesonide-associated RNA shift in DISARM missed the independent six-month fluticasone replication criterion in GLUCOLD. Measured-cell ranking found four of five RNA hits in HCC515. The v17 screen found three. [Drug rankings, donor measurements and randomized patients](https://github.com/difflabai/copd-perturb-gan/blob/f828b0c17eba66eb6c85df6ac849d7466f8505eb/research/alveolar_donor_transfer/README.md)

## Research approach

Build a route-specific catalogue of marketed drugs, including prescription, OTC and peptide products. Predict their RNA responses in alveolar type II (AT2) cells from three emphysema donors. Rank against two human comparisons of COPD with smoking-exposed controls, using the weaker of the two scores. Cross-check the leaders against measured drug responses, donor-balanced baselines and functional literature. The 355-drug catalogue contained 43 peptide or peptide-derived drugs. Its 63 OTC entries came from a drug registry, which leaves the dietary supplement market unsurveyed. [Frozen screen](protocols/expanded.md) · [Ingredients and routes](data/expanded_compounds.csv)

For repurposing, match the active ingredient and route to an achievable lung exposure. Search post-injury functional studies for a custom peptide parent and nutrition trials for defined formulations. Record smoking and cessation history, severity, donor identity and source tissue. [Shared candidate search and ranking protocol](research/PROTOCOL.md) · [Study design and amendments](protocols/pilot.md)

## Candidate leaderboard

Initial ranks use the predicted weaker-cohort cosine across 355 drugs. Positive values indicate a shift toward the smoking-exposed controls. Daptomycin was the only drug to pass the direction checks twice. The second run reused the same three donor prompts. [All initial ranks](results/expanded/screen_ranks.csv) · [Prespecified repeats](results/expanded/repeat_decisions.csv) · [Additional repeats](results/expanded/gate_repeat_decisions.csv)

| Initial rank | Candidate | What determines the next decision |
| --- | --- | --- |
| 1 | Sildenafil | Weaker-cohort cosine +0.0342 initially and +0.0284 on repeat. The generator check disagreed both times. |
| 6 | Daptomycin | +0.0140 initially and +0.0030 on repeat. This marketed IV lipopeptide has no matched lung-cell perturbation in our panel. Check free alveolar exposure and measured AT2 response first. |
| 10 | Budesonide | +0.0038 initially and +0.0036 on repeat. Both measured cell lines agreed in direction. The initial empirical check failed and the recorded OTC formulation was nasal. |

### Clinical references and other candidate classes

- **Available drugs — roflumilast and metformin.** Roflumilast reduced exacerbations in randomized trials in severe chronic bronchitic COPD with prior exacerbations. Use it for that clinical endpoint. In a separate observational cohort, metformin users had slower CT emphysema progression, with an inconclusive FEV1 difference. Use that result to motivate a preservation hypothesis. Neither study documented recovery of established damage. [Roflumilast trials](https://pubmed.ncbi.nlm.nih.gov/19716960/) · [Metformin cohort](https://pmc.ncbi.nlm.nih.gov/articles/PMC8521702/)
- **Custom peptide reference — RTR.** This research peptide antagonizes the matrix fragment PGP. A smoke-exposure study reported reduced inflammation and attenuated emphysema in mice. Human alveolar exposure, tolerability, and recovery after a documented deficit remain unknown. Compare the published material with an inactive control before considering an analogue. [Original smoke-exposure study](https://pmc.ncbi.nlm.nih.gov/articles/PMC6827070/)
- **Supplement and nutrition evidence.** In a 45-person COPD trial involving low weight or involuntary weight loss, a defined nutrition formulation yielded secondary signals on exercise-related fatigue and dyspnea against an isocaloric comparator. The product contained several ingredients. Vitamin D alone gave an exacerbation rate ratio of 0.90 (95% CI 0.67–1.21) in a separate trial among people with low vitamin D. Carry forward the population and the whole formulation for a symptom study. [Nutrition trial](https://pubmed.ncbi.nlm.nih.gov/28891198/) · [Vitamin D trial](https://pmc.ncbi.nlm.nih.gov/articles/PMC9348978/)

## Benchmark leaderboard

This retrospective comparison asks which five drugs to pick if the goal is a **measured RNA shift** in the HCC515 lung cancer cell line. Of the 355 drugs, 55 had measurements in both A549 and HCC515. Rank these 55 by either the predicted AT2 response or the measured A549 response, using each drug’s weaker cosine across the two human disease signatures. Break ties by drug name. Score a pick as a hit if *both* HCC515 cosines are positive. HCC515 values enter the scoring step only. The source outcomes were public before this comparison. [Compound-level data](results/expanded/screen_ranks.csv)

<!-- begin scored round -->

| Ranking method | Confirmed hits / slots | Unresolved |
| --- | ---: | ---: |
| Measured A549 response | 4 / 5 | 0 |
| Predicted AT2 response | 3 / 5 | 0 |

<!-- end scored round -->

In the HCC515 evaluation, 17 of 55 eligible drugs were positive and the two shortlists shared budesonide. One extra hit in five slots is weak evidence for choosing a ranking method. Keep measured perturbations as a comparator on a fresh panel. Daptomycin was ineligible because its measured response was missing. In the broader screen 618 of 1,350 shuffled donor-label assignments yielded a winner at least as strong as the observed one. [Permutation analysis](results/expanded/label_permutation.csv) · [Screen calibration](results/expanded/calibration.csv)

<!-- begin follow-ups -->

### Reverse the cell lines

Positive A549 RNA cosine against both human disease contrasts. Retrospective sensitivity analysis on the same 55 drugs. Rank by measured HCC515 or predicted AT2 response, then evaluate the first five in A549. Both directions reuse the original measurements. [Source](results/expanded/screen_ranks.csv) · [Registered lists](research/rounds/2026-12-05-reverse-line/picks.json)

| Ranking method | Confirmed hits / slots | Unresolved |
| --- | ---: | ---: |
| Measured HCC515 response | 2 / 5 | 0 |
| Predicted AT2 response | 1 / 5 | 0 |

<!-- end follow-ups -->

## Next experiment

First check response and active exposure in human COPD-derived epithelium. Iloprost and misoprostol supply literature-based comparators from post-smoke mouse epithelial cultures. For iloprost, include oxygenation and bronchospasm risk in the translational assessment. For daptomycin, establish activity in the alveolar environment before allocating a functional slot. Freeze model and evidence-based lists at equal budget, and evaluate on independent donors with a documented pretreatment deficit. Require recovery of epithelial function relative to vehicle, with viable cells and adequate free exposure. Test lung function, symptoms and activity in people before making a patient-benefit claim. [Mouse organoid study](https://pmc.ncbi.nlm.nih.gov/articles/PMC8942365/) · [Iloprost trial](https://pubmed.ncbi.nlm.nih.gov/23300624/) · [Daptomycin and surfactant](https://pubmed.ncbi.nlm.nih.gov/15898002/)

## Evidence and reproduction

Run `python3 -B research/build.py --check` from the repository root to verify the scored round and report. The JSON includes each selected identity, outcome and input hash. [Machine-readable leaderboard](docs/leaderboard.json) · [Round adapter](research/round.py) · [How to score the next round](research/PROTOCOL.md#replay-or-open-a-round)

[Full 355-drug study](docs/screen.html) · [Model card and weights](MODEL_CARD.md) · [Reproduce the underlying screens](REPRODUCE.md)
