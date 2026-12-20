# Study archive

Historical results through 20 December 2026. [Start with the current decision](README.md) · [Compare all rounds](RESEARCH.md)

**No drug passed both lab checks.** In the original screen, **170 of 529 medicines** fell short and **359** lacked data.

[Compare all three diseases](https://difflabai.github.io/copd-perturb-gan/searches/) · [See the 11 COPD plans for missing tests](https://difflabai.github.io/copd-perturb-gan/searches/#find?show=fits&disease=copd)

![COPD. Of 529 medicines, 0 passed both checks, 170 fell short and 359 had too little data.](docs/decision.svg)

**The models found no new drug for easier breathing.** We compared 25 drugs using a questionnaire about daily life. With and without ParticleGAN, revefenacin was the only one of four picks to stand out. Its first result didn’t survive a check for testing several outcomes. A second trial was inconclusive. [Compare the picks and missing results](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/current_v17/EVERYDAY.md)

![One possible benefit in four picks with either method. The two lists share revefenacin and the same two missing tests.](docs/everyday.svg)

**We recovered 37 more drug comparisons. None passed both checks.** Across 161 drugs, only gemcitabine repeated the gene change at two levels. Other tests showed much less cell growth. [See which drugs came close](research/treatment/current_v17/PLATES.md)

**Losartan is worth studying for serious flare-ups.** Both trials reported fewer people with a serious flare-up on losartan. The larger trial left room for no benefit and found no slowing of emphysema. We wouldn’t change treatment on this evidence. [Compare the two trials](research/treatment/trial_events/README.md)

**We could predict lung function loss more closely in 33 former smokers.** A simple RNA score came close to ParticleGAN. The result weakened when we accounted for when people quit. [See what held up](research/treatment/current_v17/FORMER.md)

**Luteolin is worth testing for mucus clearance in damaged airways.** It made our list even without its first growth reading. The starting rule picked it too. We don’t know whether it helps people breathe. [See how it ranked](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/current_v17/AIRWAY_RETEST.md) · [Check the exposure](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/current_v17/AREA.md)

**We could tell drugs apart in airway cells.** Using all the genes, we matched the drug to the right reading 85% of the time. Using one ParticleGAN score got 57%. Only belinostat passed our checks at one plausible amount. It lacks a second result and carries serious risks. [See where the signal gets lost](research/treatment/current_v17/BRONCHIAL.md)

**Four of four COPD picks beat placebo on airflow.** We combined ParticleGAN with Google’s CellGemma. Simple compression with CellGemma also got four. Three of our picks act on the same target. We haven’t found a new use for a medicine. [See the picks and the harder test](research/treatment/current_v17/TRIALS.md)

**What would change the answer?** Measure whether drugs that score well help airways clear mucus while keeping their protective barrier intact.

[Look up all 529 medicines](https://difflabai.github.io/copd-perturb-gan/#medicines) · [Open the illustrated report](https://difflabai.github.io/copd-perturb-gan/)

[Full report](RESEARCH.md) · [Treatment decisions](research/treatment/README.md) · [Study guide](STUDY_GUIDE.md)

<details>
<summary>Lab results, clinical studies and earlier model comparisons</summary>

**We could compare 161 drugs at two amounts.** Checking every possible pair, 14 passed on average. Only gemcitabine held up on every plate. In two other screens, cells at a similar low concentration had about two thirds of the usual growth or activity. [Check each drug](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/current_v17/PLATES.md)

![Of 161 drugs, 14 passed on average, one held up on every plate at two levels, and none passed growth too.](docs/repeat-levels.svg)

**ParticleGAN found 11 repeat gene signals in 20 picks. Random mixtures found 12.** Acyclovir passed twice at one concentration. The other six levels missed. We found no new treatment lead. [Check acyclovir and all 3,310 compounds](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/current_v17/RETEST.md)

![COPD repeat RNA hits in 20 choices. ParticleGAN 11, first reading 9 and fresh mixtures 12.](docs/retest-picks.svg)

**ParticleGAN found 14 passes in 20 airway retests. A random forest found 16.** No medicine we recognized made ParticleGAN’s list. Vorinostat came closest. These tests used an inherited channel defect, so they can’t show better breathing after smoking damage. [Check what repeated](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/current_v17/RECHECK.md)

![Of 20 picks, the lab score got nine passes, ParticleGAN got 14 and a random forest got 16. ParticleGAN without the first reading got two.](docs/matched-retests.svg)

**Predicting each test separately cost us two complete passes.** The new ParticleGAN ranking found 12 in 20, versus 14 before. A random forest found 16. None of the 12 was on our medicine lists. [See what we changed and what it cost](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/current_v17/COMPONENT.md)

![In 20 picks the previous model got 14 passes, the starting rule 13, the new model 12 and the weakest test rule 15.](docs/test-components.svg)

**The blood score tracked reduced airflow. It didn’t help predict walking distance.** We tested it in 67 former smokers with COPD from another study. Using their clinical measurements alone gave slightly smaller errors. We wouldn’t choose a steroid on this evidence. [Check what the blood model learned](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/current_v17/BLOOD.md)

![With clinical information alone the average walk prediction missed by 310 distance units. With ParticleGAN it missed by 312. Lower is better.](docs/blood-test.svg)

**No drug cleared the blood test in all three people.** Only nine of 121 cleared the RNA bar even once. In a separate check, another lab’s data helped us tell drugs apart. [Compare the 121 drugs](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/current_v17/BLOOD_DRUGS.md)

![Matching drugs in pairs on 107 shared drugs. Chance 50%, ParticleGAN and CellGemma 50.7%, another lab 63.9%, the other two donors 72.5%.](docs/blood-drugs.svg)

**The COPD model performed close to chance in a second blood study.** In a test on 128 drugs, ParticleGAN’s search matched the right drug over a rival 51.6% of the time. A simpler rule got 54.3%. Real blood data from another lab helped on a smaller set. No drug passed the blood screen. [Compare the labs](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/current_v17/SPIN.md)

![On 128 drugs the search scored 51.6% and the best simpler rule 54.3%. On 14 drugs, using blood measurements from another study scored 70.9%. A guess scores 50%.](docs/spin.svg)

**An airway score may help predict decline.** For 33 former smokers, adding ParticleGAN to clinical information cut average prediction error from 36.7 to 29.5 mL per year. Simple RNA reached 30.2. The gain shrank after we accounted for when people quit. We can’t choose a drug from this. [Check the prediction errors and 199 label shuffles](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/current_v17/FORMER.md)

![Average error in predicting annual loss was 36.7 mL for clinical information, 30.2 with simple RNA, 29.5 with ParticleGAN and 33.0 after accounting for time since quitting.](docs/former.svg)

**Other tissues missed most airway warnings.** Of 30 compounds that slowed airway growth, 24 raised no warning in bone cells or neurons. ParticleGAN caught 0 in 20 picks. We still need growth and function measured in the airways. [Compare the same 774 compounds](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/current_v17/THREE.md)

![ParticleGAN found no low-growth warnings in 20 picks. A rule trained on just the other two tissues caught one.](docs/three-checks.svg)

**A second library gave us three growth signals worth explaining.** Apigenin, genistein and resveratrol repeated with fresh material. None cleared the cutoff at one tenth the concentration. A simple chemistry model picked all three. ParticleGAN found two only when it had examples from related drugs. [Check the doses and the candidate list](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/current_v17/LIBRARY.md)

![Without related training drugs ParticleGAN found zero in five and the chemistry model found three. With relatives both found two in five.](docs/library-growth.svg)

**The model learned the effect of smoke. That alone can’t tell us which drug helps COPD.** It recognized the direction of change in all three donors. A simple average did slightly better. The result for one inhaler depended on which genes we measured. [Compare smoke and COPD in the same samples](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/current_v17/SMOKE.md)

![Both sets of genes gave similar smoke predictions in three donors. The COPD model changed direction from minus 0.056 to plus 0.050.](docs/smoke.svg)

**The air-sac score tracked worse breathing in ten groups of former smokers.** A simple average tied ParticleGAN. The airway score picked up both inhalers. We still need evidence that the score can help us choose a medicine. [See how breathing and inhaler results compare](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/current_v17/BREATHING.md)

![The air-sac model scored 0.75 on breathing, tied with the measured average. The airway score detected a shift with both inhalers.](docs/breathing.svg)

**The paired model missed all eight drugs that raised growth in both airway donors.** It also missed all 35 low-growth warnings on a separate list. Each list had 20 places. [Compare 20 picks](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/current_v17/PAIRED.md)

![The paired model ordered 57% of higher-growth pairs correctly but found none in its 20 picks. The starting model found one.](docs/paired-models.svg)

**Ten high readings became four with fresh material.** ParticleGAN and the first donor’s result chose the same 20 of 774 compounds. Without that first reading, the model found one of the ten, luteolin. The starting rule found it too. [See what helped and which drugs repeated](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/current_v17/AIRWAY_RETEST.md)

![Of 20 picks, ten were high in the second donor. Four repeated with fresh material. Luteolin and leflunomide gave larger clusters.](docs/airway-retest.svg)

**Earlier comparison of 691 compounds.** With the first reading, both methods found all eight high readings in the second donor. This list left out luteolin. [See the first study](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/current_v17/FIRST.md)

![The first donor and ParticleGAN each picked eight high readings. Without the first reading, ParticleGAN got zero.](docs/first-reading.svg)

**We recognized budesonide in airway samples. Azithromycin still gave an unclear result.** A second lab let us check azithromycin in immune cells. ParticleGAN recognized it for all six donors. A simple average tied it. [See the result in 24 people with COPD](research/treatment/current_v17/IMMUNE.md)

**What did we learn from the growth tests?** We could read approximate sizes for six compounds. Luteolin’s cell clusters measured about 1.09 times control at one level and returned to about control at twice that level. [See the six compounds and the exposure check](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/current_v17/AREA.md)

![Three of six compounds gave larger airway cell clusters. Luteolin also gave more colonies. Three of the six had no colony result.](docs/airway-clusters.svg)

**A second airway measurement told us which drug was which in 91% of pairs.** CellGemma got 49% with a ParticleGAN lung profile and 49% with untreated airway cells. We wouldn’t use these predictions to replace a lab reading. [Check the 241 pairs](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/current_v17/CONTROLS.md)

![A lab repeat identified the drug in 90.6% of pairs. CellGemma scored 49.3% with ParticleGAN, 48.5% with airway controls and 46.7% with both.](docs/airway-controls.svg)

**Earlier medicine list. We checked 123 medicines at two amounts, up from 45.** None passed the repeat gene test. [Another 50 fell short at one amount](https://difflabai.github.io/copd-perturb-gan/comparisons/#gemma). For 65 of the 68 incomplete pairs, [we now have training examples at both amounts](https://difflabai.github.io/copd-perturb-gan/comparisons/#find?show=bothtrained&disease=copd). We still need results in the lung cells.

**Which picks held up in airway cells?** Letting ParticleGAN choose a new rule every time found eight repeated gene responses in ten picks. Keeping the best starting rule found five. Using all the RNA alone also got eight. No medicine passed the stricter check at two plausible amounts. [See the test](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/current_v17/BRONCHIAL.md)

![Ten picks each. Full RNA found eight repeated responses, chemistry seven, the corrected search four, keeping the best starting rule five, always using a proposal eight.](docs/bronchial.svg)

**ParticleGAN picked up a response to two inhalers.** Matching airways and smoking history helped it beat a simple average once. The average did a little better the other time. Neither picked up a clear change in sputum from 24 people in an azithromycin trial. We still can’t use the score to choose a medicine. [Compare the three studies](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/current_v17/AIRWAY.md)

**How surprising was four out of four?** Ten of the 17 drugs already had a positive trial result. Restricting the search to seven drugs outside our earlier panel left one confirmed hit in four picks and one unresolved result. [See all tests](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/current_v17/TRIALS.md)

![With CellGemma, generated and compressed lung profiles each found 4 in 4 and measured profiles found 3. Using the target alone, ParticleGAN found 1 in 5, with 2 unresolved.](docs/more-trials.svg)

**ParticleGAN still missed all 35 low-growth warnings.** Using the full reading and keeping better starting rules changed 16 of the 20 choices. Cell images alone caught two. [See what we learned](research/treatment/current_v17/CONTROLLERS.md)

**How well can the search learn a known answer?** We made a score from its 16 inputs using alternating positive and negative weights. The generated rules got 83.3% of the artificial pairs right. The starting rule got 85.0%. [See the model checks](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/current_v17/CONTROLLERS.md)

![In 20 checks, the first ParticleGAN search caught 0 warnings, the full reading with retention 0, the best starting rule 0 and cell images 2.](docs/controller-check.svg)

**In the first version, ParticleGAN missed all 35 warnings for low airway growth.** Its first 20 choices included none. Cell images gave us an extra check on 17 more compounds. We’d keep measuring growth directly. [Compare the 20 checks](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/current_v17/WARNINGS.md)

**Does it matter which cells we use?** Switching from airway lining cells to immune cells improved the average match to sputum. The uncertainty was large enough that we could not tell the drugs apart.

![The match to the immune cells was uncertain and changed sign after a check on measurement chips.](docs/immune-match.svg)

**We recognized one of two medicines from the changes it caused in people with COPD.** Budesonide matched the lab prediction in airway samples. Azithromycin missed in sputum. Averaging the cell measurements worked as well as ParticleGAN. [See the same 16,619 genes tested in both studies](research/treatment/current_v17/MATCHED.md)

![The correct drug scored higher for budesonide. The azithromycin comparison was uncertain. A simple average did at least as well.](docs/airway-matching.svg)

**Fixing our training helped ParticleGAN recognize maturing airway cells in 12 of 12 people, up from 4.** With CellGemma, it picked the concentration with more ciliated cells in 3 of 4 comparisons. Simply choosing the lower amount got all 4. We still need to know if the cells cleared mucus. [See the four choices](research/treatment/current_v17/CILIA.md)

![Fixing the training recovered the change in all 12 people. A simple rule still did better at choosing a concentration.](docs/airway-training.svg)

**Our gene score tracked lung function in a second study.** It didn’t help choose a drug. With CellGemma, ParticleGAN and a simple average picked the same four. Two had a favorable trial result, one missed and one was unclear. [See which four](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/current_v17/LUNG.md)

**The new model missed all seven growth signals in its first ten choices.** ParticleGAN and a simple average gave CellGemma different inputs. They led to the same first five drugs. The first signal, metolazone, ranked 36th of 588 and failed a fresh test. [See where the signals ranked](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/current_v17/CONTEXT.md)

**Earlier comparison in airway cells.** In a separate trial, our revised gene score picked up a change after adding budesonide. The original score pointed the other way. [What changed in 36 people](research/treatment/tissue_check/README.md)

**We checked 250 more compounds. None repeated the gene change at both amounts.** On the original 2,503 medicine pairs, ParticleGAN picked the stronger response about 55% of the time. Keeping lab batches separate cut that to 50%. We lost most of the useful training examples for many pairs in the process. [Compare the tests](https://difflabai.github.io/copd-perturb-gan/comparisons/#batches) · [Which compounds counted?](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/measurement_plan/OUTSIDE.md)

**All three top growth signals failed on retest.** Among 817 compounds we could compare, the first reading picked five signals in five tries in the other donor. The model picked zero. Only two of the five held up with a fresh supply. None has shown better breathing here. [What repeated in the lab](research/treatment/second_donor/README.md)

**In the earlier test, we found better matches for 2,503 pairs of medicines.** Restoring missing tests gave a typical pair 101 comparable drug families, up from four. ParticleGAN picked the stronger gene response 55% and 56% of the time. A simple rule got 56%. The drugs shared lab batches with training examples. [Compare the models](https://difflabai.github.io/copd-perturb-gan/comparisons/#matching) · [Compare any pair](https://difflabai.github.io/copd-perturb-gan/comparisons/#compare?study=copd) · [Which missing results matter?](https://difflabai.github.io/copd-perturb-gan/comparisons/plan.html#copd)

**The earlier training set had too few positive examples.** Only three compounds passed the repeat gene test in the first stage of training. All three had a growth warning. [What we could learn](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/measurement_plan/MATCHING.md) · [Earlier search](https://difflabai.github.io/copd-perturb-gan/comparisons/#proposals)

**We fixed how the model learns from two groups of alveolar cells.** It now picks up the difference between training samples from smokers with and without COPD. In a second study of just four people, both the model and the measured average pointed the wrong way. We can’t use that signal to choose a drug. [Check ParticleGAN 0.19.0](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/current_v17/LABELS.md) · [What changed with the release defaults?](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/current_v17/DEFAULTS.md)

**Could more gene results settle the earlier ParticleGAN comparison?** No. One run swapped clotrimazole for moclobemide and kept the other nine picks. A hit for any shared drug helps both lists equally. That swap could add at most one hit. We required two. We can settle all 28 differences between ten-drug lists with 14 tests if we keep earlier misses, or 21 if we recheck single misses. [Four shared tests from the two earlier searches](https://difflabai.github.io/copd-perturb-gan/comparisons/#find?show=both&disease=copd) · [Check the possible outcomes](https://difflabai.github.io/copd-perturb-gan/comparisons/plan.html#copd)

Earlier comparison across cells · [See the hidden results](research/treatment/matched_cells/README.md)

Earlier comparison on 691 compounds · [What the models missed](research/treatment/wider_tests/README.md)

Earlier five-pick comparison · [Compare five picks](research/treatment/drug_readouts/README.md)

**Losartan is worth another look for serious flare-ups.** Two trials reported fewer people with one on losartan. The larger trial leaves room for no benefit and found no slowing of emphysema. We wouldn’t change treatment on this evidence. [Check the two flare-up counts](research/treatment/trial_events/README.md)

**We found matching tests for 59 of 359 gaps in other cells.** They helped us rank drugs, but we still need the lung measurements. [What did the extra data buy us?](research/treatment/matched_cells/README.md)

**The survey can’t confirm a benefit from losartan.** We found 321 people to compare. Only 21 had a hospital stay linked to a lung condition. The answer depended heavily on how we weighted them. [Why the counts matter](research/treatment/follow_up_groups/README.md)

**Three short trials found no clear airflow benefit from simvastatin.** People reported fewer symptoms in one four-week study. We need a second study that asks about symptoms directly. [Compare the three trials](research/treatment/missing_reports/README.md)

**We recovered 24 COPD trials comparing treatments.** Seven medicines from our search appeared. None of the 11 medicines awaiting a lab test was among them. [Which comparisons helped?](research/treatment/active_comparisons/README.md)

**We could compare 285 more drug pairs.** In the 72 new pairs with the biggest differences, neither drug met the gene target on the repeat test. No new lead for breathing or lung function. [Where the extra comparisons came from](research/treatment/blood_bands/README.md)

**Even the clearest comparisons fell short.** Keeping the quarter of drug pairs with the biggest differences improved our accuracy from 57% to 63%. We needed 70% to use this shortcut. [Which comparisons held up?](research/treatment/close_calls/README.md) · [Before filtering](research/treatment/plate_references/README.md)

**We could check melatonin and tirbanibulin at two levels.** Neither met the gene target in lung cells. The blood estimates came from other uses, including an experimental cancer treatment. [See the 11 lab readings](research/treatment/other_routes/README.md)

**We found safety comparisons for five more medicines.** Baricitinib was on our list for lung cell tests. In a lupus trial, about 10 in 100 people at either dose had a serious event, compared with 5 in 100 on placebo. [Compare the two doses](research/treatment/shared_placebo/README.md)

**We can put 68 readings on hold.** For 40 medicines, a repeated miss at one level means that measuring the other level can’t make that pair pass. [Which missing tests could wait?](research/treatment/split_studies/README.md)

**We found two lab levels for 11 more medicines in other cells.** None repeated the gene change at both levels. We still need the lung cell tests. [What did four more studies add?](research/treatment/new_screens/README.md)

**Blood data alone didn’t uncover a new lead.** Of 85 drugs with uncertain blood levels, 44 still lack a pair of usable lab tests. The other 41 fell short wherever we could compare two levels. [What would close the gaps?](research/treatment/free_drug/README.md)

**Entinostat stood out at high drug levels.** None of ten lung cell readings at levels that fit our blood estimate met the stricter gene target. [Did the extra lab help?](research/treatment/borrow_cells/README.md)

**Images filled a gap for 10 medicines.** We could compare cell counts with gene changes at two levels. None of the 34 first gene readings reached our target. [What did the images add?](research/treatment/image_counts/README.md)

**Did simvastatin prevent flare-ups?** A smaller trial found fewer. A trial four times as large found almost no difference. In the larger trial, 96 people on the drug and 97 on placebo had a serious flare-up. [Compare both trials](research/treatment/matched_trials/README.md)

**Three more drugs fell short in a limited check.** We matched lab tests to blood levels in individual studies. Only melphalan still fit when we required larger groups, repeat tests and lower estimates. [See the study check](research/treatment/reported_peaks/README.md)

**Two of the 170 misses need a second look.** We checked the chemicals that reached blood instead. Both fell short too. [Check the drug forms](research/treatment/active_forms/README.md)

**Vorinostat gave a signal in airway cells. It’s a weak lead for COPD.** The cells had an inherited defect. We don’t know if the drug helps airways damaged by smoking. Growth slowed in a separate cell test. [See the other lab tests](research/treatment/original_screens/README.md)

**260 of the 359 medicines missing data had a result in a different lab test.** 80 had no clear result in our earlier cell search. Those results can help us decide what to measure next. [Look up the medicines](https://difflabai.github.io/copd-perturb-gan/#screenknown)

**We recovered 22 growth tests from the original experiment.** 9 raised a warning at two neighboring drug levels. Bortezomib and doxorubicin raised warnings within our earlier blood estimates. Both had already fallen short. [See what changed](research/treatment/cell_functions/README.md)

**Neither naloxone nor ketoconazole eased breathlessness in these short COPD tests.** People rated breathing as harder with naloxone. Ketoconazole made almost no difference. [See the trial results](research/treatment/paired_trials/README.md)

<details>
<summary>Which measurements could we reuse?</summary>

**What did the early test miss?** 7 of 211 medicines showed a warning at two drug levels that the early test missed. [See the change over time](research/treatment/tracked_times/README.md)

**Did the airway signal hold up?** 10 of 52 medicines lowered both airway markers. All 10 also lost too much protein to count as a clear result. [Check the second reading](research/treatment/cell_readouts/README.md)

**No repeat in 159 drugs at levels within our blood estimates.** Bupropion and caffeine each stood out once. Both lack a second usable reading at that level. [Did drug-free samples do the same?](research/treatment/solvent_repeats/README.md)

**A better prediction missed a repeat.** The full gene pattern lowered average error by 5%. In ten picks it caught one of two repeat signals. Ranking by the first reading caught both. [Which tests should we repeat?](research/treatment/repeat_pattern/README.md) [Earlier comparison](research/treatment/repeat_value/README.md)

**Five of eight two-lab plans still fit the blood evidence.** Riluzole is one of the five. It still needs both gene readings. For fenofibrate, the blood study could only detect what the body turns it into. [Which tests still fit?](research/treatment/active_parent/README.md)

</details>

**240 of 359 incomplete comparisons need a new drug level.** For 31 more, we found two levels but need repeat tests. Every reading at those levels fell short. [Count the missing tests](research/treatment/equal_repeats/README.md)

<details>
<summary>What if the blood estimate changes?</summary>

**For 209 of the 359, we need different lab tests.** Even if we changed the blood estimate, every available pair missed the gene target or raised a growth warning. [See what’s missing](research/treatment/what_changes/README.md)

</details>

**All six later blood measurements let us check vismodegib. It fell short every time.** Three groups were tested twice in one study. [Check the levels](research/treatment/human_observations/README.md)

**Did knowing the proteins a drug acts on help?** We found no new lead for COPD. Crizotinib was one of the four. It also fell short when we took smoking history into account. [See the protein check](research/treatment/target_check/README.md)

**Could we skip a lower drug level?** Four drugs looked promising when we combined readings. None passed the repeat check. [See the repeat check](research/treatment/lower_dose/README.md)

**Can we use a six-hour test to fill a gap?** It spotted 6 of 23 gene changes we saw at 24 hours. It also flagged 10 that fell short later. [Compare the same drug levels](research/treatment/other_times/README.md)

**Two early hits didn’t repeat.** Vorinostat and nadolol cleared our gene target at six hours in one lab. Both missed at 24 hours in another. Neither test measured breathing. [See the chart](research/treatment/donor_check/README.md)

**Could more data show that ParticleGAN chose better medicines?** Both runs picked the same ten as at least one comparison method. Across all 440 medicines, neither run ranked the gene changes as well as chemical similarity did. [Compare all rankings](research/treatment/what_changes/MODELS.md)

<details>
<summary>Earlier plans for missing readings</summary>

**For 52 medicines, one more reading would finish a comparison we already know would fall short.** Our earlier search proposed 27 pairs of gene readings. [Which measurements could help?](research/treatment/missing_levels/README.md)

</details>

**One group reported less trouble climbing stairs.** The difference between atorvastatin and simvastatin users shrank when we checked the same people for walking difficulty. We can’t tell whether either medicine helped. [Follow-up results](https://difflabai.github.io/copd-perturb-gan/follow.html) · [Exam comparisons](https://difflabai.github.io/copd-perturb-gan/exams.html) · [Methods and limits](research/treatment/daily_function/README.md)

<details>
<summary>Which results depend on the blood study?</summary>

**Four earlier results need a second look.** Other blood studies put amoxapine, imiquimod, risperidone and sitagliptin below the levels needed for two readings. Their earlier results don’t tell us what happens at lower levels. [Which tests can we compare?](research/treatment/source_check/README.md) · [Earlier blood studies](research/treatment/parent_levels/README.md)

</details>

**What’s worth testing next in the lab?**

Four drugs looked interesting in a separate test, but all four sharply slowed cell growth. Three block the same two proteins, MEK1 and MEK2. Could blocking them help airway cells clear mucus without harming them?

[Look up a medicine](https://difflabai.github.io/copd-perturb-gan/#medicines) · [View the report](https://difflabai.github.io/copd-perturb-gan/) · [Data and methods](research/treatment/repurpose/README.md)

<details>
<summary>What were the two checks?</summary>

1. **Gene activity.** Did the drug move gene activity away from the pattern we saw in damaged airways? We required a clear change at two drug levels within the estimated range in blood.
2. **Cell growth.** At similar levels, did cells grow at least 80% as much as cells without the drug?

In the first search, all 99 medicines we could assess fell short on gene activity. We checked medicines listed in the US or Canada. We needed two lab readings and an estimate of the highest level of free drug in the blood. If either was missing, we couldn’t judge the drug. Levels in the lungs may differ.

[See the separate lab comparison](research/treatment/repurpose/README.md#the-four-hits)

![At 10 µM the growth signal was 1.0% of control for mirdametinib, 0.6% for binimetinib, 21.8% for trametinib and 11.0% for midostaurin. All were below our 80% minimum.](docs/search.svg)

</details>

<details>
<summary>Did ParticleGAN improve the search?</summary>

**We found no consistent advantage for ParticleGAN.** Its first ten picks had no repeat gene changes. Its second ten had one, crizotinib. Cell growth was also low.

Only four of 428 medicines showed a repeat gene change in this test. All four had growth warnings. At two levels within the blood estimates, none of 85 medicines repeated the change at both.

We gave 33 methods the same 428 medicines. For each of their ten picks, we compared the first lab plate with the remaining plates together. Crizotinib also missed the check that accounts for smoking history. In a separate check, we compared the same samples with all three patterns. Crizotinib matched another pattern more closely on one reading.

![Among ten picks each, ParticleGAN found zero repeat signals and then one. A model using two other cell types found one. Both found crizotinib, which had a growth warning.](docs/methods.svg)

[Compare all three patterns](research/treatment/specificity/README.md) · [Check all 33 methods](research/treatment/shared_tests/README.md) · [Earlier single-reading chart](research/treatment/shared_tests/original.svg)

**Repeat tests agreed on which drug had the stronger gene effect 64% of the time.** At lower concentrations that fell to 57%. Both ParticleGAN retries found crizotinib. The growth reading was low and the drug missed the comparison that accounted for smoking history. [Did the order repeat?](research/treatment/plate_order/README.md)

![At the high level the first and later plates agreed 64% of the time. At lower levels they agreed 57%. Both ParticleGAN retries matched 57% of the high-level comparisons.](docs/order.svg)

**Can we predict what’s missing?** We hid 2,063 lower readings for 303 medicines. In ten picks, ParticleGAN found two positive readings. A simpler method found three. A second lung cell study let us check four more medicines separately. None gave a reliable lead. [See the comparison](research/treatment/levels/README.md)

**Does another lab see a warning?** The full growth curve caught seven in ten picks. Both ParticleGAN runs caught six. Of 68 planned COPD experiments, four have results near both amounts in these labs. We still lack a second check at the higher amount for papaverine. [Look up papaverine](https://difflabai.github.io/copd-perturb-gan/growth-check/#find?disease=copd&drug=CHEMBL19224)

**Can other cells fill the gap?** We tried using other cells to estimate the missing gene readings. They missed the only two-level gene result among 148 medicines we could check. [Check the evidence](research/treatment/paired_cells/README.md)

We moved ranitidine to “too little data.” The lab and blood records may describe different forms of the drug. [Check drug identities](research/treatment/available_peaks/README.md)

**We found trial results for 45 of 359 medicines missing lab data, up from 40.** The five additions come from other diseases. One small heart failure study left it unclear whether methotrexate helped people walk farther. [Find a medicine](https://difflabai.github.io/copd-perturb-gan/trials.html#find) · [What the trials tell us](research/treatment/hidden_measures/README.md)

**Can a lower reading fill the gap?** For 52 medicines, the higher reading already missed the gene target. Adding only a lower reading cannot make that pair pass. [See which tests matter](research/treatment/exposure_gaps/README.md#which-level-first)

**Could a better estimate change the result?** For 100 of 101 medicines, even more generous estimates of what reached cells could only select pairs that missed the gene target. Midostaurin failed the smoking-history check. [What binding could explain](research/treatment/media_limits/README.md)

**We can plan gene tests for 14 more medicines.** We’d put 3 earlier plans on hold after conflicting growth tests. [Which tests are still worth doing?](research/treatment/growth_panels/README.md) · [Blood levels](research/treatment/exposure_gaps/README.md)

**Did the original results hold up if we required two usable plates?** 123 of 170 medicines still fell short. We could recheck 116 at the original levels and 7 at other measured levels. The remaining 47 need more data, including pritelivir and benzydamine. [Check the repeats](research/treatment/exposure_gaps/README.md#repeat-measurements)

**Did the individual plates agree?** In the earlier review of 168 medicines, 115 still missed on repeated plates at the same levels. One had mixed readings. The other 52 lacked repeats at one or more originally selected levels. This time we recalculated the gene change on each plate. [Compare the readings](research/treatment/individual_wells/README.md)

**Can we use the rejected measurements?** We checked 496 lung samples the lab had flagged. Including them would let us compare 23 more medicines. None would meet the gene target twice. [Check the evidence](research/treatment/flagged_samples/README.md)

**Five medicines increased the airway growth signal in both donors.** Three repeated with a fresh supply. Of those three, only leflunomide also gave larger cell clusters. We couldn’t verify that the form tested reaches those levels in people. [What did other cell tests show?](research/treatment/cell_checks/README.md)

**We’d set BIIB021 aside.** At the two levels that first looked promising, only one of six plates met the gene target. At higher levels the gene change repeated, but cell growth fell and the smoking comparison disagreed. [What changed beyond the product lists](research/treatment/wider_plates/README.md)

[How we combined the models](research/treatment/repurpose/README.md#what-particlegan-did) · [All model results](research/treatment/repurpose/performance.csv)

</details>

</details>
