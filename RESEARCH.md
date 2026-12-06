# Smoking-related COPD treatment research

Can a drug preserve breathing capacity and everyday activity after smoking-related lung injury? Daptomycin repeated a small predicted RNA shift. The immediate decision is whether any candidate can recover function in damaged human alveolar cells.

## Research approach

Build a route-specific catalogue of marketed drugs, including prescription, OTC and peptide products. Predict their RNA responses in alveolar type II (AT2) cells from three emphysema donors. Rank against two human comparisons of COPD with smoking-exposed controls, using the weaker of the two scores. Cross-check the leaders against measured drug responses, donor-balanced baselines and functional literature. The 355-drug catalogue contained 43 peptide or peptide-derived drugs. Its 63 OTC entries came from a drug registry, which leaves the dietary supplement market unsurveyed. [Frozen screen](protocols/expanded.md) · [Ingredients and routes](data/expanded_compounds.csv)

For repurposing, match the active ingredient and route to an achievable lung exposure. Search post-injury functional studies for a custom peptide parent and nutrition trials for defined formulations. Record smoking and cessation history, severity, donor identity and source tissue. [Shared candidate search and ranking protocol](research/PROTOCOL.md) · [Study design and amendments](protocols/pilot.md)

### Can an earlier breathing-exercise cohort stand in for the clinic rehabilitation arm?

More participants finished supervised online rehabilitation than clinic rehabilitation (57/67 versus 43/67). The walking comparison was uncertain. The earlier breathing-exercise controls had too little baseline variation to represent the clinic arm, even though its mean walking distance was within their range. [Trial evidence and historical-control test](research/historical_controls/README.md)

### Does a baseline walking forecast sharpen the breathing-exercise trial result?

At about 90 days, 24/25 people receiving additional breathing training versus 16/26 controls gained at least 30 metres on the six-minute walk. An externally trained ParticleGAN forecast left precision unchanged. In a separate inpatient trial, high-frequency quadriceps stimulation improved strength more than low-frequency stimulation, with no clear advantage for walking or daily activities. [Trial outcomes and forecast comparison](research/active_rehabilitation/README.md)

### Can baseline activity limitations identify who benefits more from diaphragmatic stimulation?

In 24 people assigned to active or sham stimulation, baseline activity limitations did not yield a reproducible selection rule. ParticleGAN estimated the between-arm differences more accurately than the simple forecasts in one held-out half and less accurately in the other. All 24 source participants improved by at least four points under their assigned treatment. A separate question is how many would have improved at least three points more under stimulation than under sham. The observed distributions admit 42% to 75% under different ways of pairing outcomes across arms. Sampling uncertainty is large enough for a conservative 95% population range of 0% to 100%. [Held-out treatment choices and functional outcomes](research/conditioned_benefit/README.md)

### Does diaphragmatic stimulation add a measurable daily-activity benefit in COPD?

In a 24-person COPD workbook, active diaphragmatic stimulation added to myofascial release improved the daily-activity limitation score by 3.0 points more than sham after baseline adjustment (95% CI 1.7–4.4). All 12 participants in each arm improved by at least three points. The difference concerns the size of improvement. [Participant outcomes and forecast comparison](research/baseline_prognosis/README.md)

### Did adding doxycycline help outpatients through a COPD exacerbation?

Among outpatients treated with oral steroids, 24 of 150 assigned doxycycline and 40 of 151 assigned placebo met a secondary definition of treatment failure by day 21. That is 10.5 fewer per 100 (95% CI 1.2–19.6). The primary trial outcome showed no extension of the time to the next exacerbation. [Randomized outcomes and model comparison](research/program_transfer/README.md)

### Can an earlier COPD trial establish that withdrawing inhaled steroids preserves lung function?

In SUNSET, switching from long-term triple therapy to two bronchodilators cost an average 26 mL of trough FEV1. The 95% interval ranged from a 1 mL gain to a 53 mL loss, crossing the trial’s 50 mL limit. Borrowing an extrapolated model forecast would have reversed that decision. [Randomized outcomes and model comparison](research/withdrawal_margins/README.md)

### Can a first hallway walk rule out low oxygen saturation on the second?

Of 37 people with COPD whose oxygen saturation was above 88% after their first hallway walk, eight finished the second at or below 88%. All 61 had resting saturation above 88% before their first walk. Resting saturation alone would have missed all 31 low second-walk readings. [Screening results and treatment evidence](research/followup_screen/README.md)

### Does early noninvasive ventilation reduce deaths during an acute COPD admission?

During an acute COPD admission with respiratory acidosis, hospital mortality was 12/118 with noninvasive ventilation plus usual treatment and 24/118 with usual treatment alone in the ward trial. That is 10.2 fewer deaths per 100 (unadjusted 95% CI 0.9 to 19.4). [Trial evidence and forecast comparison](research/baseline_risk_transfer/README.md)

### Does inspiratory muscle training add walking benefit to COPD rehabilitation?

In the eight-week pilot, walking distance increased 42.25 metres with inspiratory plus endurance training and 29.75 metres with endurance training alone. A larger sham-controlled trial in people with inspiratory weakness found 0.3 metres of additional walking benefit on average (95% CI −13 to 14). [Trial evidence and model comparison](research/prognostic_adjustment/README.md)

### Does overnight oxygen delay death or long-term oxygen use in COPD?

In INOX, **48/123** people assigned overnight oxygen and **50/119** assessed controls died or qualified for long-term oxygen by three years. The estimated benefit was 3.0 fewer events per 100 (95% CI −9.1 to +15.1). Recruitment stopped after 243 of the planned 600 randomizations. [Trial evidence and model comparison](research/replication_intervals/README.md)

### Does added breathing training relieve breathlessness that limits daily life?

After 90 days, **17/25** completers offered added breathing training improved by at least three Dyspnoea-12 points, compared with **6/26** controls. Only 1/25 versus 0/26 improved by six points. The proportion improving by one grade on the mMRC activity-limitation scale was similar, at 10/25 versus 10/26. [Trial results and model comparison](research/symptom_assessment/README.md)

### How well does RSV vaccination prevent hospital admissions relevant to older adults with COPD?

In an English hospital study, the estimated effectiveness of bivalent RSVpreF vaccine against an RSV-related admission for an exacerbation of **chronic lung disease** was **77.4% (95% CI 42.4–92.8%)**. A separate randomized Danish trial in adults aged at least 60 recorded 3 versus 18 RSV-related respiratory admissions. The studies do not isolate a smoking-related COPD effect. [Study and forecast evaluation](research/forecast_support/README.md)

### Does vitamin D prevent COPD exacerbations in people with low vitamin D?

In PRECOVID, vitamin D increased the measured blood level to **112 versus 42 nmol/L**, while the adjusted exacerbation rate ratio was **0.90 (95% CI 0.67–1.21)**. The 31 participants starting at 15–25 nmol/L had an estimated ratio of 0.91 (0.43–1.93). That subgroup leaves room for both substantial benefit and harm. [Independent trials and model comparison](research/vitamin_d_transfer/README.md)

### How often does a 30-metre walking gain accompany better health status in COPD?

In a 90-day randomized COPD trial, **17/25** people assigned extra breathing training improved both walking distance by at least 30 m and COPD Assessment Test score by at least two points, compared with **4/26** controls. In a separate Dutch cohort, 25/61 gained at least 30 m on a second test before rehabilitation started. [Clinical outcomes and model comparison](research/meaningful_change/README.md)

### Can one rehabilitation trial predict who will fall short of a 30-metre walking gain in another?

When 26 of 51 COPD rehabilitation participants could be reassessed, the original ParticleGAN forecast found **4 of 11 documented shortfalls**. Prioritizing worse earlier function found 7. The most accurate simple score forecast had a mean absolute error of 14.6 metres, compared with 135.2 for ParticleGAN. [External validation and treatment outcomes](research/functional_transport/README.md)

### How much time does azithromycin add before a first COPD exacerbation?

Among participants at elevated risk of an exacerbation, 250 mg of azithromycin daily alongside usual care yielded **31.6 additional days before a first treated COPD exacerbation** over 360 days compared with placebo. The published medians differed by 92 days. The 31.6-day estimate averages the time without a first attack across participants over the fixed window. [Trial curves and forecast results](research/event_free_time/README.md)

### Does simvastatin prevent attacks in smoking-related COPD?

Simvastatin did little to change exacerbation rates in the larger STATCOPE trial. A smaller Austrian trial found fewer attacks but no clear improvement in walking or quality of life, with more withdrawals. [Trial results, harms and forecast performance](research/statin_repurposing/README.md)

### Does scheduled morphine improve severe chronic breathlessness?

A favorable post hoc COPD subgroup did not predict four-week relief in MABEL. The later trial excluded its one-point average improvement target and recorded 13 versus two study-drug withdrawals among treated participants. The COPD-only BEAMS trial also found no clear early benefit. [Trial contrasts, functional outcomes and forecast checks](research/symptom_relief/README.md)

### Does nutritional support after a COPD admission improve survival?

A post hoc analysis of malnourished older adults admitted for COPD found 3 versus 11 deaths by day 90 with the multinutrient drink versus placebo. Readmissions showed no clear improvement. Comparing the remaining parent-trial participants leaves the size of any COPD-specific benefit uncertain. In a separate exacerbation trial, adding nutrition support to early rehabilitation improved quadriceps strength, while six-minute walking distance remained uncertain. [Trial evidence and forecasts](research/nutrition_outcomes/README.md)

### How much pulmonary rehabilitation can people complete at home?

Home delivery increased completion by 42 percentage points in one trial. Short-term walking met the trial’s noninferiority criterion, while one-year walking and breathlessness among completers still allowed clinically important disadvantages. [Trial comparisons and model forecasts](research/home_program/README.md)

### Do lung-screen concentrations still clear the abundance floor on repeat?

At 2.5 µM, six of 168 proposed A549 dose omissions fell below half of vehicle abundance in the earlier screen. All 168 cleared that floor in the dose-series screen. ParticleGAN found 17 of 39 held-out losses in 58 retests, compared with 18 for direct ranking. [Matched measurements and functional evidence](research/assay_confirmation/README.md)

### Which COPD screen concentrations still need a direct measurement?

On 1,009 additional compounds, calibrated linear interpolation would have skipped 1,581 of 3,027 intermediate A549 measurements with zero threshold losses missed. ParticleGAN would have overlooked 194 losses without calibration and supported no omissions after calibration. The matched 2.5 µM repeat shows why an omission needs independent confirmation when it decides which compound advances. Osteoglycin provides a separate cellular comparator in stage IV COPD organoids. [Dose decisions and independent functional measurements](research/assay_clearance/README.md)

### How much exacerbation prevention does twice-daily acetylcysteine deliver in milder COPD?

At the placebo rate in a two-year mild-to-moderate COPD trial, the adjusted effect of acetylcysteine corresponded to 7.2 fewer total attacks per 100 person-years (conditional 95% CI 1.4 more to 14.4 fewer). A secondary outcome showed fewer moderate or severe attacks. The estimate for time before the first such attack was 13 additional days over two years (95% CI −20 to +46). [Clinical evidence and forecast results](research/absolute_benefit/README.md)

### Do beta-blockers prevent attacks when prescribed specifically for COPD?

Trials of metoprolol and bisoprolol found no clear reduction in recurrent exacerbations in people without a cardiac indication. Metoprolol increased the hazard of a first exacerbation requiring hospitalization. An unchanged-effect forecast from the metoprolol trial beat ParticleGAN on the bisoprolol trial. [Trials and forecast comparison](research/confirmation_drift/README.md)

### Does home high-flow oxygen help patients avoid both admission and death?

The same Danish trial produced different admission counts in two releases. With reported deaths included, the participant workbook allows 4 to 31 fewer people with a recorded admission or death per 100 assigned high-flow. A respiratory admission analysis restricted to device-use or control observation time allows 9 more to 18 fewer. The existing risk score could not reliably allocate devices. [Clinical analysis and model comparison](research/recovery_targets/README.md)

### Can prior admissions identify who benefits most from home high-flow oxygen?

Among people with COPD already on long-term oxygen, 49/100 assigned home high-flow and 68/100 assigned usual care had a recorded COPD-related admission. The parent trial’s annual admission-rate comparison was inconclusive. Missing pretreatment exacerbations in 45 controls allowed the apparent subgroup advantage to reverse. [Participant analysis and sources](research/activity_outcomes/README.md)

### How many people might feel better with add-on dupilumab?

In the NOTUS week-52 analysis, 128 of 362 dupilumab recipients and 93 of 359 placebo recipients had a documented improvement of at least 12 points in respiratory quality of life. The difference was 9.5 per 100 patients. Patient selection, incomplete follow-up and the response threshold matter when interpreting this result. [Ordered outcomes and external validation](research/ordinal_benefit/README.md)

### Which add-on treatments repeatedly reduced COPD exacerbations?

Of the four programs in this panel, dupilumab met the two-trial test for fewer moderate or severe exacerbations after adjustment across drugs. In two trials of patients with recurrent exacerbations and elevated blood eosinophils, it prevented about 32 and 44 exacerbations per 100 patient-years. [Replication evidence and forecast accuracy](research/replicated_benefit/README.md)

### Do patients finish single-inhaler triple therapy more often?

In INTREPID, 6.55 more people per 100 assigned to the single inhaler failed to finish their assigned regimen (95% CI +4.01 to +9.09), even as more people met the symptom-response threshold. Study follow-up was similar in the two groups. The results support checking symptoms and treatment continuation separately after a switch. [Trial completion and model predictions](research/trial_completion/README.md)

### When does using one inhaler for COPD triple therapy improve how patients feel?

Two blinded trials recorded similar 12-week COPD Assessment Test response with once-daily single-inhaler and multiple-inhaler triple therapy. In the 24-week open-label INTREPID trial, 7.6 more people per 100 had a documented response with the single inhaler. That trial compared complete regimens as used in usual care. [Randomized outcomes and model forecasts](research/regimen_delivery/README.md)

### Do fewer COPD exacerbations translate into fewer hospital-level attacks?

In ETHOS, high-dose budesonide triple therapy reduced moderate or severe exacerbations relative to dual bronchodilators. At least one severe attack occurred in 219/2,137 versus 239/2,120 people. The absolute reduction in people with a severe attack remains uncertain. [Trial outcomes and external forecasts](research/severe_outcomes/README.md)

### How reproducible is the absolute exacerbation benefit of nebulized ensifentrine?

Across two 24-week trials, about five to six fewer people per 100 experienced a moderate or severe COPD exacerbation on nebulized ensifentrine than on placebo. Both estimates came from symptomatic patients receiving at most one long-acting bronchodilator. [Randomized outcomes and rare-event forecasts](research/event_enrichment/README.md)

### How much did adding formoterol to aclidinium ease breathlessness?

At 24 weeks, the aclidinium–formoterol inhaler improved mean breathlessness scores by 0.40 and 0.46 points over aclidinium alone in two randomized trials. The pooled odds of achieving a one-point improvement remained uncertain against either single drug. [Randomized outcomes and held-out forecasts](research/calibrated_combination/README.md)

### What does adding fluticasone to salmeterol change in smoking-related COPD?

Adding fluticasone to salmeterol reduced moderate or severe exacerbations from 0.97 to 0.85 per year. Reported pneumonia increased from 13.3% to 19.6% over three years. A survival benefit over salmeterol remained uncertain. [Four-arm trial and held-out predictions](research/combination/README.md)

### Does the lower budesonide dose retain the quality-of-life benefit of triple therapy?

In ETHOS, meaningful respiratory quality-of-life improvement occurred in 48.7% on the lower budesonide triple inhaler and 50.4% on the higher dose. The direct difference was −1.7 points (95% CI −4.7 to +1.3). [Trial evidence and held-out dose forecasts](research/dose_retention/README.md)

### Does inspiratory muscle training improve confidence in everyday balance?

Adding inspiratory muscle training improved average balance confidence by 7.3 points after baseline adjustment. One of 16 assessed participants reached a 19-point gain, compared with none of 16 controls. A larger sham-controlled trial found a 0.3 m difference in walking gain. [Patient records and model comparison](research/everyday_function/README.md)

### How often does dupilumab improve respiratory quality of life in eosinophilic COPD?

Across the two responder-analysis populations, about seven more people per 100 reached a meaningful respiratory quality-of-life improvement on add-on dupilumab. The NOTUS week-52 estimate alone was uncertain. The two ParticleGAN settings produced identical fitted tensors at each seed, and a simple method predicted the treated rate more accurately in each direction. [Clinical evidence and replication test](research/clinical_response_replication/README.md)

### How many quercetin recipients could have had meaningful symptom relief?

Two published figures support different lower bounds on clinically meaningful improvement. At the same reading tolerance, the supplement allows 6–7 of 9 quercetin recipients and the main figure allows 3–7. One of four assessed placebo recipients improved by at least two points. [Treatment evidence and held-out test](research/outcome_overlap/README.md)

### How often did respiratory quality of life improve alongside a negative week-eight adverse-event checklist?

At eight weeks, 9/24 chlorhexidine and 5/20 placebo recipients reported an SGRQ response and a negative adverse-event checklist. The confidence interval includes no treatment difference. [Treatment evidence and arm-specific forecasts](research/arm_specific_response/README.md)

### Did respiratory quality of life and daily symptoms improve in the same people?

Three of 24 chlorhexidine recipients and one of 20 placebo recipients met both quality-of-life and symptom-diary thresholds at eight weeks. The documented difference was +7.5 percentage points (95% CI −12.8 to +26.5). [Linked outcomes and held-out model results](research/paired_response/README.md)

### At which doses do COPD RNA signals coexist with loss of lung-cell abundance?

Dasatinib and selumetinib halved A549 abundance at both 2.5 and 10 µM. Quercetin alone improved barrier resistance in cultures from six COPD donors at 1 µM. Prioritize quercetin as the single-agent comparison when testing whether dasatinib adds a functional benefit. [Study and reproduction](research/dose_window/README.md)

### Do the lung RNA candidates suppress A549 cell abundance?

Four of seven compounds with a favorable measured A549 RNA direction in both COPD comparisons also halved A549 cell abundance. The strict molecular match for daptomycin remains unresolved. The held-out ALZ v17 forecast had higher mean error than the other-tissue median. [Study and reproduction](research/molecular_counterscreen/README.md)

### How much re-exacerbation risk can a five-day steroid course exclude?

REDUCE met its prespecified noninferiority criterion for five versus fourteen days of systemic steroids and reduced mean cumulative exposure by 414 mg. Its 180-day interval allowed up to 9.8 additional exacerbations per 100. [Study and reproduction](research/medication_reduction/README.md)

### Does adding balance training to pulmonary rehabilitation prevent falls?

Adding balance training produced 1.28 falls per person-year in both randomized arms with falls data. The design-time model forecast missed the active rate by more than simply carrying the protocol comparator forward. [Study and reproduction](research/falls/README.md)

### How much does maintenance azithromycin help people with frequent COPD exacerbations?

COLUMBUS recorded 1.28 fewer exacerbations per person-year on azithromycin. Restricting treatment to the third with greatest predicted benefit in its 83-person external model evaluation retained an estimated 60% of the treat-all benefit. The selection rules need prospective evaluation. [Study and reproduction](research/treatment_setting/README.md)

### Does the telmisartan airway signal transfer beyond a pretreatment assay?

Telmisartan pretreatment attenuated about 62% of the smoke-induced increase in mucus fluorescence-recovery half-time in a four-donor experiment. Serious COPD-coded events varied in direction across vascular trials. The next treatment test belongs in smoke-injured donor cells at measured airway exposure. [Telmisartan study](research/telmisartan/README.md)

### Which airway result merits a COPD retest?

Oral ivacaftor failed to improve mucus clearance in a randomized COPD trial. Telmisartan improved mucus viscosity in a four-donor pretreatment assay. A post-smoke retest at measured epithelial exposure would determine whether it can reverse an established deficit. [Assay and exposure comparison](research/assay_exposure/README.md)

### Can a bronchodilator’s spirometry result predict how patients feel?

Both ensifentrine trials improved trough FEV1. ParticleGAN predicted the same 2.58-point SGRQ advantage for both. The trials measured 2.3 and 0.5 points. Using two directly reported source contrasts changed the projections to 1.72 and 1.72. Replication of the spirometry result left the magnitude of quality-of-life benefit uncertain. [Held-out trial evidence](research/clinical_surrogates/README.md)

### How much does cessation medication increase sustained quitting in COPD?

In smokers with mild to moderate COPD, 12 weeks of varenicline plus counseling produced about 130 extra sustained quitters per 1,000 treated through week 52. The mean from three earlier cessation trials forecast 114 and ParticleGAN forecast 86. The one-year spirometry data showed little separation between arms. [Trial counts and model comparisons](research/prevention_offers/README.md)

### Did itepekimab reduce exacerbations consistently in former smokers?

At 300 mg every two weeks, itepekimab reduced the annualized exacerbation rate by 27.1% in AERIFY-1 and 1.6% in AERIFY-2. ParticleGAN forecast a 30.4% reduction for both trials. Smoking history alone did not identify a reproducible benefit across these populations. [External drug-program test](research/external_program/README.md)

### Does adding breathing training improve walking capacity in stable COPD?

Among 51 of 58 randomized participants with follow-up, 24 of 25 assigned additional breathing training and 16 of 26 on whole-body breathing exercise alone gained at least 30 m in the six-minute walk test by about 90 days. The baseline-adjusted difference in final distance was 19.5 m (95% interval 11.0 to 28.1). The added program took 30 minutes a day. [Participant outcomes and forecasts](research/functional_followup/README.md)

### Which inhaler comparisons reduce COPD exacerbations?

In severe COPD with recurrent exacerbations, adding fluticasone to salmeterol produced 81 fewer patients with an exacerbation and 31 additional suspected pneumonia cases per 1,000 over 44 weeks. The primary ParticleGAN forecast missed the direction of the exacerbation difference. Against tiotropium, the combination produced similar recurrent exacerbation rates over two years and more reported pneumonia. [Head-to-head trials and forecasts](research/head_to_head/README.md)

### How many patients might gain three months before readmission or death?

The HOT-HMV survival curves allow 25.6% to 54.9% of patients to gain at least three months before first readmission or death within one year, conditional on the estimated curves. The source-calibrated mortality model did not establish an advantage over simpler forecasts. [Treatment benefit and model readout](research/event_readout/README.md)

### How much time does home ventilation add before a first readmission or death?

In HOT-HMV, patients with persistent hypercapnia and hypoxemia had an estimated 6.42 versus 3.57 months alive before a first readmission or death during one year. Adding nocturnal home ventilation to oxygen gained about 87 days on this measure. The mortality comparison remained uncertain. [Treatment timing study](research/treatment_timing/README.md)

### Can background pneumothorax rates guide endobronchial valve decisions?

In homogeneous emphysema, valves improved average six-month walking and quality of life. Aggregate data permit both fewer and more responders without early pneumothorax. In the matched heterogeneous-emphysema trial, local odds calibration worsened the primary point forecast. [Local control risks and clinical outcomes](research/local_risk/README.md)

### What is the early pneumothorax risk after endobronchial valves?

LIBERATE recorded 297 additional early pneumothoraces per 1,000 valve recipients versus standard care. At one year the mean walking-distance advantage was 39 m. The study compares the early harm with an independent randomized trial. [Independent trials and forecasts](research/arm_transport/README.md)

### Who gains quality of life after lung-volume-reduction surgery?

In NETT, surgery produced 378 more quality-of-life responders per 1,000 in the upper-lobe, low-exercise group. In non-upper-lobe, low-exercise patients, quality of life also improved, while 90-day mortality increased. [Randomized treatment decisions](research/clinical_decision_transfer/README.md)

### Adding roflumilast for COPD with recurrent exacerbations

In RE²SPOND the exacerbation rate ratio was 0.92 (95% CI 0.81 to 1.04) and adverse-event withdrawals increased. A separate randomized comparison found 62 fewer discontinuations per 1,000 with a four-week lower-dose start. [Trial evidence and forecasts](research/benefit_harm_transfer/README.md)

### Selecting an oral-rinse intervention by baseline symptoms

None of the learned rules showed a reliable improvement over both uniform treatment choices in both halves of the trial. The test used 44 randomized participants and also assessed improvement in the breathlessness, cough and sputum diary score at eight weeks. [Selecting an oral-rinse intervention by baseline symptoms](research/treatment_policy/README.md)

### Respiratory quality of life after oral rinse

In the eight-week CLIMB pilot, 10 of 20 assessed chlorhexidine recipients and 5 of 20 placebo recipients reported a clinically meaningful improvement in respiratory quality of life. All four withdrawals occurred in the active arm. [Randomized functional outcomes and model comparison](research/functional_response/README.md)

### Oral steroids by eosinophil count during an exacerbation

The blood-eosinophil strategy reduced steroid prescribing in STARR2. ParticleGAN trained on an earlier trial predicted almost no difference in treatment failure for low-eosinophil episodes. [External subgroup comparison](research/subgroup_transfer/README.md)

### Treatment decisions across all six studies

In IMPACT, triple inhaler therapy was associated with about 29 fewer people with a moderate or severe exacerbation and 30 more with pneumonia per 1,000 than the same two bronchodilators over one year. The published combined endpoint favored triple therapy. [Clinical comparisons, model results and reproducible analysis](research/treatment_decisions/README.md)

### Randomized treatment outcomes

On 11 held-out trial clusters, primary v17 had mean absolute log-risk-ratio error of 0.397, compared with 0.383 for the pooled median. In POET-COPD, 34.4% on tiotropium and 38.5% on salmeterol experienced a moderate or severe exacerbation over one year. [Two external comparisons, harms and replay](research/patient_outcomes/README.md)

### Marketed candidates and clinical evidence

The budesonide OTC entry was nasal. In people with prior exacerbations, a lung-delivered budesonide combination reduced moderate or severe exacerbations by 0.34 events per person-year against the same two bronchodilators. Sildenafil results depended on pulmonary hypertension and the functional endpoint. [Candidate identities, comparative outcomes and replay](research/candidate_translation/README.md)

### Functional measurements in held-out compounds

Ridge regression had lower average error on the five held-out smoke-screen compounds. Four additional cAMP interventions also missed the alveolar rescue threshold. Post-smoke mouse cultures support iloprost as an assay control, while a human COPD trial documented reduced resting oxygenation. [Experiments, treatment comparisons and replay](research/functional_transfer/README.md)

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
