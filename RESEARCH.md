# COPD · Which existing medicines might ease breathing and prevent flare-ups?

Our machine learning models simulate gene activity in lung tissue from former smokers with and without COPD.

**170 of 529 medicines** had two lab readings within estimated blood levels. We counted medicines that shifted gene activity toward the pattern seen without COPD. [How it works](https://difflabai.github.io/copd-perturb-gan/simulation.html#explained)

| Concentration | Closer on average |
|:--|--:|
| Higher | 9 of 170 |
| Lower | 5 of 170 |
| Both | 2 of 170 |

The gap narrowed at both concentrations in 4 of 6 runs for imatinib and 2 of 6 for benzydamine. [See imatinib’s runs](https://difflabai.github.io/copd-perturb-gan/simulation.html?drug=CHEMBL941&runs=1#explore)

We averaged six simulations using drug responses from lung cancer cells. We didn’t measure breathing or flare-ups.

## Results by medicine

We chose the first three medicines using only the higher concentration. The remaining rows include every other medicine whose average gap narrowed at both concentrations.

The percentages show the average change in the gap between simulated gene patterns. A plus sign means closer and a minus sign means farther apart.

| Medicine | Higher | Lower | Runs closer at both | Cell growth |
|:--|--:|--:|--:|:--|
| 1. [Mycophenolic acid](https://difflabai.github.io/copd-perturb-gan/simulation.html?drug=CHEMBL866&runs=1#explore) | +0.0588% | −0.1591% | 0 of 6 | No warning |
| 2. [Sitagliptin](https://difflabai.github.io/copd-perturb-gan/simulation.html?drug=CHEMBL1422&runs=1#explore) | +0.0588% | −0.0480% | 0 of 6 | Incomplete |
| 3. [Bortezomib](https://difflabai.github.io/copd-perturb-gan/simulation.html?drug=CHEMBL325041&runs=1#explore) | +0.0393% | −0.1353% | 0 of 6 | Warning |
| 5. [Imatinib](https://difflabai.github.io/copd-perturb-gan/simulation.html?drug=CHEMBL941&runs=1#explore) | +0.0197% | +0.0831% | 4 of 6 | No warning |
| 8. [Benzydamine](https://difflabai.github.io/copd-perturb-gan/simulation.html?drug=CHEMBL12610&runs=1#explore) | +0.0027% | +0.0230% | 2 of 6 | No warning |

The six runs used overlapping training samples. The cell growth check cannot establish safety.

Lab measurements told us which genes rose or fell. We kept both concentrations fixed and varied how far the model moved in that direction. At 5% of the distance between the two observed group averages, 11 of 170 medicines moved closer at both levels. At the planned 10% shift, the count was 2. At 20%, it was 0.

[Original ranking](https://github.com/difflabai/copd-perturb-gan/blob/f8bca6617747a082b96d5683d1002bb2933e9c24/research/treatment/simulation/levels/high/ranks.csv) · [Compare all medicines](https://difflabai.github.io/copd-perturb-gan/simulation.html#explore) · [View the model checks](https://difflabai.github.io/copd-perturb-gan/simulation.html#checks)

## Drug search

### We found a benefit our COPD ranking missed.

**Glycopyrronium helped some people feel better at six months.** We matched four trials of the same powder inhaler in current or former smokers. In three, 10 to 13 more people per 100 improved than with placebo. The fourth found 4 more, with room for no difference.

**Our 25-drug search left it off the shortlist.** ParticleGAN underestimated the benefit in both trials we scored. We saw no clear advantage over tiotropium. [Check the one-year result, harms and forecasts](research/treatment/current_v17/MATCHED_EVIDENCE.md)

![At 26 weeks, 10.5, 10.1, 13.2 and 3.9 more people per 100 improved with glycopyrronium powder than with placebo. The fourth result and the one-year estimate of 3.5 were uncertain.](docs/same-question.svg)

### Did we predict how much dupilumab helped?

**We expected about half the reported improvement.** Drug targets took us from 40 to 45 of 47 comparisons. Dupilumab reduced flare-ups in people with high blood eosinophils and frequent attacks despite inhalers. [Check who benefited and what we missed](research/treatment/current_v17/TARGET_FORECAST.md)

![Breathing scores. Predicted 1.78 and 1.30 points, revised to 1.60 and 1.18. Observed 3.36 and 3.37. Second result uncertain.](docs/target-forecast.svg)

### Could a blood pressure drug prevent COPD hospital stays?

**We still can’t tell.** ParticleGAN and CellGemma picked lisinopril over losartan. Matching people on their other blood pressure medicines gave us 643 people to compare, up from 451. Too few had a lung-related hospital stay to tell which drug helped more. We recovered a comparison of amlodipine and hydrochlorothiazide. The difference was small and uncertain. [Check the results, including trouble climbing stairs](research/treatment/current_v17/BLOOD_PRESSURE.md)

![Of 15 drug pairs, comparable results rose from zero to one for lung-related hospital stays and from one to four for breathing tests. Neither survey supported a choice.](docs/blood-pressure.svg)

### We found more COPD reports. Did they change our pick?

**No.** Our model chose empagliflozin over sitagliptin. Their trial had just one serious COPD report. Across 30 diabetes trials we could compare nine drug pairs. Changing one person’s record could change the result for seven. Our model missed both of the others. [Check the 30 trials](research/treatment/current_v17/MATCHED_REPORTS.md)

![Of 18 drug pairs, nine had a lower rate of serious COPD reports on one drug. Only two kept the same lead when we changed one case. Every trial was consistent with chance.](docs/matched-reports.svg)

### Our search picked three established COPD drugs.

**We found no new treatment.** Of six drugs, our model picked three that improved a score for breathing and daily life. Choosing the three largest trials gave the same drugs in the same order.

**Budesonide** was the only pick to clear our target of five extra people per 100 feeling better. The trial compared adding it to two other inhaled drugs with taking those two alone. [Compare all three picks](research/treatment/current_v17/COMPARATORS.md)

![Our top three were umeclidinium, budesonide and indacaterol. All had a possible benefit. Ranking by trial size found the same three. Measured tissue put budesonide fifth.](docs/comparators.svg)

### What changed when the trial added budesonide?

**At a year, about 8 more people per 100 felt better and 2 more had confirmed pneumonia.** Both groups took the same two other inhaled drugs. We matched the follow-up periods. The reports grouped people differently, so we still can’t tell how many improved without a pneumonia record. [Which two counts do we need?](research/treatment/current_v17/ETHOS_YEAR.md)

![At one year, 44.2% with budesonide and 36.5% without reported better breathing and daily life. Confirmed pneumonia affected 4.2% versus 2.3%. Serious cases affected 3.0% versus 1.3%.](docs/ethos-year.svg)

**What about the first 24 weeks?** With budesonide, **0.7 to 15.1 more per 100** improved without a confirmed pneumonia record. The reports count people differently. Chance could explain the difference, and it could disappear when we include responses after people stopped treatment. [See how we matched the reports](research/treatment/current_v17/INHALER_BENEFIT.md)

![In ETHOS, 5.8 to 9.2 more people per 100 improved without a pneumonia record if both analyses used the same groups. Allowing different groups widens the range to 0.7 to 15.1. Counting responses after people stopped treatment makes it −0.9 to 13.5.](docs/inhaler-benefit.svg)

### Did more people leave the inhaler trials?

**We saw no clear increase for any of the three picks.** In the budesonide trial, 118 of 2,157 left because of an adverse event, compared with 147 of 2,143 on the same two drugs without budesonide. **Why did we flag budesonide?** More people got pneumonia. [See what triggered each warning](research/treatment/current_v17/COMPLETION.md).

![People leaving after an adverse event per 100. We estimated 0.45 fewer with umeclidinium, 1.4 fewer with budesonide and 1.1 fewer with indacaterol. All three ranges include no difference.](docs/completion.svg)

### Did the new search find more drugs that make breathing easier?

**No. The search missed two of three promising results.** In this separate test of 25 drugs, ParticleGAN kept the same four picks. Of those four, only revefenacin passed our survey test. Picking the four largest trials found tiotropium and formoterol, the two we missed. Our second pick, tadalafil, raised a concern. Three of five deaths in its group happened before the first dose. [Check the trials and the timing](research/treatment/current_v17/RANK_TRANSFER.md). [A wider search](research/treatment/current_v17/PREFERENCES.md) found no extra winners. Looking beyond the largest study uncovered five drugs with at least two favorable survey results.

![ParticleGAN kept the starting order. Umeclidinium and aclidinium missed, tadalafil was unclear, and revefenacin was the one favorable pick. Tiotropium ranked fifth and formoterol last.](docs/rank-transfer.svg)

### How many more people felt better?

**With dupilumab, about 8 and 5 more people per 100 felt better after a year.** These trials enrolled people with frequent flare-ups and high blood eosinophils. The second result was uncertain. Both trials showed fewer flare-ups. We also checked twice the usual survey target. About eight extra people per 100 reached it in each trial. [See our calculation, ensifentrine and side effects](research/treatment/current_v17/RESPONDERS.md).

![Extra people per 100 with better lung health on a survey. Dupilumab had 8.4 and 4.9 more. Ensifentrine had 12.3 more and 4.9 fewer. Each comparison uses its own placebo group.](docs/response.svg)

### Did better airflow mean easier daily life?

**We got the direction right in 18 of 21 trials.** So did always picking the first treatment in our table. ParticleGAN missed all three gaps of four points or more on a 100-point lung health survey. [One inhaler comparison](research/treatment/current_v17/OUTSIDE.md) gave a more useful answer. In people with a recent flare-up, about **49 in 100** improved by at least four points on indacaterol with glycopyrronium versus **44 in 100** on salmeterol with fluticasone. **Did the cell model help?** We hid whole drug families from training. Across 14 drugs, the combined forecast missed the survey benefit by 1.75 points on average. [Airflow alone missed by 1.43](research/treatment/current_v17/MOLECULE_FORECAST.md).

![Indacaterol with glycopyrronium had a small average advantage. ParticleGAN predicted 0.83 and 0.73 points in two trials. People reported 0.80 and 1.20. An extra check gave 1.21 versus 1.23.](docs/outside.svg)

### Could we pick the best steroid for COPD flare-ups?

**No.** ParticleGAN and CellGemma picked budesonide. [Rewriting the same number](research/treatment/current_v17/INHALER_PLASMA.md) could change our pick. In two trials, people with more eosinophils, a type of white blood cell, saw a larger drop in flare-ups. [Compare the groups, pneumonia and fractures](research/treatment/current_v17/INHALER_BONE.md)

![Budesonide came first 170 times, fluticasone furoate 155 and fluticasone propionate 18. Rewriting the same three molecules changed the choice.](docs/inhaler-bone.svg)

### Can diabetes medicines prevent COPD attacks?

Our model chose **empagliflozin** over sitagliptin. Only one person had a serious COPD report in their direct trial. [See the 11 trials](research/treatment/current_v17/DIABETES_CHOICE.md) · [Check the earlier placebo comparison and harms](research/treatment/current_v17/METABOLIC.md)

![Three trials listed serious COPD reports. There were none with empagliflozin and one with sitagliptin in their direct trial.](docs/diabetes-choice.svg)

### Did our revefenacin pick hold up?

**More people reported better breathing-related health on revefenacin.** At the strength sold in the US, about **11 more per 100 assessed** improved compared with placebo after 12 weeks. Missing results for 284 of 1,070 people could change that conclusion. Our first ParticleGAN ranking put this existing COPD drug second of 25. A later version put it 13th. [Compare three trials](research/treatment/current_v17/REVEFENACIN.md) · [Why the rank changed](research/treatment/current_v17/SECOND_GENE.md)

![All three trials favored revefenacin at 175 micrograms. About 15, 6 and 13 more people per 100 assessed improved. Two individual uncertainty intervals include zero. The average was 11 more.](docs/revefenacin.svg)

### Could we predict who benefits from budesonide?

**We can’t predict who benefits from budesonide.** With ParticleGAN, Google’s CellGemma matched its own earlier answers for seven of seven repeated drugs. It missed the inhaler people took in all four 29-drug comparisons. In airway samples from 36 people with COPD, budesonide ranked 25th. [See the four comparisons](research/treatment/current_v17/INHALER_DECODER.md) [Original nine-drug test](research/treatment/current_v17/INHALER.md)

### No drug passed both lab checks.

Of **529 medicines**, 170 fell short and 359 lacked enough data.

![COPD. Of 529 medicines, 0 passed both checks, 170 fell short and 359 had too little data.](docs/decision.svg)

We also found enough repeat tests for 161 drugs, up from 124. Only gemcitabine changed gene activity consistently at both levels. Other tests showed poor cell growth. [Which airway tests repeated?](research/treatment/current_v17/PLATES.md) [Trials of losartan](research/treatment/trial_events/README.md)

1. **Gene activity.** Did the drug move gene activity away from the pattern we saw in damaged airways? We required a clear change at two drug levels within the estimated range in blood.
2. **Cell growth.** At similar levels, did cells grow at least 80% as much as cells without the drug?

We checked medicines listed in the US or Canada. We needed two reliable lab readings within the estimated blood range. The lower level had to be at most half the higher one. These lab tests can’t tell us whether a drug would make breathing easier. Drug levels in blood can differ from those in the lungs. [How we compared medicines](research/treatment/exposure_gaps/PLAN.md)


[Find missing tests](https://difflabai.github.io/copd-perturb-gan/comparisons/#find?show=all&disease=copd) · [Compare all three diseases](https://difflabai.github.io/copd-perturb-gan/searches/) · [See the 11 COPD plans for missing tests](https://difflabai.github.io/copd-perturb-gan/searches/#find?show=fits&disease=copd)

## Next experiment

### Why did we set four drugs aside?

Before we considered what drug levels might reach the blood, four drugs looked promising. In a separate test, lung cancer cells grew just **0.6% to 22%** as much with these drugs as without them. We required at least **80%**.

Three of the four block the same two proteins, MEK1 and MEK2. **Could blocking them help airway cells clear mucus without slowing cell growth?**

Of 241 medicines tested at the same two levels, four changed gene activity enough at both. Slower growth could explain those changes. The original comparison could also reflect differences in smoking history.

![At 10 µM the growth signal was 1.0% of control for mirdametinib, 0.6% for binimetinib, 21.8% for trametinib and 11.0% for midostaurin. All were below our 80% minimum.](docs/search.svg)

[How we decided](research/treatment/repurpose/README.md#the-four-hits) · [Original measurements](research/treatment/repurpose/assays.csv)

## Model test

### Did training with ParticleGAN help?

**ParticleGAN 0.19.1 reproduced all 18 current fits.** For donors left out of training, the default model had 1.9% more error than a simple average when predicting the difference between lung cell groups. Even the measured difference reversed in a second study. [What we fixed](research/treatment/current_v17/LABELS.md) · [See the errors and repeat the training](research/treatment/current_v17/RELEASE.md#run-the-current-training-comparison) The tissue profiles from ParticleGAN 0.19.0 matched exactly. [All 20 compound picks also stayed the same](research/treatment/current_v17/RIDGE.md). A simpler rule found 16 passes against our 13.

**We got three of three on the extra list, and zero of four on the earlier one.** The extra list was easier. Four of six drugs showed a possible benefit and a fifth lacked a usable comparison. Choosing by trial size tied the model. Of two direct comparisons with a clear winner, we picked one. [How we scored them](research/treatment/current_v17/COMPARATORS.md)

**We found no consistent advantage for ParticleGAN.** Its first ten picks had no repeat gene changes. Its second ten had one, crizotinib. Cell growth was also low. Only four of 428 medicines showed a repeat gene change in this test. All four had growth warnings. At two levels within the blood estimates, none of 85 medicines repeated the change at both. We gave 33 methods the same 428 medicines. For each of their ten picks, we compared the first lab plate with the remaining plates together. Crizotinib also missed the check that accounts for smoking history. In a separate check, we compared the same samples with all three patterns. Crizotinib matched another pattern more closely on one reading.

![Among ten picks each, ParticleGAN found zero repeat signals and then one. A model using two other cell types found one. Both found crizotinib, which had a growth warning.](docs/methods.svg)

[How we gained 63 comparisons](#paired-levels) · [What repeated in the lab](#second-donor) · [What the models missed](#wider-tests) · [Compare five picks](#drug-readouts) · [Check the inhaler test](#tissue-check) · [Compare both trials](#matched-trials) · [What did the images add?](#image-counts) · [Vorinostat and airway cells](#other-screens) · [Check the extra growth readings](#growth-records) · [See the trial results](#more-trials) · [What we found inside the tables](#recovered-trials) · [Compare other cells](#matched-cells) · [Follow people over time](#follow-up-groups) · [Check missing trial reports](#missing-reports) · [Compare two treatments](#active-comparisons) · [Compare within blood estimates](#blood-bands) · [Check large differences](#close-calls) · [Compare separate tests](#plate-references) · [Compare other forms](#other-routes) · [Compare different amounts](#shared-placebo) · [Compare safety reports](#trial-events) · [Which tests can wait?](#split-studies) · [Four more studies](#new-screens) · [Compare drug-free samples](#solvent-repeats) · [Which signals repeat?](#repeat-pattern) · [What blood data could settle](#free-drug) · [Compare the extra lab](#borrow-cells) · [Compare all three patterns](#three-patterns) · [Check all 33 methods](research/treatment/shared_tests/README.md) · [Earlier single-reading chart](research/treatment/shared_tests/original.svg) · [See the study check](#study-peaks) · [Check the drug forms](#active-forms) · [Count the missing tests](#repeat-cost) · [Which ones need a repeat?](#repeat-value) · [Did the airway signal hold up?](#second-reading) · [What did the early test miss?](#later-check) · [Can we skip the lower test?](#lower-dose) · [Did protein data help?](#proteins) · [Did people reach the lab levels?](#exposure) · [Which levels still fit?](#blood-fit) · [What if the blood estimate changes?](#missing-tests)

## What did the models add?

**Repeat tests agreed on which drug had the stronger gene effect 64% of the time.** At lower concentrations that fell to 57%. Both ParticleGAN retries found crizotinib. The growth reading was low and the drug missed the comparison that accounted for smoking history. [Did the order repeat?](research/treatment/plate_order/README.md)

**How reliable were the earlier rankings?** We put two medicines side by side at the same level and asked which moved gene activity further in the desired direction. The first row shows how often the lab repeated the order. The others show how often each model matched the lab.

![At the high level the first and later plates agreed 64% of the time. At lower levels they agreed 57%. Both ParticleGAN retries matched 57% of the high-level comparisons.](docs/order.svg)

**The lab could tell the drugs apart much better than our model.** Repeat airway measurements got 91% of pairs right. With examples from the other series, ParticleGAN, CellGemma and chemistry got 47%. Chemistry alone got 54% and found five RNA signals in ten picks. Our model found four. Belinostat still needs a second level and a test of airway function. [What we learned from the repeats](research/treatment/current_v17/CALIBRATION.md)

![The combined model picked four passes in ten, chemistry five. A repeat could match 91% of drug pairs to RNA readings. The combined model matched 47%.](docs/calibration.svg)

**We moved a growth signal from 41st to 10th, but it failed a repeat.** We added a network that starts with the RNA change we want and looks for drugs that might produce it. None of our first five choices increased growth in both donors. Metolazone was the first to pass, then missed with fresh material. [Which drugs dropped out?](research/treatment/current_v17/INVERSE.md)

![We could rank four of eight signals. The first came tenth using all three networks, 41st using the forward model and 50th using the reverse model.](docs/inverse.svg)

**We let CellGemma write eight times as much. It still missed revefenacin.** Our four COPD picks included three unclear comparisons and one miss. Revefenacin rose from 22nd to 13th of 25. The first prediction alone ranked it second. Running the long version again changed almost every pick. [What changed for each drug?](research/treatment/current_v17/FULL_DECODER.md)

![None of the four long-answer choices showed a clear daily benefit. Revefenacin ranked 13th.](docs/decoder.svg)

**The most repeatable predictions still missed the drug.** In two batches, all seven repeated drug responses paired up correctly after averaging. In six donors’ airway cells, both budesonide and formoterol looked more like the prediction for formoterol. [Check the airway measurements](research/treatment/current_v17/INHALER_DECODER.md)

![Seven of seven repeat predictions matched with ParticleGAN, three with measured tissue and two with compression. The actual inhaler ranked 25th, 27th, 20th and second among 29 drugs.](docs/inhaler-decoder.svg)

**Our only hit failed when the lab tried a fresh supply.** We can now rank all 691 drugs, up from 438. Matching RNA through a third model moved metolazone from 54th to fourth. All five picks already had measurements. Filling gaps found no new lead. [Which comparisons did we recover?](research/treatment/current_v17/EXPANDED.md)

![Metolazone was fourth of 691 and the sole growth signal in five. It failed with fresh material.](docs/expanded.svg)

**We cut the error in our first flare-up forecast by 17%.** That fixed a problem in how we trained ParticleGAN. We were still within 0.1% of using one curve for everyone. Treatment group alone could never give the 5% gain we were looking for in these records. [See the limit](research/treatment/acetylcysteine/CONDITIONAL.md)

![Our model improved 0.09% over a single curve. Even with the answers, treatment group alone could only improve 0.46% on this test.](docs/first-attack-limit.svg)

**Thirteen of 20 still passed both airway tests.** ParticleGAN proposed 17 extra compounds. Five passed. None survived selection. Letting the proposals vote on one pick per group kept one of those five and cost another pass. A random forest found 16. [See the new choices](research/treatment/current_v17/SIGNED.md)

![The earlier rule, the wider search and a vote all found 13 airway passes in 20. The random forest got 16.](docs/signed.svg)

**Only one of three familiar hits could reach our top five.** We missed vorinostat even though it could reach fourth. No mix of the 16 scores could get quinestrol or semaxanib in. These tests don’t establish a benefit for breathing. [What our search could reach](research/treatment/current_v17/ATTAINABLE.md)

![Of 96 lab passes, 40 could reach the top five in their group. The starting rules reached 31. The extra ParticleGAN proposals added none.](docs/attainable.svg)

**Giving these compounds their own five places changed the pick.** ParticleGAN found semaxanib and dropped vorinostat. Both passed two cell tests. The original lab score found one pass too. Semaxanib caused lung damage in rats, so we set it aside. [See the five choices](research/treatment/current_v17/PRIOR_USE.md)

![Semaxanib ranked fourth and passed both checks. The other four choices fell short. Simple regression picked two passes.](docs/prior-use.svg)

**Tiotropium fell from first to last among 25 COPD drugs** when we rewrote the same structures. Only umeclidinium stayed in the top four. All three lists missed revefenacin. [What we fixed before inference](research/treatment/current_v17/NOTATION.md) · [Our rounding check](research/treatment/current_v17/PRECISION.md)

![Among 25 drugs, tiotropium ranked first, second and last under three equivalent spellings. Only umeclidinium stayed in the top four. Revefenacin ranked fifth, 16th and 14th.](docs/notation.svg)

**A better breathing test didn’t always mean better daily life.** We matched both results in 47 COPD trials. Aclidinium improved airflow in three studies, but in one, the placebo group reported just as much relief. We got ParticleGAN working better on repeated data. A simple comparison still predicted daily life more accurately. [See the three trials](research/treatment/current_v17/LINKED.md)

![At 24 weeks aclidinium improved airflow in all three studies. The model predicted about two points of relief each time. The measured differences ranged from 0.71 points worse to 4.22 points better.](docs/linked.svg)

**In ten more trials, we underestimated the relief from umeclidinium.** When it was added to two inhaled medicines, we predicted a 0.71-point gain in breathing-related health. People reported a 1.80-point gain on average. Removing one unreliable study from training made more difference than switching models. [See how we checked](research/treatment/current_v17/OTHER_TRIALS.md)

![We predicted smaller gains than the trials reported in two comparisons involving umeclidinium. We missed the direction of the difference between formoterol and arformoterol.](docs/other-trials.svg)

**We recovered 37 more drug comparisons. None passed both checks.** Across 161 drugs, only gemcitabine repeated the gene change at two levels. Other tests showed much less cell growth. [See which drugs came close](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/current_v17/PLATES.md)

**Losartan is worth studying for serious flare-ups.** Both trials reported fewer people with a serious flare-up on losartan. The larger trial left room for no benefit and found no slowing of emphysema. We wouldn’t change treatment on this evidence. [Compare the two trials](#trial-events)

**We could compare 161 drugs at two amounts.** Checking every possible pair, 14 passed on average. Only gemcitabine held up on every plate. In two other screens, cells at a similar low concentration had about two thirds of the usual growth or activity. [Check each drug](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/current_v17/PLATES.md)

**Luteolin is worth testing for mucus clearance in damaged airways.** It made our list even without its first growth reading. The starting rule picked it too. We don’t know whether it helps people breathe. [See how it ranked](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/current_v17/AIRWAY_RETEST.md) · [Check the exposure](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/current_v17/AREA.md)

**We could tell drugs apart in airway cells.** Using all the genes, we matched the drug to the right reading 85% of the time. Using one ParticleGAN score got 57%. Only belinostat passed our checks at one plausible amount. It lacks a second result and carries serious risks. [See where the signal gets lost](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/current_v17/BRONCHIAL.md)

**Four of four COPD picks beat placebo on airflow.** We combined ParticleGAN with Google’s CellGemma. Simple compression with CellGemma also got four. Three of our picks act on the same target. We haven’t found a new use for a medicine. [See the picks and the harder test](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/current_v17/TRIALS.md)

![Of 161 drugs, 14 passed on average, one held up on every plate at two levels, and none passed growth too.](docs/repeat-levels.svg)

**ParticleGAN found 11 repeat gene signals in 20 picks. Random mixtures found 12.** Acyclovir passed twice at one concentration. The other six levels missed. We found no new treatment lead. [Check acyclovir and all 3,310 compounds](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/current_v17/RETEST.md)

![COPD repeat RNA hits in 20 choices. ParticleGAN 11, first reading 9 and fresh mixtures 12.](docs/retest-picks.svg)

**ParticleGAN found 14 passes in 20 airway retests. A random forest found 16.** No medicine we recognized made ParticleGAN’s list. Vorinostat came closest. These tests used an inherited channel defect, so they can’t show better breathing after smoking damage. [Check what repeated](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/current_v17/RECHECK.md)

![Of 20 picks, the lab score got nine passes, ParticleGAN got 14 and a random forest got 16. ParticleGAN without the first reading got two.](docs/matched-retests.svg)

**Predicting each test separately cost us two complete passes.** The new ParticleGAN ranking found 12 in 20, versus 14 before. A random forest found 16. None of the 12 was on our medicine lists. [See what we changed and what it cost](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/current_v17/COMPONENT.md)

![In 20 picks the previous model got 14 passes, the starting rule 13, the new model 12 and the weakest test rule 15.](docs/test-components.svg)

**Extra training rounds added no airway passes.** ParticleGAN kept 18 of its first 20 choices. Thirteen passed both tests each time. A random forest got 16. No medicine on our lists made the final 20. [See which two choices changed](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/current_v17/ITERATION.md) [What limited the search?](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/current_v17/CHOICE.md)

![Both airway tests passed for 13 of 20 after one or four rounds. Reusing the original examples gave 14, a random forest 16.](docs/iteration.svg)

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

**We recognized budesonide in airway samples. Azithromycin still gave an unclear result.** A second lab let us check azithromycin in immune cells. ParticleGAN recognized it for all six donors. A simple average tied it. [See the result in 24 people with COPD](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/current_v17/IMMUNE.md)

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

**ParticleGAN still missed all 35 low-growth warnings.** Using the full reading and keeping better starting rules changed 16 of the 20 choices. Cell images alone caught two. [See what we learned](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/current_v17/CONTROLLERS.md)

**How well can the search learn a known answer?** We made a score from its 16 inputs using alternating positive and negative weights. The generated rules got 83.3% of the artificial pairs right. The starting rule got 85.0%. [See the model checks](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/current_v17/CONTROLLERS.md)

![In 20 checks, the first ParticleGAN search caught 0 warnings, the full reading with retention 0, the best starting rule 0 and cell images 2.](docs/controller-check.svg)

**In the first version, ParticleGAN missed all 35 warnings for low airway growth.** Its first 20 choices included none. Cell images gave us an extra check on 17 more compounds. We’d keep measuring growth directly. [Compare the 20 checks](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/current_v17/WARNINGS.md)

**Does it matter which cells we use?** Switching from airway lining cells to immune cells improved the average match to sputum. The uncertainty was large enough that we could not tell the drugs apart.

![The match to the immune cells was uncertain and changed sign after a check on measurement chips.](docs/immune-match.svg)

**We recognized one of two medicines from the changes it caused in people with COPD.** Budesonide matched the lab prediction in airway samples. Azithromycin missed in sputum. Averaging the cell measurements worked as well as ParticleGAN. [See the same 16,619 genes tested in both studies](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/current_v17/MATCHED.md)

![The correct drug scored higher for budesonide. The azithromycin comparison was uncertain. A simple average did at least as well.](docs/airway-matching.svg)

**Fixing our training helped ParticleGAN recognize maturing airway cells in 12 of 12 people, up from 4.** With CellGemma, it picked the concentration with more ciliated cells in 3 of 4 comparisons. Simply choosing the lower amount got all 4. We still need to know if the cells cleared mucus. [See the four choices](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/current_v17/CILIA.md)

**Does the fix help pick a drug level?** Each donor gave cells at two stages. We kept both samples out when testing that donor. In a separate test of four drugs, the higher amount damaged the tissue every time. No pair gave us a clean test of recovery.

![Correct donor directions rose from 4 to 12 of 12. The average also got all 12. Picking the lower concentration got 4 of 4 compared with 3 for the fixed model.](docs/airway-training.svg)

**Our gene score tracked lung function in a second study.** It didn’t help choose a drug. With CellGemma, ParticleGAN and a simple average picked the same four. Two had a favorable trial result, one missed and one was unclear. [See which four](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/current_v17/LUNG.md)

**The new model trained on airways from 354 people.** In the chart, a dot to the right of zero means the treated group moved closer to the gene pattern in people without COPD. The lines show how uncertain that estimate is. The studies used different tissues and medicines, so the dots can’t tell us which drug works best.

![Both models picked up a gene response to budesonide and fluticasone. For azithromycin both uncertainty intervals cross zero.](docs/airway-trials.svg)

**We checked the same 36 people using 10,757 more genes.** Our earlier airway score matched people by smoking history and picked up a response to budesonide. Adding genes to the whole-lung ParticleGAN score didn’t make the response clearer. [Compare the same 36 people](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/current_v17/TREATED.md) · [What changed in 36 people](#tissue-check)

**The new model missed all seven growth signals in its first ten choices.** ParticleGAN and a simple average gave CellGemma different inputs. They led to the same first five drugs. The first signal, metolazone, ranked 36th of 588 and failed a fresh test. [See where the signals ranked](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/current_v17/CONTEXT.md)

**We checked 250 more compounds. None repeated the gene change at both amounts.** On the original 2,503 medicine pairs, ParticleGAN picked the stronger response about 55% of the time. Keeping lab batches separate cut that to 50%. We lost most of the useful training examples for many pairs in the process. [Compare the tests](https://difflabai.github.io/copd-perturb-gan/comparisons/#batches) · [Which compounds counted?](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/measurement_plan/OUTSIDE.md)

**All three top growth signals failed on retest.** Among 817 compounds we could compare, the first reading picked five signals in five tries in the other donor. The model picked zero. Only two of the five held up with a fresh supply. None has shown better breathing here. [What repeated in the lab](#second-donor)

**In the earlier test, we found better matches for 2,503 pairs of medicines.** Restoring missing tests gave a typical pair 101 comparable drug families, up from four. ParticleGAN picked the stronger gene response 55% and 56% of the time. A simple rule got 56%. The drugs shared lab batches with training examples. [Compare the models](https://difflabai.github.io/copd-perturb-gan/comparisons/#matching) · [Compare any pair](https://difflabai.github.io/copd-perturb-gan/comparisons/#compare?study=copd) · [Which missing results matter?](https://difflabai.github.io/copd-perturb-gan/comparisons/plan.html#copd)

**The earlier training set had too few positive examples.** Only three compounds passed the repeat gene test in the first stage of training. All three had a growth warning. [What we could learn](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/measurement_plan/MATCHING.md) · [Earlier search](https://difflabai.github.io/copd-perturb-gan/comparisons/#proposals)

**We fixed how the model learns from two groups of alveolar cells.** It now picks up the difference between training samples from smokers with and without COPD. In a second study of just four people, both the model and the measured average pointed the wrong way. We can’t use that signal to choose a drug. [Check ParticleGAN 0.19.0](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/current_v17/LABELS.md) · [What changed with the release defaults?](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/current_v17/DEFAULTS.md)

**Could more gene results settle the earlier ParticleGAN comparison?** No. One run swapped clotrimazole for moclobemide and kept the other nine picks. A hit for any shared drug helps both lists equally. That swap could add at most one hit. We required two. We can settle all 28 differences between ten-drug lists with 14 tests if we keep earlier misses, or 21 if we recheck single misses. [Four shared tests from the two earlier searches](https://difflabai.github.io/copd-perturb-gan/comparisons/#find?show=both&disease=copd) · [Check the possible outcomes](https://difflabai.github.io/copd-perturb-gan/comparisons/plan.html#copd)

**For 209 of the 359, we need different lab tests.** Even if we changed the blood estimate, every available pair missed the gene target or raised a growth warning. [See what’s missing](#missing-tests)

**Can we use a six-hour test to fill a gap?** It spotted 6 of 23 gene changes we saw at 24 hours. It also flagged 10 that fell short later. [Compare the same drug levels](#time-check)

**Could more data show that ParticleGAN chose better medicines?** Both runs picked the same ten as at least one comparison method. Across all 440 medicines, neither run ranked the gene changes as well as chemical similarity did. [Compare all rankings](research/treatment/what_changes/MODELS.md)

**Two early hits didn’t repeat.** Vorinostat and nadolol cleared our gene target at six hours in one lab. Both missed at 24 hours in another. Neither test measured breathing. [See the chart](#donor-check)

In the earlier search we used ParticleGAN 0.18.1 to combine four clues about each drug. We used its chemical structure, predictions from our trained models, Google’s CellGemma results and measurements in other cells. ParticleGAN also generated cell profiles for CellGemma. We saved each method’s ten choices before checking them against the lab results.

The earlier test counted a single gene result. Chemical similarity found four in ten and ParticleGAN found one in ten in each run. [Original scores](research/treatment/repurpose/performance.csv)

Using measured cell profiles in place of the generated ones left the repeat counts unchanged. [See the runs](research/treatment/shared_tests/methods.csv)

**What could we settle with one complete result?** Calcipotriene is the last unknown in four comparisons. We’d need new gene and growth measurements. [Which comparisons?](research/treatment/what_changes/README.md)

**Can we predict what’s missing?** We hid 2,063 lower readings for 303 medicines. In ten picks, ParticleGAN found two positive readings. A simpler method found three. A second lung cell study let us check four more medicines separately. None gave a reliable lead. [See the comparison](research/treatment/levels/README.md)

**Does another lab see a warning?** The full growth curve caught seven in ten picks. Both ParticleGAN runs caught six. Of 68 planned COPD experiments, four have results near both amounts in these labs. We still lack a second check at the higher amount for papaverine. [Look up papaverine](https://difflabai.github.io/copd-perturb-gan/growth-check/#find?disease=copd&drug=CHEMBL19224)

**Can other cells fill the gap?** We tried using other cells to estimate the missing gene readings. They missed the only two-level gene result among 148 medicines we could check. [Check the evidence](research/treatment/paired_cells/README.md)

[How we combined the models](research/treatment/repurpose/README.md#what-particlegan-did)

### Could one reading save a second test?

**We found trial results for 45 of 359 medicines missing lab data, up from 40.** The five additions come from other diseases. One small heart failure study left it unclear whether methotrexate helped people walk farther. [Find a medicine](https://difflabai.github.io/copd-perturb-gan/trials.html#find) · [What the trials tell us](#recovered-trials)

**Did the lab test the same drug?** We moved ranitidine to “too little data.” The lab and blood records may describe different forms of the drug. [Check drug identities](#drug-form)

**Can a lower reading fill the gap?** For 52 medicines, the higher reading already missed the gene target. Adding only a lower reading cannot make that pair pass. [See which tests matter](research/treatment/exposure_gaps/README.md#which-level-first)

**We found two levels to test for 14 more medicines.** Another growth test raised concerns about 3 earlier plans. [Which tests are still worth doing?](#growth-data) · [Blood levels](research/treatment/exposure_gaps/README.md) · [Drug binding](research/treatment/media_limits/README.md)

**Did the original results hold up if we required two usable plates?** 123 of 170 medicines still fell short. We could recheck 116 at the original levels and 7 at other measured levels. The remaining 47 need more data, including pritelivir and benzydamine. [Check the repeats](research/treatment/exposure_gaps/README.md#repeat-measurements)

**Did the individual plates agree?** In the earlier review of 168 medicines, 115 still missed on repeated plates at the same levels. One had mixed readings. The other 52 lacked repeats at one or more originally selected levels. This time we recalculated the gene change on each plate. [Compare the readings](#individual)

**Can we use the rejected measurements?** We checked 496 lung samples the lab had flagged. Including them would let us compare 23 more medicines. None would meet the gene target twice. [Check the evidence](#flags)

### Did other cell tests find a lead?

**Five medicines increased the airway growth signal in both donors.** Three repeated with a fresh supply. Of those three, only leflunomide also gave larger cell clusters. We couldn’t verify that the form tested reaches those levels in people. [Review the measurements](research/treatment/cell_checks/README.md)

### What did we find beyond the product lists?

**We’d set BIIB021 aside.** At the two levels that first looked promising, only one of six plates met the gene target. At higher levels the gene change repeated, but cell growth fell and the smoking comparison disagreed. Of 72 compounds we could check at two levels within the blood estimate, none met the gene target twice. Six of the 72 had too little data before. [See the repeat measurements](research/treatment/wider_plates/README.md)

## Earlier results

**Four earlier results need a second look.** Other blood studies put amoxapine, imiquimod, risperidone and sitagliptin below the levels needed for two readings. Their earlier results don’t tell us what happens at lower levels. [Which tests can we compare?](research/treatment/source_check/README.md) · [Earlier blood studies](research/treatment/parent_levels/README.md)

**One group reported less trouble climbing stairs.** The difference between atorvastatin and simvastatin users shrank when we checked the same people for walking difficulty. We can’t tell whether either medicine helped. [Follow-up results](https://difflabai.github.io/copd-perturb-gan/follow.html) · [Exam comparisons](https://difflabai.github.io/copd-perturb-gan/exams.html) · [Methods and limits](research/treatment/daily_function/README.md)

These earlier analyses used different outcomes and candidate sets. Their results did not determine the order of medicines in the current search.

### In people

**Most of the difference came from repeat flare-ups**

In PANTHEON, the acetylcysteine group had an estimated **23 fewer flare-ups per 100 people** than the placebo group by day 360. Second and third attacks accounted for **18 of those 23**.

![From the trial curves, an estimated 5.1 fewer first, 10.4 fewer second and 7.7 fewer third flare-ups per 100 people with acetylcysteine.](docs/people.svg)

We counted up to three attacks per person from published curves. A [second trial](research/treatment/acetylcysteine/README.md) found no clear benefit for total flare-ups or lung function.

We [compared the dates of first attacks and first admissions](research/treatment/acetylcysteine/TIMING.md) in that second trial. Fewer moderate attacks followed a first treated attack with acetylcysteine, assuming matching dates. We still need to check this in people with a recent flare-up who use daily inhalers.

[How we counted](research/treatment/acetylcysteine/pantheon/README.md) · [Original trial](https://pubmed.ncbi.nlm.nih.gov/24621680/) · [21 placebo comparisons and harms](research/treatment/trial_effects/TRIALS.md)

### In the lab

**Two compounds cleared the growth cutoff**

**Apigenin and genistein** stood out among five compounds chosen for their chemical similarity to earlier leads. The growth test used airway cells from one donor.

![Apigenin scored 3.23 and genistein 2.14, above the study cutoff of 1.96. Quercetin, 5-aza-2′-deoxycytidine and daidzein fell below it.](docs/candidates.svg)

Growth alone tells us little about mucus clearance. **Quercetin** missed the cutoff, yet [another study](https://pubmed.ncbi.nlm.nih.gov/38468259/) found a stronger airway barrier in cells from people with COPD.

**Do the cells move mucus more effectively at exposures the airways can tolerate?**

[How we chose the five](research/treatment/airway/README.md) · [Original screen](https://pubmed.ncbi.nlm.nih.gov/40065746/) · [Exposure limits](research/treatment/reach/README.md)

## Research approach

**For people still having flare-ups, identify which attacks the treatment can prevent.** In [two trials of dupilumab](research/treatment/trial_effects/README.md), people with frequent attacks and high eosinophils despite maintenance treatment had fewer moderate or severe flare-ups. A quality-of-life difference was less consistent. For someone still smoking, [help with quitting](research/treatment/cessation/README.md) addresses the ongoing injury. Neither comparison establishes repair.

[What to investigate next](research/treatment/acetylcysteine/README.md) · [All 21 placebo comparisons](research/treatment/trial_effects/TRIALS.md) · [Walking and breathlessness](research/treatment/activity/share.md)

We separate ongoing smoke exposure, impaired mucus clearance, airway inflammation and loss of everyday activity. Each needs its own test. In [human airway data](research/treatment/cessation/README.md) a smoking marker tracked quitting better than the broad disease model. In a [concentration test](research/treatment/cilia/model/README.md) simply choosing the lower exposure more often preserved a higher fraction of ciliated cells than the model did. Tissue damage confounded those comparisons.

[ParticleGAN, Google CellGemma and other pretrained networks](research/treatment/mechanisms/README.md) supplied inputs to a [search over 16 continuous preferences](research/treatment/feedback/README.md). The primary list recovered the same two related compounds as the first measurement. On [51 additional compounds](research/treatment/feedback/extension/README.md), the first measurement recovered four of six later growth hits and the primary lists recovered three each. Growth alone cannot establish better airway function. [Human exposure and measured RNA](research/treatment/reach/README.md) narrow the follow-up further.

[Training on the same airway assay](research/treatment/feedback/within/README.md) did not improve on the initial measurement. The two game controllers missed all three growth hits. Regression found the same two related compounds even without the neural forecasts.

[An earlier linked model](research/treatment/transfer/README.md) compared RNA forecasts with pharmacology. Symptoms, walking, serious attacks and harms still require patient comparisons.

**How the earlier screen worked.** It evaluated 355 marketed drugs in three emphysema donor profiles. This was one finite model test. The [current search](research/PROTOCOL.md) includes drugs used anywhere, experimental compounds, behavior and devices. [Original study](protocols/expanded.md) · [Ingredients and routes](data/expanded_compounds.csv)

## Candidate leaderboard

**Earlier screens.** These are the original model rankings. [Current follow-up decisions](research/treatment/README.md) use the later measurements.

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

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Measured A549 response | 4 / 5 | 0 |
| Predicted AT2 response | 3 / 5 | 0 |

<!-- end scored round -->

In the HCC515 evaluation, 17 of 55 eligible drugs were positive and the two shortlists shared budesonide. One extra hit in five slots is weak evidence for choosing a ranking method. Keep measured perturbations as a comparator on a fresh panel. Daptomycin was ineligible because its measured response was missing. In the broader screen 618 of 1,350 shuffled donor-label assignments yielded a winner at least as strong as the observed one. [Permutation analysis](results/expanded/label_permutation.csv) · [Screen calibration](results/expanded/calibration.csv)

<!-- begin follow-ups -->

### Reverse the cell lines

Positive A549 RNA cosine against both human disease contrasts. Retrospective sensitivity analysis on the same 55 drugs. Rank by measured HCC515 or predicted AT2 response, then evaluate the first five in A549. Both directions reuse the original measurements. [Source](results/expanded/screen_ranks.csv) · [Registered lists](research/rounds/2026-12-05-reverse-line/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Measured HCC515 response | 2 / 5 | 0 |
| Predicted AT2 response | 1 / 5 | 0 |

### COPD · overlapping tissue comparison on the same placebo panel

Favorable active versus placebo contrast on a specified primary measure with nominal two-sided P below 0.05 or a 95% interval excluding no effect. Retrospective. ClinicalTrials.gov protocol snapshot processed 11 December 2026. One study per parent. A pass on one measure does not establish an overall benefit or tolerable safety. [Source](research/treatment/trial_effects/ALVEOLAR.md) · [Registered lists](research/rounds/2026-12-12-alveolar-placebo/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Basal · Separate ParticleGAN | 2 / 5 | 0 |
| Basal · Measured change | 2 / 5 | 0 |
| Basal · Empirical reconstruction | 2 / 5 | 0 |
| AT2 · Separate ParticleGAN | 1 / 5 | 1 |
| AT2 · Joint ParticleGAN | 1 / 5 | 0 |
| AT2 · Measured change | 1 / 5 | 0 |
| AT2 · Empirical reconstruction | 1 / 5 | 1 |
| Basal · Joint ParticleGAN | 1 / 5 | 0 |

### Airway growth choices using CellGemma representations

Growth Z above 1.96 at the single selected exposure. Retrospective family-held ranking. Drug-only text, measured and generated states use the same pool. Previous assay outcomes are known. [Source](research/treatment/cell_state/PROTOCOL.md) · [Registered lists](research/rounds/2026-12-12-cell-state/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Three chemical neighbors | 1 / 5 | 0 |
| Separate fit difference | 1 / 5 | 0 |
| CellGemma with measured contrast | 1 / 5 | 0 |
| Training mean | 0 / 5 | 0 |
| Chemical kernel | 0 / 5 | 0 |
| Drug text | 0 / 5 | 0 |
| Model before cell input | 0 / 5 | 0 |
| Reference input | 0 / 5 | 0 |
| Measured case input | 0 / 5 | 0 |
| Measured difference | 0 / 5 | 0 |
| Joint fit difference | 0 / 5 | 0 |
| Structure and drug text | 0 / 5 | 0 |
| Structure and model before cell input | 0 / 5 | 0 |
| Structure and reference input | 0 / 5 | 0 |
| Structure and measured case input | 0 / 5 | 0 |
| Structure and measured difference | 0 / 5 | 0 |
| Structure and joint fit difference | 0 / 5 | 0 |
| Structure and separate fit difference | 0 / 5 | 0 |
| CellGemma with current ParticleGAN | 0 / 5 | 0 |

### Four concentration choices for ciliated cells

Higher multiciliated-cell fraction within each parent compound, with unresolved or damaged pairs left unknown Retrospective. Four nasal culture pairs with reported qualitative direction. Predictions frozen before measuring heights. Each rule chooses one concentration per compound. [Source](research/treatment/cilia/PROTOCOL.md) · [Registered lists](research/rounds/2026-12-12-cilia/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Tied scores | 0 / 4 | 4 |
| Paired mean | 0 / 4 | 4 |
| FOXJ1 only | 0 / 4 | 4 |
| Lower concentration | 0 / 4 | 4 |
| Differentiation 1500 | 0 / 4 | 4 |
| Differentiation ParticleGAN | 0 / 4 | 4 |
| Differentiation 750 | 0 / 4 | 4 |
| Projected mean | 0 / 4 | 4 |
| Ridge | 0 / 4 | 4 |
| Separate differentiation fits | 0 / 4 | 4 |
| Mean disease difference | 0 / 4 | 4 |
| Separate disease fits | 0 / 4 | 4 |
| Disease ParticleGAN | 0 / 4 | 4 |

### COPD · retrieval of clinical development targets

Direct clinical precedence at Phase 2 or later, including preapproval and approval. Retrospective target prioritization on Open Targets 26.09. No qualifying record counts as a retrieval miss. A hit cannot establish therapeutic benefit. [Source](research/treatment/human_targets/PROTOCOL.md) · [Registered lists](research/rounds/2026-12-12-clinical-targets/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Number of drugs | 8 / 20 | 0 |
| Human genetics | 6 / 20 | 0 |
| Number of drugs and genetics | 6 / 20 | 0 |
| Separate ParticleGAN and genetics | 4 / 20 | 0 |
| Measured change and genetics | 4 / 20 | 0 |
| Separate ParticleGAN and CellGemma | 2 / 20 | 0 |
| Separate ParticleGAN | 1 / 20 | 0 |
| Joint ParticleGAN | 1 / 20 | 0 |
| Measured change | 1 / 20 | 0 |
| Empirical reconstruction | 1 / 20 | 0 |
| Reference expression | 1 / 20 | 0 |
| CellGemma residual | 0 / 20 | 0 |

### COPD · predict drug RNA across chemical families

Measured 24 h RNA opposition in A549 at 10 µM above 0.054239 (full precision in forecast.csv). Retrospective transfer to 256 reserved compounds after fitting to 1054. One slot per compound. No evidence of functional benefit from RNA alone. [Source](research/treatment/mechanisms/PROTOCOL.md) · [Registered lists](research/rounds/2026-12-12-family-transfer/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Three neighbors | 3 / 10 | 0 |
| Character counts | 3 / 10 | 0 |
| Training mean | 2 / 10 | 0 |
| Fingerprint | 2 / 10 | 0 |
| CellGemma prefix | 2 / 10 | 0 |
| CellGemma with ParticleGAN | 2 / 10 | 0 |
| Assay networks | 1 / 10 | 0 |
| Linked with measured state | 1 / 10 | 0 |
| Linked with ParticleGAN | 1 / 10 | 0 |
| ChemBERTa | 0 / 10 | 0 |
| Combined chemistry | 0 / 10 | 0 |
| Linked with prefix | 0 / 10 | 0 |

### Growth in a second airway library

Growth Z above 1.96 at the selected concentration. One donor. Both structure rules picked 5 µM. A growth signal cannot establish barrier recovery. Retrospective export of ordered choices committed at 52c3d52 before scoring. [Source](research/treatment/airway/README.md) · [Registered lists](research/rounds/2026-12-12-growth/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Nearest growth hit | 2 / 5 | 0 |
| Chemical kernel ridge | 2 / 5 | 0 |
| CellGemma and measured contrasts | 1 / 5 | 0 |
| CellGemma and saved v17 | 1 / 5 | 0 |
| CellGemma and refitted v17 | 0 / 5 | 0 |

### COPD · learn from the IL-13 response in primary human airway cells

A549 24 h RNA opposition at 10 µM above 0.060527 (full precision in predictions.csv). Exploratory reuse of measured RNA. Omit all annotated HSP90 families during fitting. Ten choices from 260. No inference of mucus transport or patient benefit. [Source](research/treatment/hsp90/PROTOCOL.md) · [Registered lists](research/rounds/2026-12-12-inflamed-airway/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Training mean | 1 / 10 | 0 |
| Fingerprint | 1 / 10 | 0 |
| ChemBERTa | 1 / 10 | 0 |
| Assay networks | 1 / 10 | 0 |
| CellGemma prefix | 1 / 10 | 0 |
| Linked with prefix | 1 / 10 | 0 |
| Linked with measured state | 1 / 10 | 0 |
| Linked with ParticleGAN | 1 / 10 | 0 |
| Initial draw | 1 / 10 | 0 |
| Controller settings | 1 / 10 | 0 |
| Initial draw (seed 251) | 1 / 10 | 0 |
| Three neighbors | 0 / 10 | 0 |
| Character counts | 0 / 10 | 0 |
| Combined chemistry | 0 / 10 | 0 |
| CellGemma with ParticleGAN | 0 / 10 | 0 |
| Elite mean | 0 / 10 | 0 |
| Supervised ridge | 0 / 10 | 0 |
| Fresh uniform | 0 / 10 | 0 |
| Gaussian | 0 / 10 | 0 |
| ParticleGAN 20 at 1200 | 0 / 10 | 0 |
| State removed | 0 / 10 | 0 |
| Measured state substitution | 0 / 10 | 0 |
| Elite mean (seed 251) | 0 / 10 | 0 |
| Supervised ridge (seed 251) | 0 / 10 | 0 |
| Fresh uniform (seed 251) | 0 / 10 | 0 |
| Gaussian (seed 251) | 0 / 10 | 0 |
| ParticleGAN 20 at 1200 (seed 251) | 0 / 10 | 0 |
| ParticleGAN 24 at 1200 (seed 251) | 0 / 10 | 0 |
| Controller settings (seed 251) | 0 / 10 | 0 |
| State removed (seed 251) | 0 / 10 | 0 |
| Measured state substitution (seed 251) | 0 / 10 | 0 |

### Airway growth using independent RNA profiles

Growth Z above 1.96 at the single selected exposure. Retrospective comparison using 24-hour LINCS profiles. Complete chemical families are held out for prediction. The original endpoint measurements are known. [Source](research/treatment/lincs/PROTOCOL.md) · [Registered lists](research/rounds/2026-12-12-lincs/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Three chemical neighbors | 1 / 5 | 0 |
| RNA kernel | 1 / 5 | 0 |
| Chemistry plus RNA | 1 / 5 | 0 |
| Mixture with measured contrast | 1 / 5 | 0 |
| Mixture with separate fits | 1 / 5 | 0 |
| Chemistry with both RNA sources | 1 / 5 | 0 |
| CellGemma with measured contrast | 1 / 5 | 0 |
| Training mean | 0 / 5 | 0 |
| Three RNA neighbors | 0 / 5 | 0 |
| Chemical kernel | 0 / 5 | 0 |
| Cell line count and agreement | 0 / 5 | 0 |
| Mixture with ParticleGAN | 0 / 5 | 0 |
| CellGemma response kernel | 0 / 5 | 0 |
| Chemistry plus CellGemma responses | 0 / 5 | 0 |
| CellGemma with current ParticleGAN | 0 / 5 | 0 |

### Airway growth on the JUMP overlap

Luminescence Z above 1.96 at the selected exposure. Retrospective family-held predictions. Both concentrations were known. No evidence of barrier improvement is inferred. [Source](research/treatment/morphology/PROTOCOL.md) · [Registered lists](research/rounds/2026-12-12-morphology/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Three chemical neighbors | 1 / 5 | 0 |
| Three image neighbors | 1 / 5 | 0 |
| CellGemma with measured contrast | 1 / 5 | 0 |
| Training mean | 0 / 5 | 0 |
| Chemical kernel | 0 / 5 | 0 |
| Image kernel | 0 / 5 | 0 |
| Equal kernel mixture | 0 / 5 | 0 |
| Image response length | 0 / 5 | 0 |
| CellGemma with current ParticleGAN | 0 / 5 | 0 |

### COPD · RNA rules applied to a cell experiment

Airway growth Z above 1.96 at the selected concentration. Retrospective with known assay results. Five distinct parents among 67 eligible compounds in 62 families. No functional retraining of the RNA rules. Prior rules use additional information. [Source](research/treatment/mechanisms/FUNCTION.md) · [Registered lists](research/rounds/2026-12-12-phenotype/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| ParticleGAN 20 at 1200 | 1 / 5 | 0 |
| Elite mean | 1 / 5 | 0 |
| Linked with ParticleGAN | 0 / 5 | 0 |
| Fingerprint | 0 / 5 | 0 |
| Three neighbors | 0 / 5 | 0 |
| Combined chemistry | 0 / 5 | 0 |
| Linked with measured state | 0 / 5 | 0 |
| Initial draw | 0 / 5 | 0 |
| Supervised ridge | 0 / 5 | 0 |
| Fresh uniform | 0 / 5 | 0 |
| Gaussian | 0 / 5 | 0 |
| Controller settings | 0 / 5 | 0 |
| Restore variation | 0 / 5 | 0 |
| Development winner | 0 / 5 | 0 |
| ParticleGAN 20 at 1200 (seed 251) | 0 / 5 | 0 |
| Initial draw (seed 251) | 0 / 5 | 0 |
| Elite mean (seed 251) | 0 / 5 | 0 |
| Supervised ridge (seed 251) | 0 / 5 | 0 |
| Fresh uniform (seed 251) | 0 / 5 | 0 |
| Gaussian (seed 251) | 0 / 5 | 0 |
| Controller settings (seed 251) | 0 / 5 | 0 |
| Restore variation (seed 251) | 0 / 5 | 0 |
| Development winner (seed 251) | 0 / 5 | 0 |
| Prior chemical fit | 0 / 5 | 0 |
| Prior linked fit | 0 / 5 | 0 |
| Prior measured fit | 0 / 5 | 0 |
| Prior reference state | 0 / 5 | 0 |

### COPD · placebo comparisons by mapped target

Favorable active versus placebo contrast on a specified primary measure with nominal two-sided P below 0.05 or a 95% interval excluding no effect. Retrospective. ClinicalTrials.gov protocol snapshot processed 11 December 2026. One study per parent. A pass on one measure does not establish an overall benefit or tolerable safety. [Source](research/treatment/trial_effects/PROTOCOL.md) · [Registered lists](research/rounds/2026-12-12-placebo/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Number of drugs | 4 / 5 | 1 |
| Other indications | 4 / 5 | 1 |
| Reference abundance | 3 / 5 | 1 |
| Study enrollment | 3 / 5 | 0 |
| Separate ParticleGAN | 2 / 5 | 0 |
| Measured change | 2 / 5 | 0 |
| Empirical reconstruction | 2 / 5 | 0 |
| Joint ParticleGAN | 1 / 5 | 0 |

### COPD · placebo comparisons by small molecule

Favorable active versus placebo contrast on a specified primary measure with nominal two-sided P below 0.05 or a 95% interval excluding no effect. Retrospective. ClinicalTrials.gov protocol snapshot processed 11 December 2026. One study per parent. A pass on one measure does not establish an overall benefit or tolerable safety. [Source](research/treatment/trial_effects/PROTOCOL.md) · [Registered lists](research/rounds/2026-12-12-placebo-molecules/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Number of drugs | 3 / 4 | 1 |
| Other indications | 3 / 4 | 1 |
| Study enrollment | 3 / 4 | 0 |
| Separate ParticleGAN with CellGemma | 3 / 4 | 1 |
| Separate ParticleGAN | 2 / 4 | 0 |
| Joint ParticleGAN | 2 / 4 | 0 |
| Measured change | 2 / 4 | 0 |
| Empirical reconstruction | 2 / 4 | 0 |
| Reference abundance | 2 / 4 | 1 |
| Measured state with CellGemma | 2 / 4 | 1 |
| Joint ParticleGAN with CellGemma | 1 / 4 | 0 |

### COPD · transfer from two reference interventions

Favorable primary contrast with placebo on a fixed endpoint with two-sided P below 0.05 or a 95% interval excluding no effect. Retrospective transfer using representations of compounds and disease states. Same trials as the small molecule comparison. No credit for approval, trial phase or target annotation. [Source](research/treatment/transfer/PROTOCOL.md) · [Registered lists](research/rounds/2026-12-12-pretrained/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Morgan similarity | 4 / 4 | 0 |
| Same target and action | 4 / 4 | 0 |
| Shared mechanism target | 4 / 4 | 0 |
| ParticleGAN with CellGemma, ChemBERTa and tau network | 3 / 4 | 0 |
| Measured state with the same networks | 3 / 4 | 0 |
| Joint ParticleGAN with the same networks | 3 / 4 | 0 |
| Reference state with the same networks | 3 / 4 | 0 |
| ChemBERTa and tau network | 3 / 4 | 0 |
| Separate state with ChemBERTa only | 3 / 4 | 0 |
| Separate state with tau network only | 3 / 4 | 0 |
| ChemBERTa | 3 / 4 | 0 |
| Tau and viability network | 3 / 4 | 0 |
| Separate ParticleGAN with CellGemma | 3 / 4 | 1 |
| Other indications | 3 / 4 | 1 |
| Study enrollment | 3 / 4 | 0 |
| Before cell profile with the same networks | 2 / 4 | 0 |
| CellGemma on separate ParticleGAN | 2 / 4 | 1 |
| CellGemma on joint ParticleGAN | 2 / 4 | 1 |
| CellGemma on measured state | 2 / 4 | 1 |
| CellGemma on reference state | 2 / 4 | 1 |
| CellGemma before cell profile | 2 / 4 | 0 |
| Measured state with CellGemma | 2 / 4 | 1 |
| Separate ParticleGAN | 2 / 4 | 0 |
| Measured change | 2 / 4 | 0 |

### COPD · retrieval of human genetic support

Direct disease GWAS evidence with Locus-to-Gene score at least 0.5. Retrospective target prioritization on Open Targets 26.09. No qualifying record counts as a retrieval miss. A hit cannot establish therapeutic benefit. [Source](research/treatment/human_targets/PROTOCOL.md) · [Registered lists](research/rounds/2026-12-12-risk-genes/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Joint ParticleGAN | 2 / 20 | 0 |
| Number of drugs | 2 / 20 | 0 |
| Separate ParticleGAN | 0 / 20 | 0 |
| Measured change | 0 / 20 | 0 |
| Empirical reconstruction | 0 / 20 | 0 |
| Reference expression | 0 / 20 | 0 |
| CellGemma residual | 0 / 20 | 0 |
| Separate ParticleGAN and CellGemma | 0 / 20 | 0 |

### COPD · ParticleGAN decision weights

Same RNA outcome as the family test. Opposition above 0.054239 at 24 h in A549 at 10 µM. Full precision in forecast.csv. Retrospective. One fixed set of 16 preferences per rule. Ten slots among 256 reserved drugs. Identical family holdout to the RNA test, no independent replication. [Source](research/treatment/mechanisms/SEARCH.md) · [Registered lists](research/rounds/2026-12-12-search/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| ParticleGAN 20 at 3000 | 4 / 10 | 0 |
| ParticleGAN 24 at 1200 | 4 / 10 | 0 |
| Elite mean | 4 / 10 | 0 |
| Measured state substitution | 4 / 10 | 0 |
| Three neighbors | 3 / 10 | 0 |
| ParticleGAN 20 at 750 | 3 / 10 | 0 |
| ParticleGAN 20 at 1200 | 3 / 10 | 0 |
| ParticleGAN 24 at 750 | 3 / 10 | 0 |
| State removed | 3 / 10 | 0 |
| Controller settings (seed 251) | 3 / 10 | 0 |
| Fingerprint | 2 / 10 | 0 |
| ParticleGAN 24 at 3000 | 2 / 10 | 0 |
| Fresh uniform | 2 / 10 | 0 |
| Gaussian | 2 / 10 | 0 |
| Controller settings | 2 / 10 | 0 |
| Gaussian (seed 251) | 2 / 10 | 0 |
| Linked with ParticleGAN | 1 / 10 | 0 |
| Linked with measured state | 1 / 10 | 0 |
| Restore variation | 1 / 10 | 0 |
| Initial draw (seed 251) | 1 / 10 | 0 |
| ParticleGAN 20 at 1200 (seed 251) | 1 / 10 | 0 |
| ParticleGAN 24 at 1200 (seed 251) | 1 / 10 | 0 |
| ParticleGAN 24 at 3000 (seed 251) | 1 / 10 | 0 |
| Restore variation (seed 251) | 1 / 10 | 0 |
| Measured state substitution (seed 251) | 1 / 10 | 0 |
| Combined chemistry | 0 / 10 | 0 |
| Initial draw | 0 / 10 | 0 |
| Supervised ridge | 0 / 10 | 0 |
| Development winner | 0 / 10 | 0 |
| ParticleGAN 20 at 750 (seed 251) | 0 / 10 | 0 |
| ParticleGAN 20 at 3000 (seed 251) | 0 / 10 | 0 |
| ParticleGAN 24 at 750 (seed 251) | 0 / 10 | 0 |
| Fresh uniform (seed 251) | 0 / 10 | 0 |
| Supervised ridge (seed 251) | 0 / 10 | 0 |
| Elite mean (seed 251) | 0 / 10 | 0 |
| State removed (seed 251) | 0 / 10 | 0 |
| Development winner (seed 251) | 0 / 10 | 0 |

### A549 tubulin response

Cellular tubulin EC50 at or below 300 nM. This tests transfer from enzyme assays. A positive result cannot establish activity in COPD donors. Retrospective export of ordered choices committed at 544b264 before scoring. [Source](research/treatment/hdac6/README.md) · [Registered lists](research/rounds/2026-12-12-tubulin-a549/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Measured enzyme | 0 / 5 | 0 |
| Three neighbors, potency | 0 / 5 | 0 |
| Trees, potency | 0 / 5 | 0 |
| Ridge, potency | 0 / 5 | 0 |
| Nearest selective hit | 0 / 5 | 0 |
| Three neighbors, selectivity | 0 / 5 | 0 |
| Trees, selectivity | 0 / 5 | 0 |
| Ridge, selectivity | 0 / 5 | 0 |

### BEAS-2B tubulin response

Cellular tubulin EC50 at or below 300 nM. This tests transfer from enzyme assays. A positive result cannot establish activity in COPD donors. Retrospective export of ordered choices committed at 544b264 before scoring. [Source](research/treatment/hdac6/README.md) · [Registered lists](research/rounds/2026-12-12-tubulin-beas-2b/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Three neighbors, potency | 1 / 5 | 0 |
| Trees, potency | 1 / 5 | 0 |
| Ridge, potency | 1 / 5 | 0 |
| Nearest selective hit | 1 / 5 | 0 |
| Three neighbors, selectivity | 1 / 5 | 0 |
| Ridge, selectivity | 1 / 5 | 0 |
| Measured enzyme | 0 / 5 | 0 |
| Trees, selectivity | 0 / 5 | 0 |

### COPD · Five more measurements

Four-day airway growth Z > 1.96 at 5 µM. Exploratory after seeing the five-slot results. Add a second list to the first five regression choices. Skip duplicates and fill to ten from the regression list. Same historical outcomes. [Source](research/treatment/feedback/within/COVERAGE.md) · [Registered lists](research/rounds/2026-12-13-coverage/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Ridge + Gaussian (251) | 3 / 10 | 0 |
| Supervised ridge | 2 / 10 | 0 |
| Initial measurement | 2 / 10 | 0 |
| Ridge + Initial measurement | 2 / 10 | 0 |
| Ridge + Fixed linked | 2 / 10 | 0 |
| Ridge + Half initial families, Supervised ridge | 2 / 10 | 0 |
| Ridge + Other assays, ParticleGAN | 2 / 10 | 0 |
| Ridge + Other assays, ParticleGAN controller settings | 2 / 10 | 0 |
| Ridge + Elite mean | 2 / 10 | 0 |
| Ridge + Initial draws | 2 / 10 | 0 |
| Ridge + Fresh uniform | 2 / 10 | 0 |
| Ridge + Gaussian | 2 / 10 | 0 |
| Ridge + Half initial families, Elite mean | 2 / 10 | 0 |
| Ridge + ParticleGAN within assay | 2 / 10 | 0 |
| Ridge + ParticleGAN within assay / no_state | 2 / 10 | 0 |
| Ridge + ParticleGAN within assay / no_early | 2 / 10 | 0 |
| Ridge + Game settings within assay | 2 / 10 | 0 |
| Ridge + Game settings within assay / no_state | 2 / 10 | 0 |
| Ridge + Game settings within assay / no_early | 2 / 10 | 0 |
| Ridge + Other assays, ParticleGAN (251) | 2 / 10 | 0 |
| Ridge + Other assays, ParticleGAN controller settings (251) | 2 / 10 | 0 |
| Ridge + Elite mean (251) | 2 / 10 | 0 |
| Ridge + Initial draws (251) | 2 / 10 | 0 |
| Ridge + Fresh uniform (251) | 2 / 10 | 0 |
| Ridge + Half initial families, Elite mean (251) | 2 / 10 | 0 |
| Ridge + ParticleGAN within assay (251) | 2 / 10 | 0 |
| Ridge + ParticleGAN within assay (251) / no_state | 2 / 10 | 0 |
| Ridge + ParticleGAN within assay (251) / no_early | 2 / 10 | 0 |
| Ridge + Game settings within assay (251) | 2 / 10 | 0 |
| Ridge + Game settings within assay (251) / no_state | 2 / 10 | 0 |
| Ridge + Game settings within assay (251) / no_early | 2 / 10 | 0 |

### COPD · Follow-up after an initial assay

Four-day airway growth Z > 1.96 at 5 µM. Retrospective. Five of 64 parents in 59 families. Fit on two other assays without overlapping families. Known historical results. Numerical failures omitted and recorded. [Source](research/treatment/feedback/PROTOCOL.md) · [Registered lists](research/rounds/2026-12-13-feedback/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Initial measurement | 2 / 5 | 0 |
| ParticleGAN | 2 / 5 | 0 |
| Elite mean | 2 / 5 | 0 |
| Supervised ridge | 2 / 5 | 0 |
| Refit without generated profiles | 2 / 5 | 0 |
| ParticleGAN (251) | 2 / 5 | 0 |
| Elite mean (251) | 2 / 5 | 0 |
| Supervised ridge (251) | 2 / 5 | 0 |
| Refit without generated profiles (251) | 2 / 5 | 0 |
| RNA preferences | 1 / 5 | 0 |
| Refit without initial measurement | 1 / 5 | 0 |
| Gaussian (251) | 1 / 5 | 0 |
| Fixed linked | 0 / 5 | 0 |
| Initial draws | 0 / 5 | 0 |
| Fresh uniform | 0 / 5 | 0 |
| Gaussian | 0 / 5 | 0 |
| ParticleGAN controller settings | 0 / 5 | 0 |
| RNA preferences (251) | 0 / 5 | 0 |
| Initial draws (251) | 0 / 5 | 0 |
| Fresh uniform (251) | 0 / 5 | 0 |
| ParticleGAN controller settings (251) | 0 / 5 | 0 |
| Refit without initial measurement (251) | 0 / 5 | 0 |

### COPD · Does regression need the neural forecasts?

Four-day airway growth Z > 1.96 at 5 µM. Historical diagnostic. Refit ridge on the same families after removing forecast groups. Ten slots, including a pair of rankings trained on full and smaller development sets. [Source](research/treatment/feedback/within/INPUTS.md) · [Registered lists](research/rounds/2026-12-13-inputs/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Initial measurement | 2 / 10 | 0 |
| Ridge / all forecasts | 2 / 10 | 0 |
| Smaller ridge / all forecasts | 2 / 10 | 0 |
| Paired ridge / all forecasts | 2 / 10 | 0 |
| Ridge / no generated profiles | 2 / 10 | 0 |
| Smaller ridge / no generated profiles | 2 / 10 | 0 |
| Paired ridge / no generated profiles | 2 / 10 | 0 |
| Ridge / no CellGemma | 2 / 10 | 0 |
| Smaller ridge / no CellGemma | 2 / 10 | 0 |
| Paired ridge / no CellGemma | 2 / 10 | 0 |
| Ridge / no neural forecasts | 2 / 10 | 0 |
| Smaller ridge / no neural forecasts | 2 / 10 | 0 |
| Paired ridge / no neural forecasts | 2 / 10 | 0 |

### COPD · Learn from the same assay

Four-day airway growth Z > 1.96 at 5 µM. Historical outcomes known. Choose five from 64 held parents in 59 families. Fit on 35, select on 16 from the same assay. Failed fits recorded separately. [Source](research/treatment/feedback/within/PROTOCOL.md) · [Registered lists](research/rounds/2026-12-13-within/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Gaussian (251) | 3 / 5 | 0 |
| Initial measurement | 2 / 5 | 0 |
| Supervised ridge | 2 / 5 | 0 |
| Half initial families, Supervised ridge | 2 / 5 | 0 |
| Other assays, ParticleGAN | 2 / 5 | 0 |
| Initial draws | 2 / 5 | 0 |
| Fresh uniform | 2 / 5 | 0 |
| Half initial families, Elite mean | 2 / 5 | 0 |
| ParticleGAN within assay / no_state | 2 / 5 | 0 |
| Other assays, ParticleGAN (251) | 2 / 5 | 0 |
| Elite mean (251) | 2 / 5 | 0 |
| Fresh uniform (251) | 2 / 5 | 0 |
| Half initial families, Elite mean (251) | 2 / 5 | 0 |
| ParticleGAN within assay (251) | 2 / 5 | 0 |
| ParticleGAN within assay (251) / no_state | 2 / 5 | 0 |
| ParticleGAN within assay (251) / no_early | 2 / 5 | 0 |
| Elite mean | 1 / 5 | 0 |
| ParticleGAN within assay | 1 / 5 | 0 |
| Initial draws (251) | 1 / 5 | 0 |
| Game settings within assay (251) / no_state | 1 / 5 | 0 |
| Fixed linked | 0 / 5 | 0 |
| Other assays, ParticleGAN controller settings | 0 / 5 | 0 |
| Gaussian | 0 / 5 | 0 |
| ParticleGAN within assay / no_early | 0 / 5 | 0 |
| Game settings within assay | 0 / 5 | 0 |
| Game settings within assay / no_state | 0 / 5 | 0 |
| Game settings within assay / no_early | 0 / 5 | 0 |
| Other assays, ParticleGAN controller settings (251) | 0 / 5 | 0 |
| Game settings within assay (251) | 0 / 5 | 0 |
| Game settings within assay (251) / no_early | 0 / 5 | 0 |

### COPD · predicting a missing concentration

Measured 24-hour RNA opposition in A549 above 0.062040 at the available lower level nearest 1 µM. Full precision in the freeze. Retrospective masking of 303 listed drugs. Every method sees the same 10 µM reading and chooses ten drugs to measure. These are single laboratory readings. [Source](research/treatment/levels/PROTOCOL.md) · [Registered lists](research/rounds/2026-12-15-levels/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Random search | 4 / 10 | 0 |
| Gaussian search | 4 / 10 | 0 |
| Fingerprint | 3 / 10 | 0 |
| Combined neighbors | 3 / 10 | 0 |
| Best component | 3 / 10 | 0 |
| Example mean repeat | 3 / 10 | 0 |
| Random search repeat | 3 / 10 | 0 |
| ParticleGAN repeat 300 | 3 / 10 | 0 |
| ParticleGAN repeat | 3 / 10 | 0 |
| Other cells | 2 / 10 | 0 |
| Change in other cells | 2 / 10 | 0 |
| Regression | 2 / 10 | 0 |
| Trees | 2 / 10 | 0 |
| ChemBERTa | 2 / 10 | 0 |
| CellGemma drug | 2 / 10 | 0 |
| CellGemma measured | 2 / 10 | 0 |
| CellGemma generated | 2 / 10 | 0 |
| Ridge stack | 2 / 10 | 0 |
| Stack without generated cells | 2 / 10 | 0 |
| Best initial | 2 / 10 | 0 |
| Example mean | 2 / 10 | 0 |
| ParticleGAN 300 | 2 / 10 | 0 |
| ParticleGAN 750 | 2 / 10 | 0 |
| ParticleGAN | 2 / 10 | 0 |
| Best initial repeat | 2 / 10 | 0 |
| Gaussian search repeat | 2 / 10 | 0 |
| Copy 10 µM | 1 / 10 | 0 |
| Dose trend | 1 / 10 | 0 |
| PC3 | 1 / 10 | 0 |
| ParticleGAN repeat 750 | 1 / 10 | 0 |
| Mean | 0 / 10 | 0 |
| MCF7 | 0 / 10 | 0 |
| Assay networks | 0 / 10 | 0 |

### COPD · finding listed medicines

Measured RNA opposition above 0.062040 at 24 hours in A549 at 10 µM. Full precision in freeze.json. Retrospective ranking of 440 listed drugs. All listed families excluded from fitting. Each method chooses ten. An RNA change alone cannot establish benefit. [Source](research/treatment/repurpose/PROTOCOL.md) · [Registered lists](research/rounds/2026-12-15-products/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Three neighbors | 4 / 10 | 0 |
| Fingerprint | 2 / 10 | 0 |
| CellGemma measured | 2 / 10 | 0 |
| CellGemma generated | 2 / 10 | 0 |
| Linked measured | 2 / 10 | 0 |
| Linked generated | 2 / 10 | 0 |
| MCF7 transfer | 2 / 10 | 0 |
| Joint transfer | 2 / 10 | 0 |
| Full measured | 2 / 10 | 0 |
| Full generated | 2 / 10 | 0 |
| ParticleGAN 300 | 2 / 10 | 0 |
| Gaussian search repeat | 2 / 10 | 0 |
| ParticleGAN 300 repeat | 2 / 10 | 0 |
| ChemBERTa | 1 / 10 | 0 |
| CellGemma drug | 1 / 10 | 0 |
| PC3 | 1 / 10 | 0 |
| MCF7 | 1 / 10 | 0 |
| PC3 transfer | 1 / 10 | 0 |
| Other cells | 1 / 10 | 0 |
| Regression | 1 / 10 | 0 |
| Regression without ParticleGAN | 1 / 10 | 0 |
| Example mean | 1 / 10 | 0 |
| Gaussian search | 1 / 10 | 0 |
| Random search | 1 / 10 | 0 |
| ParticleGAN 750 | 1 / 10 | 0 |
| ParticleGAN | 1 / 10 | 0 |
| Example mean repeat | 1 / 10 | 0 |
| Random search repeat | 1 / 10 | 0 |
| ParticleGAN 750 repeat | 1 / 10 | 0 |
| ParticleGAN repeat | 1 / 10 | 0 |
| Measured substitute | 1 / 10 | 0 |
| Measured substitute repeat | 1 / 10 | 0 |
| Assay networks | 0 / 10 | 0 |

### COPD · Prestwick cell measurement

Four-day airway growth signal above 1.96 in each of two donor columns at 5 µM. Retrospective. Ten choices per method among 268 compounds with archived gene predictions and a parent match. An earlier study used some of these compounds. This does not measure clinical benefit. [Source](research/treatment/cell_checks/PLAN.md) · [Registered lists](research/rounds/2026-12-16-cells-prestwick/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Fingerprint | 1 / 10 | 0 |
| Three neighbors | 1 / 10 | 0 |
| PC3 | 1 / 10 | 0 |
| Other cells | 1 / 10 | 0 |
| Regression | 1 / 10 | 0 |
| Regression without ParticleGAN | 1 / 10 | 0 |
| Example mean | 1 / 10 | 0 |
| Gaussian search | 1 / 10 | 0 |
| Random search | 1 / 10 | 0 |
| ParticleGAN 300 | 1 / 10 | 0 |
| Example mean repeat | 1 / 10 | 0 |
| Random search repeat | 1 / 10 | 0 |
| ParticleGAN 750 repeat | 1 / 10 | 0 |
| ParticleGAN repeat | 1 / 10 | 0 |
| Measured substitute repeat | 1 / 10 | 0 |
| ChemBERTa | 0 / 10 | 0 |
| Assay networks | 0 / 10 | 0 |
| CellGemma drug | 0 / 10 | 0 |
| CellGemma measured | 0 / 10 | 0 |
| CellGemma generated | 0 / 10 | 0 |
| Linked measured | 0 / 10 | 0 |
| Linked generated | 0 / 10 | 0 |
| MCF7 | 0 / 10 | 0 |
| PC3 transfer | 0 / 10 | 0 |
| MCF7 transfer | 0 / 10 | 0 |
| Joint transfer | 0 / 10 | 0 |
| Full measured | 0 / 10 | 0 |
| Full generated | 0 / 10 | 0 |
| ParticleGAN 750 | 0 / 10 | 0 |
| ParticleGAN | 0 / 10 | 0 |
| Gaussian search repeat | 0 / 10 | 0 |
| ParticleGAN 300 repeat | 0 / 10 | 0 |
| Measured substitute | 0 / 10 | 0 |

### Can a flagged bone sample predict a passing plate?

A hit means the gene score on other plates passed the target for one concentration. It cannot establish benefit in people. Each method chose ten of 73 medicines within the estimated blood range. We held out chemical families. Reordered runs and precision checks are diagnostics. [Source](research/treatment/flagged_samples/PLAN.md) · [Registered lists](research/rounds/2026-12-16-flag-bone/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Mean | 0 / 10 | 0 |
| Technical | 0 / 10 | 0 |
| Flagged | 0 / 10 | 0 |
| Solvent | 0 / 10 | 0 |
| Linear | 0 / 10 | 0 |
| Ridge | 0 / 10 | 0 |
| Trees | 0 / 10 | 0 |
| RNA | 0 / 10 | 0 |
| Fingerprint | 0 / 10 | 0 |
| ChemBERTa | 0 / 10 | 0 |
| Assays | 0 / 10 | 0 |
| Drug context | 0 / 10 | 0 |
| CellGemma | 0 / 10 | 0 |
| Generated linear | 0 / 10 | 0 |
| Generated context | 0 / 10 | 0 |
| All kernels | 0 / 10 | 0 |
| Best component | 0 / 10 | 0 |
| Uniform | 0 / 10 | 0 |
| Stack without generated | 0 / 10 | 0 |
| Stack | 0 / 10 | 0 |
| Example mean | 0 / 10 | 0 |
| Gaussian 300 | 0 / 10 | 0 |
| Gaussian 750 | 0 / 10 | 0 |
| Gaussian | 0 / 10 | 0 |
| Initial | 0 / 10 | 0 |
| Precision check 300 | 0 / 10 | 0 |
| Precision check 750 | 0 / 10 | 0 |
| Precision check | 0 / 10 | 0 |
| Random 300 | 0 / 10 | 0 |
| Random 750 | 0 / 10 | 0 |
| Random | 0 / 10 | 0 |
| Reordered 300 | 0 / 10 | 0 |
| Reordered 750 | 0 / 10 | 0 |
| Reordered | 0 / 10 | 0 |
| Example mean repeat | 0 / 10 | 0 |
| Gaussian repeat 300 | 0 / 10 | 0 |
| Gaussian repeat 750 | 0 / 10 | 0 |
| Gaussian repeat | 0 / 10 | 0 |
| Initial repeat | 0 / 10 | 0 |
| ParticleGAN repeat 300 | 0 / 10 | 0 |
| Precision check repeat 300 | 0 / 10 | 0 |
| Precision check repeat 750 | 0 / 10 | 0 |
| Precision check repeat | 0 / 10 | 0 |
| Random repeat 300 | 0 / 10 | 0 |
| Random repeat 750 | 0 / 10 | 0 |
| Random repeat | 0 / 10 | 0 |
| Reordered repeat 300 | 0 / 10 | 0 |
| Reordered repeat 750 | 0 / 10 | 0 |
| Reordered repeat | 0 / 10 | 0 |

### Can a flagged lung sample predict a passing plate?

A hit means the gene score on other plates passed the target for one concentration. It cannot establish benefit in people. Each method chose ten of 138 medicines within the estimated blood range. We held out chemical families. Reordered runs and precision checks are diagnostics. [Source](research/treatment/flagged_samples/PLAN.md) · [Registered lists](research/rounds/2026-12-16-flag-lung/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Drug context | 1 / 10 | 0 |
| CellGemma | 1 / 10 | 0 |
| Generated context | 1 / 10 | 0 |
| All kernels | 1 / 10 | 0 |
| ParticleGAN repeat 300 | 1 / 10 | 0 |
| Precision check repeat 300 | 1 / 10 | 0 |
| Precision check repeat | 1 / 10 | 0 |
| Mean | 0 / 10 | 0 |
| Technical | 0 / 10 | 0 |
| Flagged | 0 / 10 | 0 |
| Solvent | 0 / 10 | 0 |
| Linear | 0 / 10 | 0 |
| Ridge | 0 / 10 | 0 |
| Trees | 0 / 10 | 0 |
| RNA | 0 / 10 | 0 |
| Fingerprint | 0 / 10 | 0 |
| ChemBERTa | 0 / 10 | 0 |
| Assays | 0 / 10 | 0 |
| Generated linear | 0 / 10 | 0 |
| Best component | 0 / 10 | 0 |
| Uniform | 0 / 10 | 0 |
| Stack without generated | 0 / 10 | 0 |
| Stack | 0 / 10 | 0 |
| Example mean | 0 / 10 | 0 |
| Gaussian 300 | 0 / 10 | 0 |
| Gaussian 750 | 0 / 10 | 0 |
| Gaussian | 0 / 10 | 0 |
| Initial | 0 / 10 | 0 |
| Precision check 300 | 0 / 10 | 0 |
| Precision check 750 | 0 / 10 | 0 |
| Precision check | 0 / 10 | 0 |
| Random 300 | 0 / 10 | 0 |
| Random 750 | 0 / 10 | 0 |
| Random | 0 / 10 | 0 |
| Reordered 300 | 0 / 10 | 0 |
| Reordered 750 | 0 / 10 | 0 |
| Reordered | 0 / 10 | 0 |
| Example mean repeat | 0 / 10 | 0 |
| Gaussian repeat 300 | 0 / 10 | 0 |
| Gaussian repeat 750 | 0 / 10 | 0 |
| Gaussian repeat | 0 / 10 | 0 |
| Initial repeat | 0 / 10 | 0 |
| Precision check repeat 750 | 0 / 10 | 0 |
| Random repeat 300 | 0 / 10 | 0 |
| Random repeat 750 | 0 / 10 | 0 |
| Random repeat | 0 / 10 | 0 |
| Reordered repeat 300 | 0 / 10 | 0 |
| Reordered repeat 750 | 0 / 10 | 0 |
| Reordered repeat | 0 / 10 | 0 |

### Can we spot growth warnings in another lab? NCI and CTRP

A hit means the other lab’s median signal was below 80% of control when the preferred PRISM run was at least 80%. A high count finds problems, not treatments. Each list names ten of 104 held medicines, one level each. These same cross-project results appear in all three reports. The reordered run is a diagnostic. [Source](research/treatment/growth_transfer/PLAN.md) · [Registered lists](research/rounds/2026-12-16-growth/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Fingerprint | 10 / 10 | 0 |
| Assay networks | 10 / 10 | 0 |
| CellGemma measured | 10 / 10 | 0 |
| CellGemma generated | 10 / 10 | 0 |
| All representations | 10 / 10 | 0 |
| Uniform | 10 / 10 | 0 |
| Stack without generated | 10 / 10 | 0 |
| Initial | 10 / 10 | 0 |
| Example mean | 10 / 10 | 0 |
| Random search 300 | 10 / 10 | 0 |
| Gaussian search 300 | 10 / 10 | 0 |
| Random search | 10 / 10 | 0 |
| Gaussian search | 10 / 10 | 0 |
| Reordered diagnostic 300 | 10 / 10 | 0 |
| Reordered diagnostic 750 | 10 / 10 | 0 |
| Reordered diagnostic | 10 / 10 | 0 |
| Initial repeat | 10 / 10 | 0 |
| Example mean repeat | 10 / 10 | 0 |
| Random search repeat 300 | 10 / 10 | 0 |
| Gaussian search repeat 300 | 10 / 10 | 0 |
| Gaussian search repeat | 10 / 10 | 0 |
| ParticleGAN repeat 300 | 10 / 10 | 0 |
| ParticleGAN repeat 750 | 10 / 10 | 0 |
| ParticleGAN repeat | 10 / 10 | 0 |
| Distribution | 9 / 10 | 0 |
| Curve | 9 / 10 | 0 |
| Trees | 9 / 10 | 0 |
| ChemBERTa | 9 / 10 | 0 |
| CellGemma drug | 9 / 10 | 0 |
| Best component | 9 / 10 | 0 |
| Stack | 9 / 10 | 0 |
| Random search 750 | 9 / 10 | 0 |
| Gaussian search 750 | 9 / 10 | 0 |
| Random search repeat 750 | 9 / 10 | 0 |
| Gaussian search repeat 750 | 9 / 10 | 0 |
| Random search repeat | 9 / 10 | 0 |
| Ridge | 8 / 10 | 0 |
| Fraction low | 6 / 10 | 0 |
| Concentration | 4 / 10 | 0 |
| Concentration and source | 4 / 10 | 0 |
| Median | 4 / 10 | 0 |
| Highest level | 4 / 10 | 0 |
| Lowest PRISM median | 4 / 10 | 0 |
| Prevalence | 0 / 10 | 0 |

### COPD · Airway ion transport

Active at 7.58 µM and at least 8% in both CFTR measurements in cells with F508del. Retrospective, exact matches. Ten choices per method from 163 previously scored drugs. The models predicted gene changes. This test measures a different property. It cannot show a health benefit. [Source](research/treatment/original_screens/PLAN.md) · [Registered lists](research/rounds/2026-12-16-library-airway/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Fingerprint | 0 / 10 | 1 |
| Three neighbors | 0 / 10 | 0 |
| ChemBERTa | 0 / 10 | 0 |
| Assay networks | 0 / 10 | 0 |
| CellGemma drug | 0 / 10 | 0 |
| CellGemma measured | 0 / 10 | 0 |
| CellGemma generated | 0 / 10 | 0 |
| Linked measured | 0 / 10 | 1 |
| Linked generated | 0 / 10 | 1 |
| PC3 | 0 / 10 | 0 |
| MCF7 | 0 / 10 | 0 |
| PC3 transfer | 0 / 10 | 1 |
| MCF7 transfer | 0 / 10 | 0 |
| Joint transfer | 0 / 10 | 0 |
| Full measured | 0 / 10 | 0 |
| Full generated | 0 / 10 | 0 |
| Other cells | 0 / 10 | 0 |
| Regression | 0 / 10 | 0 |
| Regression without ParticleGAN | 0 / 10 | 0 |
| Example mean | 0 / 10 | 0 |
| Gaussian search | 0 / 10 | 0 |
| Random search | 0 / 10 | 0 |
| ParticleGAN 300 | 0 / 10 | 0 |
| ParticleGAN 750 | 0 / 10 | 0 |
| ParticleGAN | 0 / 10 | 0 |
| Example mean repeat | 0 / 10 | 0 |
| Gaussian search repeat | 0 / 10 | 0 |
| Random search repeat | 0 / 10 | 0 |
| ParticleGAN 300 repeat | 0 / 10 | 1 |
| ParticleGAN 750 repeat | 0 / 10 | 0 |
| ParticleGAN repeat | 0 / 10 | 0 |
| Measured substitute | 0 / 10 | 0 |
| Measured substitute repeat | 0 / 10 | 0 |

### COPD · CFTR production

Active in the HeLa CFTR production screen. Retrospective, exact matches. Ten choices per method from 329 previously scored drugs. The models predicted gene changes. This test measures a different property. It cannot show a health benefit. [Source](research/treatment/original_screens/PLAN.md) · [Registered lists](research/rounds/2026-12-16-library-quantity/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Fingerprint | 0 / 10 | 0 |
| Three neighbors | 0 / 10 | 0 |
| ChemBERTa | 0 / 10 | 0 |
| Assay networks | 0 / 10 | 1 |
| CellGemma drug | 0 / 10 | 0 |
| CellGemma measured | 0 / 10 | 0 |
| CellGemma generated | 0 / 10 | 0 |
| Linked measured | 0 / 10 | 0 |
| Linked generated | 0 / 10 | 0 |
| PC3 | 0 / 10 | 1 |
| MCF7 | 0 / 10 | 0 |
| PC3 transfer | 0 / 10 | 0 |
| MCF7 transfer | 0 / 10 | 0 |
| Joint transfer | 0 / 10 | 1 |
| Full measured | 0 / 10 | 0 |
| Full generated | 0 / 10 | 0 |
| Other cells | 0 / 10 | 1 |
| Regression | 0 / 10 | 1 |
| Regression without ParticleGAN | 0 / 10 | 1 |
| Example mean | 0 / 10 | 1 |
| Gaussian search | 0 / 10 | 0 |
| Random search | 0 / 10 | 1 |
| ParticleGAN 300 | 0 / 10 | 1 |
| ParticleGAN 750 | 0 / 10 | 0 |
| ParticleGAN | 0 / 10 | 0 |
| Example mean repeat | 0 / 10 | 1 |
| Gaussian search repeat | 0 / 10 | 0 |
| Random search repeat | 0 / 10 | 0 |
| ParticleGAN 300 repeat | 0 / 10 | 0 |
| ParticleGAN 750 repeat | 0 / 10 | 1 |
| ParticleGAN repeat | 0 / 10 | 1 |
| Measured substitute | 0 / 10 | 0 |
| Measured substitute repeat | 0 / 10 | 1 |

### COPD · choosing by paired comparisons (History)

At 10 µM in A549 at 24 hours, the first plate and the other plates together must each clear the existing gene threshold. Retrospective. Ten picks from 297 compounds outside the product lists. Same cell, chemical family exclusions and held material rules. No measurement here demonstrates a treatment effect. [Source](research/treatment/plate_order/PLAN.md) · [Registered lists](research/rounds/2026-12-16-order-history/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Fingerprint | 0 / 10 | 0 |
| Three neighbors | 0 / 10 | 0 |
| ChemBERTa | 0 / 10 | 0 |
| Assay networks | 0 / 10 | 0 |
| CellGemma drug | 0 / 10 | 0 |
| CellGemma measured | 0 / 10 | 0 |
| CellGemma generated | 0 / 10 | 0 |
| Linked measured | 0 / 10 | 0 |
| Linked generated | 0 / 10 | 0 |
| PC3 | 0 / 10 | 0 |
| MCF7 | 0 / 10 | 0 |
| PC3 transfer | 0 / 10 | 0 |
| MCF7 transfer | 0 / 10 | 0 |
| Joint transfer | 0 / 10 | 0 |
| Full measured | 0 / 10 | 0 |
| Full generated | 0 / 10 | 0 |
| Other cells | 0 / 10 | 0 |
| Regression | 0 / 10 | 0 |
| Regression without ParticleGAN | 0 / 10 | 0 |
| Example mean | 0 / 10 | 0 |
| Gaussian search | 0 / 10 | 0 |
| Random search | 0 / 10 | 0 |
| ParticleGAN 300 | 0 / 10 | 0 |
| ParticleGAN 750 | 0 / 10 | 0 |
| ParticleGAN | 0 / 10 | 0 |
| Example mean repeat | 0 / 10 | 0 |
| Gaussian search repeat | 0 / 10 | 0 |
| Random search repeat | 0 / 10 | 0 |
| ParticleGAN 300 repeat | 0 / 10 | 0 |
| ParticleGAN 750 repeat | 0 / 10 | 0 |
| ParticleGAN repeat | 0 / 10 | 0 |
| Measured substitute | 0 / 10 | 0 |
| Measured substitute repeat | 0 / 10 | 0 |
| Constant | 0 / 10 | 0 |
| Best input for pairs | 0 / 10 | 0 |
| Average for pairs | 0 / 10 | 0 |
| Ridge for pairs | 0 / 10 | 0 |
| Pair search initial | 0 / 10 | 0 |
| Pair example mean | 0 / 10 | 0 |
| Pair Gaussian | 0 / 10 | 0 |
| Pair random | 0 / 10 | 0 |
| ParticleGAN for pairs reversed 300 | 0 / 10 | 0 |
| ParticleGAN for pairs reversed 750 | 0 / 10 | 0 |
| ParticleGAN for pairs reversed | 0 / 10 | 0 |
| Pair measured substitute reversed | 0 / 10 | 0 |
| Pair without other cells reversed | 0 / 10 | 0 |
| Pair search initial repeat | 0 / 10 | 0 |
| Pair example mean repeat | 0 / 10 | 0 |
| Pair Gaussian repeat | 0 / 10 | 0 |
| Pair random repeat | 0 / 10 | 0 |
| ParticleGAN for pairs repeat reversed 300 | 0 / 10 | 0 |
| ParticleGAN for pairs repeat reversed 750 | 0 / 10 | 0 |
| ParticleGAN for pairs repeat reversed | 0 / 10 | 0 |
| Pair measured substitute repeat reversed | 0 / 10 | 0 |
| Pair without other cells repeat reversed | 0 / 10 | 0 |

### COPD · choosing by paired comparisons (Lower)

At the highest repeated predicted level per drug between 0.01 and 5 µM in A549 at 24 hours, the first plate and the other plates together must each clear the existing gene threshold. Retrospective. Ten picks from 260 listed medicines. Same cell, chemical family exclusions and held material rules. No measurement here demonstrates a treatment effect. Every method can see the 10 µM response. [Source](research/treatment/plate_order/PLAN.md) · [Registered lists](research/rounds/2026-12-16-order-lower/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Mean | 0 / 10 | 0 |
| Copy 10 µM | 0 / 10 | 0 |
| Dose trend | 0 / 10 | 0 |
| Other cells | 0 / 10 | 0 |
| PC3 | 0 / 10 | 0 |
| MCF7 | 0 / 10 | 0 |
| Change in other cells | 0 / 10 | 0 |
| Regression | 0 / 10 | 0 |
| Trees | 0 / 10 | 0 |
| Fingerprint | 0 / 10 | 0 |
| ChemBERTa | 0 / 10 | 0 |
| Assay networks | 0 / 10 | 0 |
| CellGemma drug | 0 / 10 | 0 |
| CellGemma measured | 0 / 10 | 0 |
| CellGemma generated | 0 / 10 | 0 |
| Combined neighbors | 0 / 10 | 0 |
| Best component | 0 / 10 | 0 |
| Ridge stack | 0 / 10 | 0 |
| Stack without generated cells | 0 / 10 | 0 |
| Best initial | 0 / 10 | 0 |
| Example mean | 0 / 10 | 0 |
| Random search | 0 / 10 | 0 |
| Gaussian search | 0 / 10 | 0 |
| ParticleGAN 300 | 0 / 10 | 0 |
| ParticleGAN 750 | 0 / 10 | 0 |
| ParticleGAN | 0 / 10 | 0 |
| Best initial repeat | 0 / 10 | 0 |
| Example mean repeat | 0 / 10 | 0 |
| Random search repeat | 0 / 10 | 0 |
| Gaussian search repeat | 0 / 10 | 0 |
| ParticleGAN repeat 300 | 0 / 10 | 0 |
| ParticleGAN repeat 750 | 0 / 10 | 0 |
| ParticleGAN repeat | 0 / 10 | 0 |
| Constant | 0 / 10 | 0 |
| Best input for pairs | 0 / 10 | 0 |
| Average for pairs | 0 / 10 | 0 |
| Ridge for pairs | 0 / 10 | 0 |
| Pair search initial | 0 / 10 | 0 |
| Pair example mean | 0 / 10 | 0 |
| Pair Gaussian | 0 / 10 | 0 |
| Pair random | 0 / 10 | 0 |
| ParticleGAN for pairs 300 | 0 / 10 | 0 |
| ParticleGAN for pairs 750 | 0 / 10 | 0 |
| ParticleGAN for pairs | 0 / 10 | 0 |
| Pair measured substitute | 0 / 10 | 0 |
| Pair without other cells | 0 / 10 | 0 |
| Pair search initial repeat | 0 / 10 | 0 |
| Pair example mean repeat | 0 / 10 | 0 |
| Pair Gaussian repeat | 0 / 10 | 0 |
| Pair random repeat | 0 / 10 | 0 |
| ParticleGAN for pairs repeat 300 | 0 / 10 | 0 |
| ParticleGAN for pairs repeat 750 | 0 / 10 | 0 |
| ParticleGAN for pairs repeat | 0 / 10 | 0 |
| Pair measured substitute repeat | 0 / 10 | 0 |
| Pair without other cells repeat | 0 / 10 | 0 |

### COPD · choosing by paired comparisons (10 µM)

At 10 µM in A549 at 24 hours, the first plate and the other plates together must each clear the existing gene threshold. Retrospective. Ten picks from 428 listed medicines. Same cell, chemical family exclusions and held material rules. No measurement here demonstrates a treatment effect. [Source](research/treatment/plate_order/PLAN.md) · [Registered lists](research/rounds/2026-12-16-order-ten/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| PC3 | 1 / 10 | 0 |
| MCF7 | 1 / 10 | 0 |
| MCF7 transfer | 1 / 10 | 0 |
| Joint transfer | 1 / 10 | 0 |
| Full measured | 1 / 10 | 0 |
| Full generated | 1 / 10 | 0 |
| Other cells | 1 / 10 | 0 |
| Regression | 1 / 10 | 0 |
| Regression without ParticleGAN | 1 / 10 | 0 |
| Example mean | 1 / 10 | 0 |
| Gaussian search | 1 / 10 | 0 |
| Random search | 1 / 10 | 0 |
| ParticleGAN 300 | 1 / 10 | 0 |
| Example mean repeat | 1 / 10 | 0 |
| Gaussian search repeat | 1 / 10 | 0 |
| Random search repeat | 1 / 10 | 0 |
| ParticleGAN 750 repeat | 1 / 10 | 0 |
| ParticleGAN repeat | 1 / 10 | 0 |
| Measured substitute repeat | 1 / 10 | 0 |
| Best input for pairs | 1 / 10 | 0 |
| Ridge for pairs | 1 / 10 | 0 |
| Pair search initial | 1 / 10 | 0 |
| Pair example mean | 1 / 10 | 0 |
| Pair Gaussian | 1 / 10 | 0 |
| Pair random | 1 / 10 | 0 |
| ParticleGAN for pairs reversed 300 | 1 / 10 | 0 |
| ParticleGAN for pairs reversed 750 | 1 / 10 | 0 |
| ParticleGAN for pairs reversed | 1 / 10 | 0 |
| Pair measured substitute reversed | 1 / 10 | 0 |
| Pair search initial repeat | 1 / 10 | 0 |
| Pair example mean repeat | 1 / 10 | 0 |
| Pair Gaussian repeat | 1 / 10 | 0 |
| Pair random repeat | 1 / 10 | 0 |
| ParticleGAN for pairs repeat reversed 300 | 1 / 10 | 0 |
| ParticleGAN for pairs repeat reversed 750 | 1 / 10 | 0 |
| ParticleGAN for pairs repeat reversed | 1 / 10 | 0 |
| Pair measured substitute repeat reversed | 1 / 10 | 0 |
| Fingerprint | 0 / 10 | 0 |
| Three neighbors | 0 / 10 | 0 |
| ChemBERTa | 0 / 10 | 0 |
| Assay networks | 0 / 10 | 0 |
| CellGemma drug | 0 / 10 | 0 |
| CellGemma measured | 0 / 10 | 0 |
| CellGemma generated | 0 / 10 | 0 |
| Linked measured | 0 / 10 | 0 |
| Linked generated | 0 / 10 | 0 |
| PC3 transfer | 0 / 10 | 0 |
| ParticleGAN 750 | 0 / 10 | 0 |
| ParticleGAN | 0 / 10 | 0 |
| ParticleGAN 300 repeat | 0 / 10 | 0 |
| Measured substitute | 0 / 10 | 0 |
| Constant | 0 / 10 | 0 |
| Average for pairs | 0 / 10 | 0 |
| Pair without other cells reversed | 0 / 10 | 0 |
| Pair without other cells repeat reversed | 0 / 10 | 0 |

### COPD · did the gene response repeat?

At 10 µM in A549 after 24 hours, the first plate and the remaining plates together must each clear the gene threshold. Retrospective comparison of 428 medicines with at least two usable plates. Frozen scores from the listed-drug search. Repeats in the same lab do not establish benefit in people. [Source](research/treatment/shared_tests/PLAN.md) · [Registered lists](research/rounds/2026-12-16-repeat/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| PC3 | 1 / 10 | 0 |
| MCF7 | 1 / 10 | 0 |
| MCF7 transfer | 1 / 10 | 0 |
| Joint transfer | 1 / 10 | 0 |
| Full measured | 1 / 10 | 0 |
| Full generated | 1 / 10 | 0 |
| Other cells | 1 / 10 | 0 |
| Regression | 1 / 10 | 0 |
| Regression without ParticleGAN | 1 / 10 | 0 |
| Example mean | 1 / 10 | 0 |
| Gaussian search | 1 / 10 | 0 |
| Random search | 1 / 10 | 0 |
| ParticleGAN 300 | 1 / 10 | 0 |
| Example mean repeat | 1 / 10 | 0 |
| Gaussian search repeat | 1 / 10 | 0 |
| Random search repeat | 1 / 10 | 0 |
| ParticleGAN 750 repeat | 1 / 10 | 0 |
| ParticleGAN repeat | 1 / 10 | 0 |
| Measured substitute repeat | 1 / 10 | 0 |
| Fingerprint | 0 / 10 | 0 |
| Three neighbors | 0 / 10 | 0 |
| ChemBERTa | 0 / 10 | 0 |
| Assay networks | 0 / 10 | 0 |
| CellGemma drug | 0 / 10 | 0 |
| CellGemma measured | 0 / 10 | 0 |
| CellGemma generated | 0 / 10 | 0 |
| Linked measured | 0 / 10 | 0 |
| Linked generated | 0 / 10 | 0 |
| PC3 transfer | 0 / 10 | 0 |
| ParticleGAN 750 | 0 / 10 | 0 |
| ParticleGAN | 0 / 10 | 0 |
| ParticleGAN 300 repeat | 0 / 10 | 0 |
| Measured substitute | 0 / 10 | 0 |

### Can we spot growth warnings in another lab? Sanger

A hit means the other lab’s median signal was below 80% of control when the preferred PRISM run was at least 80%. A high count finds problems, not treatments. Each list names ten of 34 held medicines, one level each. These same cross-project results appear in all three reports. The reordered run is a diagnostic. [Source](research/treatment/growth_transfer/PLAN.md) · [Registered lists](research/rounds/2026-12-16-sanger/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| All representations | 10 / 10 | 0 |
| ChemBERTa | 8 / 10 | 0 |
| Uniform | 8 / 10 | 0 |
| Initial | 8 / 10 | 0 |
| Random search | 8 / 10 | 0 |
| Reordered diagnostic 300 | 8 / 10 | 0 |
| Example mean repeat | 8 / 10 | 0 |
| Gaussian search repeat 300 | 8 / 10 | 0 |
| ParticleGAN repeat | 8 / 10 | 0 |
| Distribution | 7 / 10 | 0 |
| Curve | 7 / 10 | 0 |
| Ridge | 7 / 10 | 0 |
| Assay networks | 7 / 10 | 0 |
| CellGemma drug | 7 / 10 | 0 |
| CellGemma measured | 7 / 10 | 0 |
| CellGemma generated | 7 / 10 | 0 |
| Example mean | 7 / 10 | 0 |
| Random search 300 | 7 / 10 | 0 |
| Gaussian search 750 | 7 / 10 | 0 |
| Gaussian search | 7 / 10 | 0 |
| Reordered diagnostic 750 | 7 / 10 | 0 |
| Reordered diagnostic | 7 / 10 | 0 |
| Random search repeat 300 | 7 / 10 | 0 |
| Random search repeat 750 | 7 / 10 | 0 |
| ParticleGAN repeat 300 | 7 / 10 | 0 |
| Fingerprint | 6 / 10 | 0 |
| Stack | 6 / 10 | 0 |
| Gaussian search 300 | 6 / 10 | 0 |
| Random search 750 | 6 / 10 | 0 |
| Initial repeat | 6 / 10 | 0 |
| Gaussian search repeat 750 | 6 / 10 | 0 |
| Random search repeat | 6 / 10 | 0 |
| Gaussian search repeat | 6 / 10 | 0 |
| ParticleGAN repeat 750 | 6 / 10 | 0 |
| Fraction low | 5 / 10 | 0 |
| Stack without generated | 5 / 10 | 0 |
| Concentration | 4 / 10 | 0 |
| Concentration and source | 4 / 10 | 0 |
| Highest level | 4 / 10 | 0 |
| Median | 3 / 10 | 0 |
| Trees | 3 / 10 | 0 |
| Best component | 3 / 10 | 0 |
| Lowest PRISM median | 3 / 10 | 0 |
| Prevalence | 0 / 10 | 0 |

### COPD · beyond two product directories

First and remaining plates both exceed the gene cutoff at 10 µM after 24 hours in A549. Missing or held repeats remain unknown. Retrospective. Ten picks per method among 305 previously ranked compounds with a catalog approval history but no product match in the two databases. This does not test current supply or clinical benefit. [Source](research/treatment/wider_plates/PLAN.md) · [Registered lists](research/rounds/2026-12-16-wider/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Fingerprint | 0 / 10 | 1 |
| Three neighbors | 0 / 10 | 0 |
| ChemBERTa | 0 / 10 | 1 |
| Assay networks | 0 / 10 | 0 |
| CellGemma drug | 0 / 10 | 1 |
| CellGemma measured | 0 / 10 | 0 |
| CellGemma generated | 0 / 10 | 0 |
| Linked measured | 0 / 10 | 0 |
| Linked generated | 0 / 10 | 0 |
| PC3 | 0 / 10 | 0 |
| MCF7 | 0 / 10 | 0 |
| PC3 transfer | 0 / 10 | 0 |
| MCF7 transfer | 0 / 10 | 0 |
| Joint transfer | 0 / 10 | 0 |
| Full measured | 0 / 10 | 0 |
| Full generated | 0 / 10 | 0 |
| Other cells | 0 / 10 | 0 |
| Regression | 0 / 10 | 0 |
| Regression without ParticleGAN | 0 / 10 | 0 |
| Example mean | 0 / 10 | 0 |
| Gaussian search | 0 / 10 | 0 |
| Random search | 0 / 10 | 0 |
| ParticleGAN 300 | 0 / 10 | 0 |
| ParticleGAN 750 | 0 / 10 | 0 |
| ParticleGAN | 0 / 10 | 0 |
| Example mean repeat | 0 / 10 | 0 |
| Gaussian search repeat | 0 / 10 | 0 |
| Random search repeat | 0 / 10 | 0 |
| ParticleGAN 300 repeat | 0 / 10 | 0 |
| ParticleGAN 750 repeat | 0 / 10 | 0 |
| ParticleGAN repeat | 0 / 10 | 0 |
| Measured substitute | 0 / 10 | 0 |
| Measured substitute repeat | 0 / 10 | 0 |

### COPD · ranking by cell response at two levels

The first plate and the remaining plates together must each clear the earlier direct gene threshold at both levels in A549 at 24 hours. Historical replay of ten choices among 108 medicines with two repeated levels inside the blood estimate. Whole drug families held out. Cell response replaces concentration as a predictor. No treatment inference. [Source](research/rounds/2026-12-17-cell-responses/PROTOCOL.md) · [Registered lists](research/rounds/2026-12-17-cell-responses/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Centered Direct ridge | 0 / 10 | 0 |
| Centered Full ridge | 0 / 10 | 0 |
| Centered ParticleGAN 22 | 0 / 10 | 0 |
| Centered ParticleGAN 251 | 0 / 10 | 0 |
| Direct ridge | 0 / 10 | 0 |
| Direct ridge 25% | 0 / 10 | 0 |
| Direct ridge 50% | 0 / 10 | 0 |
| Direct ridge 75% | 0 / 10 | 0 |
| Direct swap 22 | 0 / 10 | 0 |
| Direct swap 251 | 0 / 10 | 0 |
| Example mean 22 | 0 / 10 | 0 |
| Example mean 251 | 0 / 10 | 0 |
| Full ridge | 0 / 10 | 0 |
| Full ridge 25% | 0 / 10 | 0 |
| Full ridge 50% | 0 / 10 | 0 |
| Full ridge 75% | 0 / 10 | 0 |
| Gaussian 22 | 0 / 10 | 0 |
| Gaussian 251 | 0 / 10 | 0 |
| Higher response | 0 / 10 | 0 |
| Lower response | 0 / 10 | 0 |
| Mean | 0 / 10 | 0 |
| Median | 0 / 10 | 0 |
| Old Direct ridge | 0 / 10 | 0 |
| Old Full ridge | 0 / 10 | 0 |
| Old Mean | 0 / 10 | 0 |
| Old Median | 0 / 10 | 0 |
| Old ParticleGAN 22 | 0 / 10 | 0 |
| Old ParticleGAN 251 | 0 / 10 | 0 |
| ParticleGAN 22 | 0 / 10 | 0 |
| ParticleGAN 251 | 0 / 10 | 0 |
| Starting examples 22 | 0 / 10 | 0 |
| Starting examples 251 | 0 / 10 | 0 |
| Step 300 22 | 0 / 10 | 0 |
| Step 300 251 | 0 / 10 | 0 |
| Step 750 22 | 0 / 10 | 0 |
| Step 750 251 | 0 / 10 | 0 |
| Uniform 22 | 0 / 10 | 0 |
| Uniform 251 | 0 / 10 | 0 |
| Weaker median | 0 / 10 | 0 |

### Can lung tissue scores identify airway growth?

Growth Z above 1.96 at the single selected exposure. Retrospective. Same 87 compounds for every method, with five slots each. Historical outcomes. Cell tests only. [Source](research/treatment/drug_readouts/PLAN.md) · [Registered lists](research/rounds/2026-12-17-drug-readouts/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Tissue + CellGemma + ParticleGAN | 2 / 5 | 0 |
| Chemistry + RNA | 1 / 5 | 0 |
| RNA | 1 / 5 | 0 |
| RNA + measured cells | 1 / 5 | 0 |
| RNA + separate models | 1 / 5 | 0 |
| Salmeterol and fluticasone | 1 / 5 | 0 |
| Three neighbors | 1 / 5 | 0 |
| Tissue + CellGemma | 1 / 5 | 0 |
| Budesonide | 0 / 5 | 0 |
| CellGemma case | 0 / 5 | 0 |
| CellGemma control | 0 / 5 | 0 |
| CellGemma drug text | 0 / 5 | 0 |
| CellGemma generated | 0 / 5 | 0 |
| CellGemma measured | 0 / 5 | 0 |
| Chemistry | 0 / 5 | 0 |
| Coverage | 0 / 5 | 0 |
| Disease reversal | 0 / 5 | 0 |
| Fluticasone | 0 / 5 | 0 |
| Formoterol and budesonide | 0 / 5 | 0 |
| ParticleGAN reversal | 0 / 5 | 0 |
| RNA + conditional model | 0 / 5 | 0 |
| Smoking groups | 0 / 5 | 0 |
| Training mean | 0 / 5 | 0 |
| Trial genes generated | 0 / 5 | 0 |
| Trial genes measured | 0 / 5 | 0 |

### COPD · using each medicine’s blood estimate

Both the first plate and the remaining plates combined must clear the earlier direct gene threshold at both levels after 24 hours in A549. Historical sensitivity check. Ten picks among 123 medicines. Kept the original pairs and used fewer reference cell lines only for new comparisons where needed. No treatment inference. [Source](research/rounds/2026-12-17-individual-limits/PROTOCOL.md) · [Registered lists](research/rounds/2026-12-17-individual-limits/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Direct ridge | 0 / 10 | 0 |
| Full ridge | 0 / 10 | 0 |
| Mean | 0 / 10 | 0 |
| Median | 0 / 10 | 0 |
| ParticleGAN 22 | 0 / 10 | 0 |
| ParticleGAN 251 | 0 / 10 | 0 |

### COPD · repeated changes at two lower levels

At two exact concentrations no higher than 1.25 µM in A549 at 24 hours, the first plate and the remaining plates together must each clear the direct gene threshold at both levels. Retrospective. Ten picks among 221 listed drugs with two repeated levels in at least three other cell lines. Listed families withheld. Blood estimates, growth and patient benefit are separate questions. [Source](research/treatment/matched_cells/PLAN.md) · [Registered lists](research/rounds/2026-12-17-matched-cells/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Example mean 22 | 0 / 10 | 0 |
| Starting examples 22 | 0 / 10 | 0 |
| Gaussian 22 | 0 / 10 | 0 |
| Uniform 22 | 0 / 10 | 0 |
| Step 300 22 | 0 / 10 | 0 |
| Step 750 22 | 0 / 10 | 0 |
| ParticleGAN 22 | 0 / 10 | 0 |
| Remove new 22 | 0 / 10 | 0 |
| Measured 22 | 0 / 10 | 0 |
| Example mean 251 | 0 / 10 | 0 |
| Starting examples 251 | 0 / 10 | 0 |
| Gaussian 251 | 0 / 10 | 0 |
| Uniform 251 | 0 / 10 | 0 |
| Step 300 251 | 0 / 10 | 0 |
| Step 750 251 | 0 / 10 | 0 |
| ParticleGAN 251 | 0 / 10 | 0 |
| Remove new 251 | 0 / 10 | 0 |
| Measured 251 | 0 / 10 | 0 |
| Old ridge 25% | 0 / 10 | 0 |
| New ridge 25% | 0 / 10 | 0 |
| Combined ridge 25% | 0 / 10 | 0 |
| Old ridge 50% | 0 / 10 | 0 |
| New ridge 50% | 0 / 10 | 0 |
| Combined ridge 50% | 0 / 10 | 0 |
| Old ridge 75% | 0 / 10 | 0 |
| New ridge 75% | 0 / 10 | 0 |
| Combined ridge 75% | 0 / 10 | 0 |
| Old ridge | 0 / 10 | 0 |
| New ridge | 0 / 10 | 0 |
| Combined ridge | 0 / 10 | 0 |
| Average old | 0 / 10 | 0 |
| Average new | 0 / 10 | 0 |
| Average all | 0 / 10 | 0 |
| High level | 0 / 10 | 0 |
| Available lines | 0 / 10 | 0 |
| Best line | 0 / 10 | 0 |
| Fingerprint | 0 / 10 | 0 |
| Three neighbors | 0 / 10 | 0 |
| ChemBERTa | 0 / 10 | 0 |
| Assay networks | 0 / 10 | 0 |
| CellGemma drug | 0 / 10 | 0 |
| CellGemma measured | 0 / 10 | 0 |
| CellGemma generated | 0 / 10 | 0 |
| Linked measured | 0 / 10 | 0 |
| Linked generated | 0 / 10 | 0 |
| Other cells | 0 / 10 | 0 |
| Median | 0 / 10 | 0 |
| Mean | 0 / 10 | 0 |
| First | 0 / 10 | 0 |
| Rest | 0 / 10 | 0 |
| Generated | 0 / 10 | 0 |
| Share positive | 0 / 10 | 0 |

### COPD · can we use one drug concentration?

At one concentration after 24 hours in A549, the first RNA plate and the remaining plates combined must each beat the original gene threshold. Historical check. Each method picks 10 of 50 drugs without an eligible pair. This tests a prediction. Passing at one concentration cannot establish a two-level signal or a treatment benefit. [Source](research/rounds/2026-12-17-matched-gemma/PROTOCOL.md) · [Registered lists](research/rounds/2026-12-17-matched-gemma/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| CellGemma drug | 0 / 10 | 0 |
| CellGemma generated | 0 / 10 | 0 |
| CellGemma measured | 0 / 10 | 0 |
| CellGemma only | 0 / 10 | 0 |
| Direct ridge | 0 / 10 | 0 |
| Full ridge | 0 / 10 | 0 |
| Gaussian 22 | 0 / 10 | 0 |
| Gaussian 251 | 0 / 10 | 0 |
| Mean | 0 / 10 | 0 |
| Median | 0 / 10 | 0 |
| ParticleGAN 22 | 0 / 10 | 0 |
| ParticleGAN 251 | 0 / 10 | 0 |
| Reference ridge | 0 / 10 | 0 |
| Uniform 22 | 0 / 10 | 0 |
| Uniform 251 | 0 / 10 | 0 |
| Without CellGemma 22 | 0 / 10 | 0 |
| Without CellGemma 251 | 0 / 10 | 0 |

### COPD · two levels within the blood estimate

First plate and remaining plates each clear the direct gene cutoff at two levels in A549 at 24 hours. This is a lab signal only. Historical replay. Ten choices among 108 medicines. Levels chosen using coverage and a lower blood estimate. Held out all listed chemical families. Growth and treatment outcomes are separate. [Source](research/treatment/paired_levels/PLAN.md) · [Registered lists](research/rounds/2026-12-17-paired-levels/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Available lines | 0 / 10 | 0 |
| Best | 0 / 10 | 0 |
| Direct ridge | 0 / 10 | 0 |
| Direct ridge 25% | 0 / 10 | 0 |
| Direct ridge 50% | 0 / 10 | 0 |
| Direct ridge 75% | 0 / 10 | 0 |
| Direct swap 22 | 0 / 10 | 0 |
| Direct swap 251 | 0 / 10 | 0 |
| Example mean 22 | 0 / 10 | 0 |
| Example mean 251 | 0 / 10 | 0 |
| First | 0 / 10 | 0 |
| Full ridge | 0 / 10 | 0 |
| Full ridge 25% | 0 / 10 | 0 |
| Full ridge 50% | 0 / 10 | 0 |
| Full ridge 75% | 0 / 10 | 0 |
| Gaussian 22 | 0 / 10 | 0 |
| Gaussian 251 | 0 / 10 | 0 |
| Generated best | 0 / 10 | 0 |
| Generated first | 0 / 10 | 0 |
| Generated mean | 0 / 10 | 0 |
| Generated median | 0 / 10 | 0 |
| Generated rest | 0 / 10 | 0 |
| Generated share positive | 0 / 10 | 0 |
| Generated worst | 0 / 10 | 0 |
| High level | 0 / 10 | 0 |
| Mean | 0 / 10 | 0 |
| Median | 0 / 10 | 0 |
| ParticleGAN 22 | 0 / 10 | 0 |
| ParticleGAN 251 | 0 / 10 | 0 |
| Rest | 0 / 10 | 0 |
| Share positive | 0 / 10 | 0 |
| Six ridge | 0 / 10 | 0 |
| Six ridge 25% | 0 / 10 | 0 |
| Six ridge 50% | 0 / 10 | 0 |
| Six ridge 75% | 0 / 10 | 0 |
| Starting examples 22 | 0 / 10 | 0 |
| Starting examples 251 | 0 / 10 | 0 |
| Step 300 22 | 0 / 10 | 0 |
| Step 300 251 | 0 / 10 | 0 |
| Step 750 22 | 0 / 10 | 0 |
| Step 750 251 | 0 / 10 | 0 |
| Uniform 22 | 0 / 10 | 0 |
| Uniform 251 | 0 / 10 | 0 |
| Worst | 0 / 10 | 0 |

### Choosing the second airway measurement

Four-day growth at 5 µM above 1.96 in both donors. The first donor is already observed for some rules. Historical replay of 817 compounds. All outcomes were known. Predictions from other compounds hold out the entire chemical family. No inference to new donors. [Source](research/treatment/second_donor/PLAN.md) · [Registered lists](research/rounds/2026-12-17-second-donor/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| First donor alone | 5 / 5 | 0 |
| First + Three neighbors | 2 / 5 | 0 |
| First + Disease reversal | 1 / 5 | 0 |
| First + ParticleGAN reversal | 1 / 5 | 0 |
| First + Training mean | 1 / 5 | 0 |
| CellGemma generated | 0 / 5 | 0 |
| CellGemma measured | 0 / 5 | 0 |
| CellGemma prefix | 0 / 5 | 0 |
| Chemistry | 0 / 5 | 0 |
| Combined with ParticleGAN | 0 / 5 | 0 |
| Combined with measured cells | 0 / 5 | 0 |
| Disease reversal | 0 / 5 | 0 |
| First + CellGemma generated | 0 / 5 | 0 |
| First + CellGemma measured | 0 / 5 | 0 |
| First + CellGemma prefix | 0 / 5 | 0 |
| First + Chemistry | 0 / 5 | 0 |
| First + Combined with ParticleGAN | 0 / 5 | 0 |
| First + Combined with measured cells | 0 / 5 | 0 |
| First + Smoking groups | 0 / 5 | 0 |
| ParticleGAN reversal | 0 / 5 | 0 |
| Smoking groups | 0 / 5 | 0 |
| Three neighbors | 0 / 5 | 0 |
| Training mean | 0 / 5 | 0 |

### Airway growth in two donors at 5 µM

Growth Z above 1.96 in each of two donors. Retrospective. Five slots per method for the same 588 compounds. Whole chemical families withheld. All drug RNA profiles within a factor of two of the reference level. Historical outcomes. [Source](research/treatment/wider_tests/PLAN.md) · [Registered lists](research/rounds/2026-12-17-wider-tests/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| CellGemma generated | 0 / 5 | 0 |
| CellGemma measured | 0 / 5 | 0 |
| CellGemma prefix | 0 / 5 | 0 |
| Chemistry | 0 / 5 | 0 |
| Chemistry + RNA | 0 / 5 | 0 |
| Combined with ParticleGAN | 0 / 5 | 0 |
| Combined with measured cells | 0 / 5 | 0 |
| Coverage | 0 / 5 | 0 |
| Disease reversal | 0 / 5 | 0 |
| ParticleGAN reversal | 0 / 5 | 0 |
| RNA | 0 / 5 | 0 |
| Smoking groups | 0 / 5 | 0 |
| Three neighbors | 0 / 5 | 0 |
| Training mean | 0 / 5 | 0 |

### COPD · changing what CellGemma sees

Higher growth in both airway donors at 5 µM. A replay on the original compounds, holding out related drugs. This compares laboratory rankings only. [Source](research/treatment/current_v17/CONTEXT_PLAN.md) · [Registered lists](research/rounds/2026-12-19-cell-context/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Reversal + New CellGemma · ParticleGAN | 1 / 5 | 0 |
| CellGemma generated | 0 / 5 | 0 |
| CellGemma measured | 0 / 5 | 0 |
| CellGemma prefix | 0 / 5 | 0 |
| Chemistry | 0 / 5 | 0 |
| Chemistry + RNA | 0 / 5 | 0 |
| Combined with ParticleGAN | 0 / 5 | 0 |
| Combined with measured cells | 0 / 5 | 0 |
| Coverage | 0 / 5 | 0 |
| Disease reversal | 0 / 5 | 0 |
| New CellGemma · ParticleGAN | 0 / 5 | 0 |
| New CellGemma · measured | 0 / 5 | 0 |
| New CellGemma · projected average | 0 / 5 | 0 |
| New tissue · ParticleGAN | 0 / 5 | 0 |
| New tissue · measured | 0 / 5 | 0 |
| New tissue · projected average | 0 / 5 | 0 |
| ParticleGAN reversal | 0 / 5 | 0 |
| RNA | 0 / 5 | 0 |
| Reversal + New CellGemma · measured | 0 / 5 | 0 |
| Reversal + New CellGemma · projected average | 0 / 5 | 0 |
| Smoking groups | 0 / 5 | 0 |
| Three neighbors | 0 / 5 | 0 |
| Tissue + New CellGemma · ParticleGAN | 0 / 5 | 0 |
| Tissue + New CellGemma · measured | 0 / 5 | 0 |
| Tissue + New CellGemma · projected average | 0 / 5 | 0 |
| Training mean | 0 / 5 | 0 |

### COPD · whole lung and drug predictions from CellGemma

A prespecified trial outcome favored the medicine over placebo at nominal P below 0.05 or with a 95% interval excluding no effect. Retrospective check on the same 14 known trials. No additional patients or independent treatment test. The lists break ties by drug ID. [Source](research/treatment/current_v17/LUNG_PLAN.md) · [Registered lists](research/rounds/2026-12-19-lung-molecules/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Morgan similarity | 4 / 4 | 0 |
| Same target and action | 4 / 4 | 0 |
| Shared mechanism target | 4 / 4 | 0 |
| Enrollment | 3 / 4 | 0 |
| Other indications | 3 / 4 | 1 |
| Target popularity | 3 / 4 | 1 |
| CellGemma · separate state | 3 / 4 | 1 |
| ParticleGAN with CellGemma, ChemBERTa and tau network | 3 / 4 | 0 |
| Measured state with the same networks | 3 / 4 | 0 |
| Joint state with the same networks | 3 / 4 | 0 |
| Reference state with the same networks | 3 / 4 | 0 |
| ChemBERTa and tau network | 3 / 4 | 0 |
| Separate state with ChemBERTa only | 3 / 4 | 0 |
| Separate state with tau network only | 3 / 4 | 0 |
| ChemBERTa | 3 / 4 | 0 |
| Tau and viability network | 3 / 4 | 0 |
| Whole lung · ParticleGAN 21, shared + CellGemma | 2 / 4 | 1 |
| Whole lung · ParticleGAN 17, shared + CellGemma | 2 / 4 | 1 |
| Whole lung · ParticleGAN 21, separate + CellGemma | 2 / 4 | 1 |
| Whole lung · ParticleGAN 17, separate + CellGemma | 2 / 4 | 1 |
| Whole lung · measured + CellGemma | 2 / 4 | 1 |
| Whole lung · measured in eight dimensions + CellGemma | 2 / 4 | 1 |
| Airway · measured | 2 / 4 | 0 |
| Airway · joint | 2 / 4 | 0 |
| Airway · separate | 2 / 4 | 0 |
| Airway · reconstruction | 2 / 4 | 0 |
| Reference abundance | 2 / 4 | 1 |
| CellGemma · measured state | 2 / 4 | 1 |
| Before cell profile with the same networks | 2 / 4 | 0 |
| CellGemma features · separate | 2 / 4 | 1 |
| CellGemma features · joint | 2 / 4 | 1 |
| CellGemma features · measured | 2 / 4 | 1 |
| CellGemma features · reference | 2 / 4 | 1 |
| CellGemma features · before profile | 2 / 4 | 0 |
| Alveolar · measured | 1 / 4 | 1 |
| Alveolar · joint | 1 / 4 | 1 |
| Alveolar · separate | 1 / 4 | 1 |
| Alveolar · reconstruction | 1 / 4 | 1 |
| CellGemma · joint state | 1 / 4 | 0 |

### COPD · whole lung and mapped targets

A prespecified trial outcome favored the medicine over placebo at nominal P below 0.05 or with a 95% interval excluding no effect. Retrospective check on the same 21 known trials. No additional patients or independent treatment test. The lists break ties by drug ID. [Source](research/treatment/current_v17/LUNG_PLAN.md) · [Registered lists](research/rounds/2026-12-19-lung-programs/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Other indications | 4 / 5 | 1 |
| Target popularity | 4 / 5 | 1 |
| Whole lung · measured | 3 / 5 | 0 |
| Enrollment | 3 / 5 | 0 |
| Reference abundance | 3 / 5 | 1 |
| Airway · measured | 2 / 5 | 0 |
| Airway · separate | 2 / 5 | 0 |
| Airway · reconstruction | 2 / 5 | 0 |
| Whole lung · ParticleGAN 21, shared | 1 / 5 | 0 |
| Whole lung · ParticleGAN 17, shared | 1 / 5 | 0 |
| Whole lung · ParticleGAN 21, separate | 1 / 5 | 0 |
| Whole lung · ParticleGAN 17, separate | 1 / 5 | 0 |
| Whole lung · measured in eight dimensions | 1 / 5 | 0 |
| Airway · joint | 1 / 5 | 0 |
| Alveolar · measured | 1 / 5 | 0 |
| Alveolar · joint | 1 / 5 | 0 |
| Alveolar · separate | 1 / 5 | 1 |
| Alveolar · reconstruction | 1 / 5 | 1 |

### Can we spot a growth warning in another test? Sanger with untreated controls

A hit means growth below 80% of control on a second test. It flags an issue for review. Retrospective check on 43 compounds. Each list selects ten distinct compounds at a specific level. A growth result cannot establish patient benefit. [Source](research/treatment/growth_transfer/COMPARABLE_PLAN.md) · [Registered lists](research/rounds/2026-12-19-recheck-gdsc1/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| More lab data · Curve | 9 / 10 | 0 |
| More lab data · Stack | 9 / 10 | 0 |
| More lab data · Stack without generated | 9 / 10 | 0 |
| More lab data · fitted ParticleGAN 1200 22 | 9 / 10 | 0 |
| More lab data · fitted ParticleGAN 1200 251 | 9 / 10 | 0 |
| More lab data · original ParticleGAN 1200 251 | 9 / 10 | 0 |
| Original training · Best component | 9 / 10 | 0 |
| Original training · CellGemma measured | 9 / 10 | 0 |
| Original training · Curve | 9 / 10 | 0 |
| Original training · Stack | 9 / 10 | 0 |
| Original training · Stack without generated | 9 / 10 | 0 |
| Original training · Trees | 9 / 10 | 0 |
| Original training · fitted ParticleGAN 1200 22 | 9 / 10 | 0 |
| Original training · fitted ParticleGAN 1200 251 | 9 / 10 | 0 |
| Original training · original ParticleGAN 1200 22 | 9 / 10 | 0 |
| Original training · original ParticleGAN 1200 251 | 9 / 10 | 0 |
| Original training · v17 ParticleGAN repeat | 9 / 10 | 0 |
| Original training · v17 Reordered diagnostic | 9 / 10 | 0 |
| Separate lab coding · Best component | 9 / 10 | 0 |
| Separate lab coding · CellGemma measured | 9 / 10 | 0 |
| Separate lab coding · Curve | 9 / 10 | 0 |
| Separate lab coding · Stack | 9 / 10 | 0 |
| Separate lab coding · Stack without generated | 9 / 10 | 0 |
| Separate lab coding · Trees | 9 / 10 | 0 |
| Separate lab coding · fitted ParticleGAN 1200 22 | 9 / 10 | 0 |
| Separate lab coding · fitted ParticleGAN 1200 251 | 9 / 10 | 0 |
| Separate lab coding · original ParticleGAN 1200 22 | 9 / 10 | 0 |
| Separate lab coding · original ParticleGAN 1200 251 | 9 / 10 | 0 |
| Exclude shared scans · Best component | 8 / 10 | 0 |
| Exclude shared scans · CellGemma generated | 8 / 10 | 0 |
| Exclude shared scans · CellGemma measured | 8 / 10 | 0 |
| Exclude shared scans · Trees | 8 / 10 | 0 |
| Exclude shared scans · original ParticleGAN 1200 251 | 8 / 10 | 0 |
| More lab data · Best component | 8 / 10 | 0 |
| More lab data · CellGemma measured | 8 / 10 | 0 |
| More lab data · Distribution | 8 / 10 | 0 |
| More lab data · Trees | 8 / 10 | 0 |
| More lab data · Uniform | 8 / 10 | 0 |
| More lab data · original ParticleGAN 1200 22 | 8 / 10 | 0 |
| Original training · CellGemma generated | 8 / 10 | 0 |
| Separate lab coding · CellGemma generated | 8 / 10 | 0 |
| More lab data · CellGemma generated | 7 / 10 | 0 |
| Original training · Distribution | 7 / 10 | 0 |
| Original training · Uniform | 7 / 10 | 0 |
| Separate lab coding · Distribution | 7 / 10 | 0 |
| Separate lab coding · Uniform | 7 / 10 | 0 |
| Exclude shared scans · Stack | 5 / 10 | 0 |
| Exclude shared scans · Stack without generated | 5 / 10 | 0 |
| Exclude shared scans · fitted ParticleGAN 1200 251 | 5 / 10 | 0 |
| Exclude shared scans · Highest level | 4 / 10 | 0 |
| Exclude shared scans · fitted ParticleGAN 1200 22 | 4 / 10 | 0 |
| Exclude shared scans · original ParticleGAN 1200 22 | 4 / 10 | 0 |
| More lab data · Highest level | 4 / 10 | 0 |
| Original training · Highest level | 4 / 10 | 0 |
| Separate lab coding · Highest level | 4 / 10 | 0 |
| Exclude shared scans · Curve | 3 / 10 | 0 |
| Exclude shared scans · Distribution | 2 / 10 | 0 |
| Exclude shared scans · Lowest PRISM median | 2 / 10 | 0 |
| Exclude shared scans · Median | 2 / 10 | 0 |
| Exclude shared scans · Uniform | 2 / 10 | 0 |
| More lab data · Lowest PRISM median | 2 / 10 | 0 |
| More lab data · Median | 2 / 10 | 0 |
| Original training · Lowest PRISM median | 2 / 10 | 0 |
| Original training · Median | 2 / 10 | 0 |
| Separate lab coding · Lowest PRISM median | 2 / 10 | 0 |
| Separate lab coding · Median | 2 / 10 | 0 |

### Can we spot a growth warning in another test? Sanger with untreated controls · held cell group A

A hit means growth below 80% of control on a second test. It flags an issue for review. Retrospective check on 43 compounds. Each list selects ten distinct compounds at a specific level. A growth result cannot establish patient benefit. [Source](research/treatment/growth_transfer/CELL_SPLIT_PLAN.md) · [Registered lists](research/rounds/2026-12-19-recheck-gdsc1-cells-a/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Held cell group A · Curve | 9 / 10 | 0 |
| Held cell group A · original ParticleGAN 1200 22 | 9 / 10 | 0 |
| Original training · Curve | 9 / 10 | 0 |
| Original training · original ParticleGAN 1200 22 | 9 / 10 | 0 |
| Original training · original ParticleGAN 1200 251 | 9 / 10 | 0 |
| Original training · v17 ParticleGAN repeat | 9 / 10 | 0 |
| Original training · v17 Reordered diagnostic | 9 / 10 | 0 |
| Separate lab coding · Curve | 9 / 10 | 0 |
| Separate lab coding · fitted ParticleGAN 1200 22 | 9 / 10 | 0 |
| Separate lab coding · original ParticleGAN 1200 22 | 9 / 10 | 0 |
| Separate lab coding · original ParticleGAN 1200 251 | 9 / 10 | 0 |
| Held cell group A · Best component | 8 / 10 | 0 |
| Held cell group A · Stack | 8 / 10 | 0 |
| Held cell group A · Stack without generated | 8 / 10 | 0 |
| Held cell group A · Trees | 8 / 10 | 0 |
| Held cell group A · Uniform | 8 / 10 | 0 |
| Held cell group A · fitted ParticleGAN 1200 22 | 8 / 10 | 0 |
| Held cell group A · fitted ParticleGAN 1200 251 | 8 / 10 | 0 |
| Held cell group A · original ParticleGAN 1200 251 | 8 / 10 | 0 |
| Original training · Best component | 8 / 10 | 0 |
| Original training · CellGemma measured | 8 / 10 | 0 |
| Original training · Stack | 8 / 10 | 0 |
| Original training · Stack without generated | 8 / 10 | 0 |
| Original training · Trees | 8 / 10 | 0 |
| Original training · fitted ParticleGAN 1200 22 | 8 / 10 | 0 |
| Original training · fitted ParticleGAN 1200 251 | 8 / 10 | 0 |
| Separate lab coding · Best component | 8 / 10 | 0 |
| Separate lab coding · CellGemma measured | 8 / 10 | 0 |
| Separate lab coding · Stack | 8 / 10 | 0 |
| Separate lab coding · Stack without generated | 8 / 10 | 0 |
| Separate lab coding · Trees | 8 / 10 | 0 |
| Separate lab coding · fitted ParticleGAN 1200 251 | 8 / 10 | 0 |
| Held cell group A · CellGemma measured | 7 / 10 | 0 |
| Held cell group A · Distribution | 7 / 10 | 0 |
| Original training · CellGemma generated | 7 / 10 | 0 |
| Original training · Distribution | 7 / 10 | 0 |
| Original training · Uniform | 7 / 10 | 0 |
| Separate lab coding · CellGemma generated | 7 / 10 | 0 |
| Separate lab coding · Distribution | 7 / 10 | 0 |
| Separate lab coding · Uniform | 7 / 10 | 0 |
| Held cell group A · CellGemma generated | 6 / 10 | 0 |
| Held cell group A · Highest level | 3 / 10 | 0 |
| Original training · Highest level | 3 / 10 | 0 |
| Separate lab coding · Highest level | 3 / 10 | 0 |
| Held cell group A · Lowest PRISM median | 2 / 10 | 0 |
| Held cell group A · Median | 2 / 10 | 0 |
| Original training · Lowest PRISM median | 2 / 10 | 0 |
| Original training · Median | 2 / 10 | 0 |
| Separate lab coding · Lowest PRISM median | 2 / 10 | 0 |
| Separate lab coding · Median | 2 / 10 | 0 |

### Can we spot a growth warning in another test? Sanger with untreated controls · held cell group B

A hit means growth below 80% of control on a second test. It flags an issue for review. Retrospective check on 43 compounds. Each list selects ten distinct compounds at a specific level. A growth result cannot establish patient benefit. [Source](research/treatment/growth_transfer/CELL_SPLIT_PLAN.md) · [Registered lists](research/rounds/2026-12-19-recheck-gdsc1-cells-b/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Held cell group B · Curve | 9 / 10 | 0 |
| Held cell group B · Stack | 9 / 10 | 0 |
| Held cell group B · Stack without generated | 9 / 10 | 0 |
| Held cell group B · fitted ParticleGAN 1200 22 | 9 / 10 | 0 |
| Held cell group B · fitted ParticleGAN 1200 251 | 9 / 10 | 0 |
| Held cell group B · original ParticleGAN 1200 22 | 9 / 10 | 0 |
| Original training · CellGemma measured | 9 / 10 | 0 |
| Original training · Curve | 9 / 10 | 0 |
| Original training · Stack | 9 / 10 | 0 |
| Original training · Stack without generated | 9 / 10 | 0 |
| Original training · fitted ParticleGAN 1200 22 | 9 / 10 | 0 |
| Original training · fitted ParticleGAN 1200 251 | 9 / 10 | 0 |
| Original training · original ParticleGAN 1200 22 | 9 / 10 | 0 |
| Original training · original ParticleGAN 1200 251 | 9 / 10 | 0 |
| Original training · v17 ParticleGAN repeat | 9 / 10 | 0 |
| Original training · v17 Reordered diagnostic | 9 / 10 | 0 |
| Separate lab coding · CellGemma measured | 9 / 10 | 0 |
| Separate lab coding · Curve | 9 / 10 | 0 |
| Separate lab coding · Stack | 9 / 10 | 0 |
| Separate lab coding · Stack without generated | 9 / 10 | 0 |
| Separate lab coding · fitted ParticleGAN 1200 22 | 9 / 10 | 0 |
| Separate lab coding · fitted ParticleGAN 1200 251 | 9 / 10 | 0 |
| Separate lab coding · original ParticleGAN 1200 22 | 9 / 10 | 0 |
| Separate lab coding · original ParticleGAN 1200 251 | 9 / 10 | 0 |
| Held cell group B · Best component | 8 / 10 | 0 |
| Held cell group B · CellGemma measured | 8 / 10 | 0 |
| Held cell group B · Distribution | 8 / 10 | 0 |
| Held cell group B · Trees | 8 / 10 | 0 |
| Held cell group B · Uniform | 8 / 10 | 0 |
| Held cell group B · original ParticleGAN 1200 251 | 8 / 10 | 0 |
| Original training · Best component | 8 / 10 | 0 |
| Original training · CellGemma generated | 8 / 10 | 0 |
| Original training · Trees | 8 / 10 | 0 |
| Separate lab coding · Best component | 8 / 10 | 0 |
| Separate lab coding · CellGemma generated | 8 / 10 | 0 |
| Separate lab coding · Trees | 8 / 10 | 0 |
| Held cell group B · CellGemma generated | 7 / 10 | 0 |
| Original training · Distribution | 7 / 10 | 0 |
| Original training · Uniform | 7 / 10 | 0 |
| Separate lab coding · Distribution | 7 / 10 | 0 |
| Separate lab coding · Uniform | 7 / 10 | 0 |
| Held cell group B · Highest level | 3 / 10 | 0 |
| Original training · Highest level | 3 / 10 | 0 |
| Separate lab coding · Highest level | 3 / 10 | 0 |
| Held cell group B · Lowest PRISM median | 2 / 10 | 0 |
| Held cell group B · Median | 2 / 10 | 0 |
| Original training · Lowest PRISM median | 2 / 10 | 0 |
| Original training · Median | 2 / 10 | 0 |
| Separate lab coding · Lowest PRISM median | 2 / 10 | 0 |
| Separate lab coding · Median | 2 / 10 | 0 |

### Can we spot a growth warning in another test? Sanger with solvent controls

A hit means growth below 80% of control on a second test. It flags an issue for review. Retrospective check on 34 compounds. Each list selects ten distinct compounds at a specific level. A growth result cannot establish patient benefit. [Source](research/treatment/growth_transfer/COMPARABLE_PLAN.md) · [Registered lists](research/rounds/2026-12-19-recheck-gdsc2/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Exclude shared scans · Distribution | 8 / 10 | 0 |
| Exclude shared scans · Uniform | 8 / 10 | 0 |
| More lab data · CellGemma measured | 8 / 10 | 0 |
| More lab data · Distribution | 8 / 10 | 0 |
| More lab data · Uniform | 8 / 10 | 0 |
| Original training · Uniform | 8 / 10 | 0 |
| Original training · v17 ParticleGAN repeat | 8 / 10 | 0 |
| Separate lab coding · Uniform | 8 / 10 | 0 |
| Exclude shared scans · CellGemma generated | 7 / 10 | 0 |
| Exclude shared scans · CellGemma measured | 7 / 10 | 0 |
| Exclude shared scans · Curve | 7 / 10 | 0 |
| Exclude shared scans · original ParticleGAN 1200 251 | 7 / 10 | 0 |
| More lab data · CellGemma generated | 7 / 10 | 0 |
| More lab data · Curve | 7 / 10 | 0 |
| More lab data · original ParticleGAN 1200 22 | 7 / 10 | 0 |
| More lab data · original ParticleGAN 1200 251 | 7 / 10 | 0 |
| Original training · CellGemma generated | 7 / 10 | 0 |
| Original training · CellGemma measured | 7 / 10 | 0 |
| Original training · Curve | 7 / 10 | 0 |
| Original training · Distribution | 7 / 10 | 0 |
| Original training · original ParticleGAN 1200 22 | 7 / 10 | 0 |
| Original training · original ParticleGAN 1200 251 | 7 / 10 | 0 |
| Original training · v17 Reordered diagnostic | 7 / 10 | 0 |
| Separate lab coding · CellGemma generated | 7 / 10 | 0 |
| Separate lab coding · CellGemma measured | 7 / 10 | 0 |
| Separate lab coding · Curve | 7 / 10 | 0 |
| Separate lab coding · Distribution | 7 / 10 | 0 |
| Separate lab coding · original ParticleGAN 1200 22 | 7 / 10 | 0 |
| Separate lab coding · original ParticleGAN 1200 251 | 7 / 10 | 0 |
| Exclude shared scans · original ParticleGAN 1200 22 | 6 / 10 | 0 |
| More lab data · Stack without generated | 6 / 10 | 0 |
| More lab data · fitted ParticleGAN 1200 251 | 6 / 10 | 0 |
| Original training · Stack | 6 / 10 | 0 |
| Original training · fitted ParticleGAN 1200 22 | 6 / 10 | 0 |
| Original training · fitted ParticleGAN 1200 251 | 6 / 10 | 0 |
| Separate lab coding · Stack | 6 / 10 | 0 |
| Separate lab coding · fitted ParticleGAN 1200 22 | 6 / 10 | 0 |
| Exclude shared scans · fitted ParticleGAN 1200 22 | 5 / 10 | 0 |
| Exclude shared scans · fitted ParticleGAN 1200 251 | 5 / 10 | 0 |
| More lab data · Best component | 5 / 10 | 0 |
| More lab data · Stack | 5 / 10 | 0 |
| More lab data · Trees | 5 / 10 | 0 |
| More lab data · fitted ParticleGAN 1200 22 | 5 / 10 | 0 |
| Original training · Stack without generated | 5 / 10 | 0 |
| Separate lab coding · Stack without generated | 5 / 10 | 0 |
| Separate lab coding · fitted ParticleGAN 1200 251 | 5 / 10 | 0 |
| Exclude shared scans · Highest level | 4 / 10 | 0 |
| Exclude shared scans · Stack | 4 / 10 | 0 |
| Exclude shared scans · Stack without generated | 4 / 10 | 0 |
| More lab data · Highest level | 4 / 10 | 0 |
| Original training · Highest level | 4 / 10 | 0 |
| Separate lab coding · Highest level | 4 / 10 | 0 |
| Exclude shared scans · Best component | 3 / 10 | 0 |
| Exclude shared scans · Lowest PRISM median | 3 / 10 | 0 |
| Exclude shared scans · Median | 3 / 10 | 0 |
| Exclude shared scans · Trees | 3 / 10 | 0 |
| More lab data · Lowest PRISM median | 3 / 10 | 0 |
| More lab data · Median | 3 / 10 | 0 |
| Original training · Best component | 3 / 10 | 0 |
| Original training · Lowest PRISM median | 3 / 10 | 0 |
| Original training · Median | 3 / 10 | 0 |
| Original training · Trees | 3 / 10 | 0 |
| Separate lab coding · Best component | 3 / 10 | 0 |
| Separate lab coding · Lowest PRISM median | 3 / 10 | 0 |
| Separate lab coding · Median | 3 / 10 | 0 |
| Separate lab coding · Trees | 3 / 10 | 0 |

### Can we spot a growth warning in another test? Sanger with solvent controls · held cell group A

A hit means growth below 80% of control on a second test. It flags an issue for review. Retrospective check on 34 compounds. Each list selects ten distinct compounds at a specific level. A growth result cannot establish patient benefit. [Source](research/treatment/growth_transfer/CELL_SPLIT_PLAN.md) · [Registered lists](research/rounds/2026-12-19-recheck-gdsc2-cells-a/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Held cell group A · Uniform | 8 / 10 | 0 |
| Original training · Uniform | 8 / 10 | 0 |
| Original training · v17 ParticleGAN repeat | 8 / 10 | 0 |
| Separate lab coding · Uniform | 8 / 10 | 0 |
| Held cell group A · CellGemma generated | 7 / 10 | 0 |
| Held cell group A · CellGemma measured | 7 / 10 | 0 |
| Held cell group A · Curve | 7 / 10 | 0 |
| Held cell group A · Distribution | 7 / 10 | 0 |
| Held cell group A · original ParticleGAN 1200 22 | 7 / 10 | 0 |
| Original training · CellGemma generated | 7 / 10 | 0 |
| Original training · CellGemma measured | 7 / 10 | 0 |
| Original training · Curve | 7 / 10 | 0 |
| Original training · Distribution | 7 / 10 | 0 |
| Original training · original ParticleGAN 1200 22 | 7 / 10 | 0 |
| Original training · original ParticleGAN 1200 251 | 7 / 10 | 0 |
| Original training · v17 Reordered diagnostic | 7 / 10 | 0 |
| Separate lab coding · CellGemma generated | 7 / 10 | 0 |
| Separate lab coding · CellGemma measured | 7 / 10 | 0 |
| Separate lab coding · Curve | 7 / 10 | 0 |
| Separate lab coding · Distribution | 7 / 10 | 0 |
| Separate lab coding · original ParticleGAN 1200 22 | 7 / 10 | 0 |
| Separate lab coding · original ParticleGAN 1200 251 | 7 / 10 | 0 |
| Held cell group A · Best component | 6 / 10 | 0 |
| Held cell group A · Stack | 6 / 10 | 0 |
| Held cell group A · Stack without generated | 6 / 10 | 0 |
| Held cell group A · Trees | 6 / 10 | 0 |
| Held cell group A · fitted ParticleGAN 1200 22 | 6 / 10 | 0 |
| Held cell group A · fitted ParticleGAN 1200 251 | 6 / 10 | 0 |
| Held cell group A · original ParticleGAN 1200 251 | 6 / 10 | 0 |
| Original training · Stack | 6 / 10 | 0 |
| Original training · Stack without generated | 6 / 10 | 0 |
| Original training · fitted ParticleGAN 1200 22 | 6 / 10 | 0 |
| Original training · fitted ParticleGAN 1200 251 | 6 / 10 | 0 |
| Separate lab coding · Stack | 6 / 10 | 0 |
| Separate lab coding · Stack without generated | 6 / 10 | 0 |
| Separate lab coding · fitted ParticleGAN 1200 22 | 6 / 10 | 0 |
| Separate lab coding · fitted ParticleGAN 1200 251 | 6 / 10 | 0 |
| Held cell group A · Highest level | 4 / 10 | 0 |
| Original training · Highest level | 4 / 10 | 0 |
| Separate lab coding · Highest level | 4 / 10 | 0 |
| Held cell group A · Lowest PRISM median | 3 / 10 | 0 |
| Held cell group A · Median | 3 / 10 | 0 |
| Original training · Best component | 3 / 10 | 0 |
| Original training · Lowest PRISM median | 3 / 10 | 0 |
| Original training · Median | 3 / 10 | 0 |
| Original training · Trees | 3 / 10 | 0 |
| Separate lab coding · Best component | 3 / 10 | 0 |
| Separate lab coding · Lowest PRISM median | 3 / 10 | 0 |
| Separate lab coding · Median | 3 / 10 | 0 |
| Separate lab coding · Trees | 3 / 10 | 0 |

### Can we spot a growth warning in another test? Sanger with solvent controls · held cell group B

A hit means growth below 80% of control on a second test. It flags an issue for review. Retrospective check on 34 compounds. Each list selects ten distinct compounds at a specific level. A growth result cannot establish patient benefit. [Source](research/treatment/growth_transfer/CELL_SPLIT_PLAN.md) · [Registered lists](research/rounds/2026-12-19-recheck-gdsc2-cells-b/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Held cell group B · CellGemma measured | 8 / 10 | 0 |
| Held cell group B · Uniform | 8 / 10 | 0 |
| Held cell group B · original ParticleGAN 1200 22 | 8 / 10 | 0 |
| Original training · Uniform | 8 / 10 | 0 |
| Original training · v17 ParticleGAN repeat | 8 / 10 | 0 |
| Separate lab coding · Uniform | 8 / 10 | 0 |
| Held cell group B · CellGemma generated | 7 / 10 | 0 |
| Held cell group B · Curve | 7 / 10 | 0 |
| Held cell group B · Distribution | 7 / 10 | 0 |
| Held cell group B · original ParticleGAN 1200 251 | 7 / 10 | 0 |
| Original training · CellGemma generated | 7 / 10 | 0 |
| Original training · CellGemma measured | 7 / 10 | 0 |
| Original training · Curve | 7 / 10 | 0 |
| Original training · Distribution | 7 / 10 | 0 |
| Original training · original ParticleGAN 1200 22 | 7 / 10 | 0 |
| Original training · original ParticleGAN 1200 251 | 7 / 10 | 0 |
| Original training · v17 Reordered diagnostic | 7 / 10 | 0 |
| Separate lab coding · CellGemma generated | 7 / 10 | 0 |
| Separate lab coding · CellGemma measured | 7 / 10 | 0 |
| Separate lab coding · Curve | 7 / 10 | 0 |
| Separate lab coding · Distribution | 7 / 10 | 0 |
| Separate lab coding · original ParticleGAN 1200 22 | 7 / 10 | 0 |
| Separate lab coding · original ParticleGAN 1200 251 | 7 / 10 | 0 |
| Held cell group B · Best component | 6 / 10 | 0 |
| Held cell group B · Stack | 6 / 10 | 0 |
| Held cell group B · Stack without generated | 6 / 10 | 0 |
| Held cell group B · Trees | 6 / 10 | 0 |
| Held cell group B · fitted ParticleGAN 1200 22 | 6 / 10 | 0 |
| Held cell group B · fitted ParticleGAN 1200 251 | 6 / 10 | 0 |
| Original training · Stack | 6 / 10 | 0 |
| Original training · Stack without generated | 6 / 10 | 0 |
| Original training · fitted ParticleGAN 1200 22 | 6 / 10 | 0 |
| Original training · fitted ParticleGAN 1200 251 | 6 / 10 | 0 |
| Separate lab coding · Stack | 6 / 10 | 0 |
| Separate lab coding · Stack without generated | 6 / 10 | 0 |
| Separate lab coding · fitted ParticleGAN 1200 22 | 6 / 10 | 0 |
| Separate lab coding · fitted ParticleGAN 1200 251 | 6 / 10 | 0 |
| Held cell group B · Highest level | 4 / 10 | 0 |
| Original training · Highest level | 4 / 10 | 0 |
| Separate lab coding · Highest level | 4 / 10 | 0 |
| Held cell group B · Lowest PRISM median | 3 / 10 | 0 |
| Held cell group B · Median | 3 / 10 | 0 |
| Original training · Best component | 3 / 10 | 0 |
| Original training · Lowest PRISM median | 3 / 10 | 0 |
| Original training · Median | 3 / 10 | 0 |
| Original training · Trees | 3 / 10 | 0 |
| Separate lab coding · Best component | 3 / 10 | 0 |
| Separate lab coding · Lowest PRISM median | 3 / 10 | 0 |
| Separate lab coding · Median | 3 / 10 | 0 |
| Separate lab coding · Trees | 3 / 10 | 0 |

### Can we spot a growth warning in another test? NCI and CTRP

A hit means growth below 80% of control on a second test. It flags an issue for review. Retrospective check on 104 compounds. Each list selects ten distinct compounds at a specific level. A growth result cannot establish patient benefit. [Source](research/treatment/growth_transfer/COMPARABLE_PLAN.md) · [Registered lists](research/rounds/2026-12-19-recheck-other-labs/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Exclude shared scans · CellGemma generated | 10 / 10 | 0 |
| Exclude shared scans · CellGemma measured | 10 / 10 | 0 |
| Exclude shared scans · Stack | 10 / 10 | 0 |
| Exclude shared scans · Uniform | 10 / 10 | 0 |
| Exclude shared scans · fitted ParticleGAN 1200 251 | 10 / 10 | 0 |
| Exclude shared scans · original ParticleGAN 1200 22 | 10 / 10 | 0 |
| Exclude shared scans · original ParticleGAN 1200 251 | 10 / 10 | 0 |
| More lab data · Curve | 10 / 10 | 0 |
| More lab data · Uniform | 10 / 10 | 0 |
| More lab data · original ParticleGAN 1200 22 | 10 / 10 | 0 |
| More lab data · original ParticleGAN 1200 251 | 10 / 10 | 0 |
| Original training · CellGemma generated | 10 / 10 | 0 |
| Original training · CellGemma measured | 10 / 10 | 0 |
| Original training · Stack without generated | 10 / 10 | 0 |
| Original training · Uniform | 10 / 10 | 0 |
| Original training · fitted ParticleGAN 1200 251 | 10 / 10 | 0 |
| Original training · original ParticleGAN 1200 22 | 10 / 10 | 0 |
| Original training · original ParticleGAN 1200 251 | 10 / 10 | 0 |
| Original training · v17 ParticleGAN repeat | 10 / 10 | 0 |
| Original training · v17 Reordered diagnostic | 10 / 10 | 0 |
| Separate lab coding · CellGemma generated | 10 / 10 | 0 |
| Separate lab coding · Stack | 10 / 10 | 0 |
| Separate lab coding · Stack without generated | 10 / 10 | 0 |
| Separate lab coding · Uniform | 10 / 10 | 0 |
| Separate lab coding · fitted ParticleGAN 1200 22 | 10 / 10 | 0 |
| Separate lab coding · fitted ParticleGAN 1200 251 | 10 / 10 | 0 |
| Separate lab coding · original ParticleGAN 1200 22 | 10 / 10 | 0 |
| Separate lab coding · original ParticleGAN 1200 251 | 10 / 10 | 0 |
| Exclude shared scans · Curve | 9 / 10 | 0 |
| Exclude shared scans · Distribution | 9 / 10 | 0 |
| Exclude shared scans · Stack without generated | 9 / 10 | 0 |
| Exclude shared scans · fitted ParticleGAN 1200 22 | 9 / 10 | 0 |
| More lab data · CellGemma generated | 9 / 10 | 0 |
| More lab data · CellGemma measured | 9 / 10 | 0 |
| More lab data · Distribution | 9 / 10 | 0 |
| More lab data · Stack | 9 / 10 | 0 |
| More lab data · Stack without generated | 9 / 10 | 0 |
| More lab data · fitted ParticleGAN 1200 22 | 9 / 10 | 0 |
| Original training · Best component | 9 / 10 | 0 |
| Original training · Curve | 9 / 10 | 0 |
| Original training · Distribution | 9 / 10 | 0 |
| Original training · Stack | 9 / 10 | 0 |
| Original training · Trees | 9 / 10 | 0 |
| Original training · fitted ParticleGAN 1200 22 | 9 / 10 | 0 |
| Separate lab coding · Best component | 9 / 10 | 0 |
| Separate lab coding · CellGemma measured | 9 / 10 | 0 |
| Separate lab coding · Curve | 9 / 10 | 0 |
| Separate lab coding · Distribution | 9 / 10 | 0 |
| Separate lab coding · Trees | 9 / 10 | 0 |
| More lab data · Best component | 8 / 10 | 0 |
| More lab data · Trees | 8 / 10 | 0 |
| More lab data · fitted ParticleGAN 1200 251 | 8 / 10 | 0 |
| Exclude shared scans · Best component | 7 / 10 | 0 |
| Exclude shared scans · Trees | 7 / 10 | 0 |
| Exclude shared scans · Highest level | 4 / 10 | 0 |
| Exclude shared scans · Lowest PRISM median | 4 / 10 | 0 |
| Exclude shared scans · Median | 4 / 10 | 0 |
| More lab data · Highest level | 4 / 10 | 0 |
| More lab data · Lowest PRISM median | 4 / 10 | 0 |
| More lab data · Median | 4 / 10 | 0 |
| Original training · Highest level | 4 / 10 | 0 |
| Original training · Lowest PRISM median | 4 / 10 | 0 |
| Original training · Median | 4 / 10 | 0 |
| Separate lab coding · Highest level | 4 / 10 | 0 |
| Separate lab coding · Lowest PRISM median | 4 / 10 | 0 |
| Separate lab coding · Median | 4 / 10 | 0 |

### Corrected lab indicators · Sanger with untreated controls

A hit means growth below 80% of control on a second test. It flags an issue for review. Retrospective check on 43 compounds. Each list selects ten distinct compounds at a specific level. A growth result cannot establish patient benefit. Replayed after seeing the earlier results. Same medicines and outcomes. [Source](research/treatment/growth_transfer/SOURCE_FIX.md) · [Registered lists](research/rounds/2026-12-19-source-gdsc1/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| More lab data · Curve | 9 / 10 | 0 |
| More lab data · Stack | 9 / 10 | 0 |
| More lab data · Stack without generated | 9 / 10 | 0 |
| More lab data · fitted ParticleGAN 1200 22 | 9 / 10 | 0 |
| More lab data · fitted ParticleGAN 1200 251 | 9 / 10 | 0 |
| More lab data · original ParticleGAN 1200 22 | 9 / 10 | 0 |
| More lab data · original ParticleGAN 1200 251 | 9 / 10 | 0 |
| Original training · Best component | 9 / 10 | 0 |
| Original training · CellGemma measured | 9 / 10 | 0 |
| Original training · Curve | 9 / 10 | 0 |
| Original training · Stack | 9 / 10 | 0 |
| Original training · Stack without generated | 9 / 10 | 0 |
| Original training · Trees | 9 / 10 | 0 |
| Original training · fitted ParticleGAN 1200 22 | 9 / 10 | 0 |
| Original training · fitted ParticleGAN 1200 251 | 9 / 10 | 0 |
| Original training · original ParticleGAN 1200 22 | 9 / 10 | 0 |
| Original training · original ParticleGAN 1200 251 | 9 / 10 | 0 |
| Original training · v17 ParticleGAN repeat | 9 / 10 | 0 |
| Original training · v17 Reordered diagnostic | 9 / 10 | 0 |
| Separate lab coding · Best component | 9 / 10 | 0 |
| Separate lab coding · CellGemma measured | 9 / 10 | 0 |
| Separate lab coding · Curve | 9 / 10 | 0 |
| Separate lab coding · Stack | 9 / 10 | 0 |
| Separate lab coding · Stack without generated | 9 / 10 | 0 |
| Separate lab coding · Trees | 9 / 10 | 0 |
| Separate lab coding · fitted ParticleGAN 1200 22 | 9 / 10 | 0 |
| Separate lab coding · fitted ParticleGAN 1200 251 | 9 / 10 | 0 |
| Separate lab coding · original ParticleGAN 1200 22 | 9 / 10 | 0 |
| Separate lab coding · original ParticleGAN 1200 251 | 9 / 10 | 0 |
| Exclude shared scans · Best component | 8 / 10 | 0 |
| Exclude shared scans · CellGemma generated | 8 / 10 | 0 |
| Exclude shared scans · CellGemma measured | 8 / 10 | 0 |
| Exclude shared scans · Trees | 8 / 10 | 0 |
| Exclude shared scans · original ParticleGAN 1200 251 | 8 / 10 | 0 |
| More lab data · Best component | 8 / 10 | 0 |
| More lab data · CellGemma measured | 8 / 10 | 0 |
| More lab data · Distribution | 8 / 10 | 0 |
| More lab data · Trees | 8 / 10 | 0 |
| More lab data · Uniform | 8 / 10 | 0 |
| Original training · CellGemma generated | 8 / 10 | 0 |
| Separate lab coding · CellGemma generated | 8 / 10 | 0 |
| More lab data · CellGemma generated | 7 / 10 | 0 |
| Original training · Distribution | 7 / 10 | 0 |
| Original training · Uniform | 7 / 10 | 0 |
| Separate lab coding · Distribution | 7 / 10 | 0 |
| Separate lab coding · Uniform | 7 / 10 | 0 |
| Exclude shared scans · Highest level | 4 / 10 | 0 |
| Exclude shared scans · Stack | 4 / 10 | 0 |
| Exclude shared scans · Stack without generated | 4 / 10 | 0 |
| Exclude shared scans · fitted ParticleGAN 1200 22 | 4 / 10 | 0 |
| Exclude shared scans · fitted ParticleGAN 1200 251 | 4 / 10 | 0 |
| More lab data · Highest level | 4 / 10 | 0 |
| Original training · Highest level | 4 / 10 | 0 |
| Separate lab coding · Highest level | 4 / 10 | 0 |
| Exclude shared scans · Curve | 3 / 10 | 0 |
| Exclude shared scans · original ParticleGAN 1200 22 | 3 / 10 | 0 |
| Exclude shared scans · Distribution | 2 / 10 | 0 |
| Exclude shared scans · Lowest PRISM median | 2 / 10 | 0 |
| Exclude shared scans · Median | 2 / 10 | 0 |
| Exclude shared scans · Uniform | 2 / 10 | 0 |
| More lab data · Lowest PRISM median | 2 / 10 | 0 |
| More lab data · Median | 2 / 10 | 0 |
| Original training · Lowest PRISM median | 2 / 10 | 0 |
| Original training · Median | 2 / 10 | 0 |
| Separate lab coding · Lowest PRISM median | 2 / 10 | 0 |
| Separate lab coding · Median | 2 / 10 | 0 |

### Corrected lab indicators · Sanger with untreated controls · held cell group A

A hit means growth below 80% of control on a second test. It flags an issue for review. Retrospective check on 43 compounds. Each list selects ten distinct compounds at a specific level. A growth result cannot establish patient benefit. Replayed after seeing the earlier results. Same medicines and outcomes. [Source](research/treatment/growth_transfer/SOURCE_FIX.md) · [Registered lists](research/rounds/2026-12-19-source-gdsc1-cells-a/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Held cell group A · Curve | 9 / 10 | 0 |
| Held cell group A · original ParticleGAN 1200 22 | 9 / 10 | 0 |
| Original training · Curve | 9 / 10 | 0 |
| Original training · original ParticleGAN 1200 22 | 9 / 10 | 0 |
| Original training · original ParticleGAN 1200 251 | 9 / 10 | 0 |
| Original training · v17 ParticleGAN repeat | 9 / 10 | 0 |
| Original training · v17 Reordered diagnostic | 9 / 10 | 0 |
| Separate lab coding · Curve | 9 / 10 | 0 |
| Separate lab coding · fitted ParticleGAN 1200 22 | 9 / 10 | 0 |
| Separate lab coding · original ParticleGAN 1200 22 | 9 / 10 | 0 |
| Separate lab coding · original ParticleGAN 1200 251 | 9 / 10 | 0 |
| Held cell group A · Best component | 8 / 10 | 0 |
| Held cell group A · Stack | 8 / 10 | 0 |
| Held cell group A · Stack without generated | 8 / 10 | 0 |
| Held cell group A · Trees | 8 / 10 | 0 |
| Held cell group A · Uniform | 8 / 10 | 0 |
| Held cell group A · fitted ParticleGAN 1200 251 | 8 / 10 | 0 |
| Held cell group A · original ParticleGAN 1200 251 | 8 / 10 | 0 |
| Original training · Best component | 8 / 10 | 0 |
| Original training · CellGemma measured | 8 / 10 | 0 |
| Original training · Stack | 8 / 10 | 0 |
| Original training · Stack without generated | 8 / 10 | 0 |
| Original training · Trees | 8 / 10 | 0 |
| Original training · fitted ParticleGAN 1200 22 | 8 / 10 | 0 |
| Original training · fitted ParticleGAN 1200 251 | 8 / 10 | 0 |
| Separate lab coding · Best component | 8 / 10 | 0 |
| Separate lab coding · CellGemma measured | 8 / 10 | 0 |
| Separate lab coding · Stack | 8 / 10 | 0 |
| Separate lab coding · Stack without generated | 8 / 10 | 0 |
| Separate lab coding · Trees | 8 / 10 | 0 |
| Separate lab coding · fitted ParticleGAN 1200 251 | 8 / 10 | 0 |
| Held cell group A · CellGemma measured | 7 / 10 | 0 |
| Held cell group A · Distribution | 7 / 10 | 0 |
| Held cell group A · fitted ParticleGAN 1200 22 | 7 / 10 | 0 |
| Original training · CellGemma generated | 7 / 10 | 0 |
| Original training · Distribution | 7 / 10 | 0 |
| Original training · Uniform | 7 / 10 | 0 |
| Separate lab coding · CellGemma generated | 7 / 10 | 0 |
| Separate lab coding · Distribution | 7 / 10 | 0 |
| Separate lab coding · Uniform | 7 / 10 | 0 |
| Held cell group A · CellGemma generated | 6 / 10 | 0 |
| Held cell group A · Highest level | 3 / 10 | 0 |
| Original training · Highest level | 3 / 10 | 0 |
| Separate lab coding · Highest level | 3 / 10 | 0 |
| Held cell group A · Lowest PRISM median | 2 / 10 | 0 |
| Held cell group A · Median | 2 / 10 | 0 |
| Original training · Lowest PRISM median | 2 / 10 | 0 |
| Original training · Median | 2 / 10 | 0 |
| Separate lab coding · Lowest PRISM median | 2 / 10 | 0 |
| Separate lab coding · Median | 2 / 10 | 0 |

### Corrected lab indicators · Sanger with untreated controls · held cell group B

A hit means growth below 80% of control on a second test. It flags an issue for review. Retrospective check on 43 compounds. Each list selects ten distinct compounds at a specific level. A growth result cannot establish patient benefit. Replayed after seeing the earlier results. Same medicines and outcomes. [Source](research/treatment/growth_transfer/SOURCE_FIX.md) · [Registered lists](research/rounds/2026-12-19-source-gdsc1-cells-b/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Held cell group B · Curve | 9 / 10 | 0 |
| Held cell group B · Stack | 9 / 10 | 0 |
| Held cell group B · Stack without generated | 9 / 10 | 0 |
| Held cell group B · fitted ParticleGAN 1200 251 | 9 / 10 | 0 |
| Held cell group B · original ParticleGAN 1200 22 | 9 / 10 | 0 |
| Original training · CellGemma measured | 9 / 10 | 0 |
| Original training · Curve | 9 / 10 | 0 |
| Original training · Stack | 9 / 10 | 0 |
| Original training · Stack without generated | 9 / 10 | 0 |
| Original training · fitted ParticleGAN 1200 22 | 9 / 10 | 0 |
| Original training · fitted ParticleGAN 1200 251 | 9 / 10 | 0 |
| Original training · original ParticleGAN 1200 22 | 9 / 10 | 0 |
| Original training · original ParticleGAN 1200 251 | 9 / 10 | 0 |
| Original training · v17 ParticleGAN repeat | 9 / 10 | 0 |
| Original training · v17 Reordered diagnostic | 9 / 10 | 0 |
| Separate lab coding · CellGemma measured | 9 / 10 | 0 |
| Separate lab coding · Curve | 9 / 10 | 0 |
| Separate lab coding · Stack | 9 / 10 | 0 |
| Separate lab coding · Stack without generated | 9 / 10 | 0 |
| Separate lab coding · fitted ParticleGAN 1200 22 | 9 / 10 | 0 |
| Separate lab coding · fitted ParticleGAN 1200 251 | 9 / 10 | 0 |
| Separate lab coding · original ParticleGAN 1200 22 | 9 / 10 | 0 |
| Separate lab coding · original ParticleGAN 1200 251 | 9 / 10 | 0 |
| Held cell group B · Best component | 8 / 10 | 0 |
| Held cell group B · CellGemma measured | 8 / 10 | 0 |
| Held cell group B · Distribution | 8 / 10 | 0 |
| Held cell group B · Trees | 8 / 10 | 0 |
| Held cell group B · Uniform | 8 / 10 | 0 |
| Held cell group B · fitted ParticleGAN 1200 22 | 8 / 10 | 0 |
| Held cell group B · original ParticleGAN 1200 251 | 8 / 10 | 0 |
| Original training · Best component | 8 / 10 | 0 |
| Original training · CellGemma generated | 8 / 10 | 0 |
| Original training · Trees | 8 / 10 | 0 |
| Separate lab coding · Best component | 8 / 10 | 0 |
| Separate lab coding · CellGemma generated | 8 / 10 | 0 |
| Separate lab coding · Trees | 8 / 10 | 0 |
| Held cell group B · CellGemma generated | 7 / 10 | 0 |
| Original training · Distribution | 7 / 10 | 0 |
| Original training · Uniform | 7 / 10 | 0 |
| Separate lab coding · Distribution | 7 / 10 | 0 |
| Separate lab coding · Uniform | 7 / 10 | 0 |
| Held cell group B · Highest level | 3 / 10 | 0 |
| Original training · Highest level | 3 / 10 | 0 |
| Separate lab coding · Highest level | 3 / 10 | 0 |
| Held cell group B · Lowest PRISM median | 2 / 10 | 0 |
| Held cell group B · Median | 2 / 10 | 0 |
| Original training · Lowest PRISM median | 2 / 10 | 0 |
| Original training · Median | 2 / 10 | 0 |
| Separate lab coding · Lowest PRISM median | 2 / 10 | 0 |
| Separate lab coding · Median | 2 / 10 | 0 |

### Corrected lab indicators · Sanger with solvent controls

A hit means growth below 80% of control on a second test. It flags an issue for review. Retrospective check on 34 compounds. Each list selects ten distinct compounds at a specific level. A growth result cannot establish patient benefit. Replayed after seeing the earlier results. Same medicines and outcomes. [Source](research/treatment/growth_transfer/SOURCE_FIX.md) · [Registered lists](research/rounds/2026-12-19-source-gdsc2/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Exclude shared scans · original ParticleGAN 1200 22 | 9 / 10 | 0 |
| Exclude shared scans · Distribution | 8 / 10 | 0 |
| Exclude shared scans · Uniform | 8 / 10 | 0 |
| More lab data · CellGemma measured | 8 / 10 | 0 |
| More lab data · Distribution | 8 / 10 | 0 |
| More lab data · Uniform | 8 / 10 | 0 |
| More lab data · original ParticleGAN 1200 22 | 8 / 10 | 0 |
| Original training · Uniform | 8 / 10 | 0 |
| Original training · v17 ParticleGAN repeat | 8 / 10 | 0 |
| Separate lab coding · Uniform | 8 / 10 | 0 |
| Exclude shared scans · CellGemma generated | 7 / 10 | 0 |
| Exclude shared scans · CellGemma measured | 7 / 10 | 0 |
| Exclude shared scans · Curve | 7 / 10 | 0 |
| Exclude shared scans · original ParticleGAN 1200 251 | 7 / 10 | 0 |
| More lab data · CellGemma generated | 7 / 10 | 0 |
| More lab data · Curve | 7 / 10 | 0 |
| Original training · CellGemma generated | 7 / 10 | 0 |
| Original training · CellGemma measured | 7 / 10 | 0 |
| Original training · Curve | 7 / 10 | 0 |
| Original training · Distribution | 7 / 10 | 0 |
| Original training · original ParticleGAN 1200 22 | 7 / 10 | 0 |
| Original training · original ParticleGAN 1200 251 | 7 / 10 | 0 |
| Original training · v17 Reordered diagnostic | 7 / 10 | 0 |
| Separate lab coding · CellGemma generated | 7 / 10 | 0 |
| Separate lab coding · CellGemma measured | 7 / 10 | 0 |
| Separate lab coding · Curve | 7 / 10 | 0 |
| Separate lab coding · Distribution | 7 / 10 | 0 |
| Separate lab coding · original ParticleGAN 1200 22 | 7 / 10 | 0 |
| Separate lab coding · original ParticleGAN 1200 251 | 7 / 10 | 0 |
| More lab data · Stack without generated | 6 / 10 | 0 |
| More lab data · fitted ParticleGAN 1200 22 | 6 / 10 | 0 |
| More lab data · fitted ParticleGAN 1200 251 | 6 / 10 | 0 |
| More lab data · original ParticleGAN 1200 251 | 6 / 10 | 0 |
| Original training · Stack | 6 / 10 | 0 |
| Original training · fitted ParticleGAN 1200 22 | 6 / 10 | 0 |
| Original training · fitted ParticleGAN 1200 251 | 6 / 10 | 0 |
| Separate lab coding · Stack | 6 / 10 | 0 |
| Separate lab coding · fitted ParticleGAN 1200 22 | 6 / 10 | 0 |
| Exclude shared scans · fitted ParticleGAN 1200 22 | 5 / 10 | 0 |
| More lab data · Best component | 5 / 10 | 0 |
| More lab data · Stack | 5 / 10 | 0 |
| More lab data · Trees | 5 / 10 | 0 |
| Original training · Stack without generated | 5 / 10 | 0 |
| Separate lab coding · Stack without generated | 5 / 10 | 0 |
| Separate lab coding · fitted ParticleGAN 1200 251 | 5 / 10 | 0 |
| Exclude shared scans · Highest level | 4 / 10 | 0 |
| Exclude shared scans · Stack | 4 / 10 | 0 |
| Exclude shared scans · Stack without generated | 4 / 10 | 0 |
| More lab data · Highest level | 4 / 10 | 0 |
| Original training · Highest level | 4 / 10 | 0 |
| Separate lab coding · Highest level | 4 / 10 | 0 |
| Exclude shared scans · Best component | 3 / 10 | 0 |
| Exclude shared scans · Lowest PRISM median | 3 / 10 | 0 |
| Exclude shared scans · Median | 3 / 10 | 0 |
| Exclude shared scans · Trees | 3 / 10 | 0 |
| Exclude shared scans · fitted ParticleGAN 1200 251 | 3 / 10 | 0 |
| More lab data · Lowest PRISM median | 3 / 10 | 0 |
| More lab data · Median | 3 / 10 | 0 |
| Original training · Best component | 3 / 10 | 0 |
| Original training · Lowest PRISM median | 3 / 10 | 0 |
| Original training · Median | 3 / 10 | 0 |
| Original training · Trees | 3 / 10 | 0 |
| Separate lab coding · Best component | 3 / 10 | 0 |
| Separate lab coding · Lowest PRISM median | 3 / 10 | 0 |
| Separate lab coding · Median | 3 / 10 | 0 |
| Separate lab coding · Trees | 3 / 10 | 0 |

### Corrected lab indicators · Sanger with solvent controls · held cell group A

A hit means growth below 80% of control on a second test. It flags an issue for review. Retrospective check on 34 compounds. Each list selects ten distinct compounds at a specific level. A growth result cannot establish patient benefit. Replayed after seeing the earlier results. Same medicines and outcomes. [Source](research/treatment/growth_transfer/SOURCE_FIX.md) · [Registered lists](research/rounds/2026-12-19-source-gdsc2-cells-a/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Held cell group A · Uniform | 8 / 10 | 0 |
| Original training · Uniform | 8 / 10 | 0 |
| Original training · v17 ParticleGAN repeat | 8 / 10 | 0 |
| Separate lab coding · Uniform | 8 / 10 | 0 |
| Held cell group A · CellGemma generated | 7 / 10 | 0 |
| Held cell group A · CellGemma measured | 7 / 10 | 0 |
| Held cell group A · Curve | 7 / 10 | 0 |
| Held cell group A · Distribution | 7 / 10 | 0 |
| Held cell group A · fitted ParticleGAN 1200 22 | 7 / 10 | 0 |
| Held cell group A · original ParticleGAN 1200 22 | 7 / 10 | 0 |
| Original training · CellGemma generated | 7 / 10 | 0 |
| Original training · CellGemma measured | 7 / 10 | 0 |
| Original training · Curve | 7 / 10 | 0 |
| Original training · Distribution | 7 / 10 | 0 |
| Original training · original ParticleGAN 1200 22 | 7 / 10 | 0 |
| Original training · original ParticleGAN 1200 251 | 7 / 10 | 0 |
| Original training · v17 Reordered diagnostic | 7 / 10 | 0 |
| Separate lab coding · CellGemma generated | 7 / 10 | 0 |
| Separate lab coding · CellGemma measured | 7 / 10 | 0 |
| Separate lab coding · Curve | 7 / 10 | 0 |
| Separate lab coding · Distribution | 7 / 10 | 0 |
| Separate lab coding · original ParticleGAN 1200 22 | 7 / 10 | 0 |
| Separate lab coding · original ParticleGAN 1200 251 | 7 / 10 | 0 |
| Held cell group A · Best component | 6 / 10 | 0 |
| Held cell group A · Stack | 6 / 10 | 0 |
| Held cell group A · Stack without generated | 6 / 10 | 0 |
| Held cell group A · Trees | 6 / 10 | 0 |
| Held cell group A · fitted ParticleGAN 1200 251 | 6 / 10 | 0 |
| Held cell group A · original ParticleGAN 1200 251 | 6 / 10 | 0 |
| Original training · Stack | 6 / 10 | 0 |
| Original training · Stack without generated | 6 / 10 | 0 |
| Original training · fitted ParticleGAN 1200 22 | 6 / 10 | 0 |
| Original training · fitted ParticleGAN 1200 251 | 6 / 10 | 0 |
| Separate lab coding · Stack | 6 / 10 | 0 |
| Separate lab coding · Stack without generated | 6 / 10 | 0 |
| Separate lab coding · fitted ParticleGAN 1200 22 | 6 / 10 | 0 |
| Separate lab coding · fitted ParticleGAN 1200 251 | 6 / 10 | 0 |
| Held cell group A · Highest level | 4 / 10 | 0 |
| Original training · Highest level | 4 / 10 | 0 |
| Separate lab coding · Highest level | 4 / 10 | 0 |
| Held cell group A · Lowest PRISM median | 3 / 10 | 0 |
| Held cell group A · Median | 3 / 10 | 0 |
| Original training · Best component | 3 / 10 | 0 |
| Original training · Lowest PRISM median | 3 / 10 | 0 |
| Original training · Median | 3 / 10 | 0 |
| Original training · Trees | 3 / 10 | 0 |
| Separate lab coding · Best component | 3 / 10 | 0 |
| Separate lab coding · Lowest PRISM median | 3 / 10 | 0 |
| Separate lab coding · Median | 3 / 10 | 0 |
| Separate lab coding · Trees | 3 / 10 | 0 |

### Corrected lab indicators · Sanger with solvent controls · held cell group B

A hit means growth below 80% of control on a second test. It flags an issue for review. Retrospective check on 34 compounds. Each list selects ten distinct compounds at a specific level. A growth result cannot establish patient benefit. Replayed after seeing the earlier results. Same medicines and outcomes. [Source](research/treatment/growth_transfer/SOURCE_FIX.md) · [Registered lists](research/rounds/2026-12-19-source-gdsc2-cells-b/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Held cell group B · CellGemma measured | 8 / 10 | 0 |
| Held cell group B · Uniform | 8 / 10 | 0 |
| Original training · Uniform | 8 / 10 | 0 |
| Original training · v17 ParticleGAN repeat | 8 / 10 | 0 |
| Separate lab coding · Uniform | 8 / 10 | 0 |
| Held cell group B · CellGemma generated | 7 / 10 | 0 |
| Held cell group B · Curve | 7 / 10 | 0 |
| Held cell group B · Distribution | 7 / 10 | 0 |
| Held cell group B · original ParticleGAN 1200 22 | 7 / 10 | 0 |
| Held cell group B · original ParticleGAN 1200 251 | 7 / 10 | 0 |
| Original training · CellGemma generated | 7 / 10 | 0 |
| Original training · CellGemma measured | 7 / 10 | 0 |
| Original training · Curve | 7 / 10 | 0 |
| Original training · Distribution | 7 / 10 | 0 |
| Original training · original ParticleGAN 1200 22 | 7 / 10 | 0 |
| Original training · original ParticleGAN 1200 251 | 7 / 10 | 0 |
| Original training · v17 Reordered diagnostic | 7 / 10 | 0 |
| Separate lab coding · CellGemma generated | 7 / 10 | 0 |
| Separate lab coding · CellGemma measured | 7 / 10 | 0 |
| Separate lab coding · Curve | 7 / 10 | 0 |
| Separate lab coding · Distribution | 7 / 10 | 0 |
| Separate lab coding · original ParticleGAN 1200 22 | 7 / 10 | 0 |
| Separate lab coding · original ParticleGAN 1200 251 | 7 / 10 | 0 |
| Held cell group B · Best component | 6 / 10 | 0 |
| Held cell group B · Stack | 6 / 10 | 0 |
| Held cell group B · Stack without generated | 6 / 10 | 0 |
| Held cell group B · Trees | 6 / 10 | 0 |
| Held cell group B · fitted ParticleGAN 1200 22 | 6 / 10 | 0 |
| Held cell group B · fitted ParticleGAN 1200 251 | 6 / 10 | 0 |
| Original training · Stack | 6 / 10 | 0 |
| Original training · Stack without generated | 6 / 10 | 0 |
| Original training · fitted ParticleGAN 1200 22 | 6 / 10 | 0 |
| Original training · fitted ParticleGAN 1200 251 | 6 / 10 | 0 |
| Separate lab coding · Stack | 6 / 10 | 0 |
| Separate lab coding · Stack without generated | 6 / 10 | 0 |
| Separate lab coding · fitted ParticleGAN 1200 22 | 6 / 10 | 0 |
| Separate lab coding · fitted ParticleGAN 1200 251 | 6 / 10 | 0 |
| Held cell group B · Highest level | 4 / 10 | 0 |
| Original training · Highest level | 4 / 10 | 0 |
| Separate lab coding · Highest level | 4 / 10 | 0 |
| Held cell group B · Lowest PRISM median | 3 / 10 | 0 |
| Held cell group B · Median | 3 / 10 | 0 |
| Original training · Best component | 3 / 10 | 0 |
| Original training · Lowest PRISM median | 3 / 10 | 0 |
| Original training · Median | 3 / 10 | 0 |
| Original training · Trees | 3 / 10 | 0 |
| Separate lab coding · Best component | 3 / 10 | 0 |
| Separate lab coding · Lowest PRISM median | 3 / 10 | 0 |
| Separate lab coding · Median | 3 / 10 | 0 |
| Separate lab coding · Trees | 3 / 10 | 0 |

### Corrected lab indicators · NCI and CTRP

A hit means growth below 80% of control on a second test. It flags an issue for review. Retrospective check on 104 compounds. Each list selects ten distinct compounds at a specific level. A growth result cannot establish patient benefit. Replayed after seeing the earlier results. Same medicines and outcomes. [Source](research/treatment/growth_transfer/SOURCE_FIX.md) · [Registered lists](research/rounds/2026-12-19-source-other-labs/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Exclude shared scans · CellGemma generated | 10 / 10 | 0 |
| Exclude shared scans · CellGemma measured | 10 / 10 | 0 |
| Exclude shared scans · Stack | 10 / 10 | 0 |
| Exclude shared scans · Uniform | 10 / 10 | 0 |
| Exclude shared scans · original ParticleGAN 1200 22 | 10 / 10 | 0 |
| Exclude shared scans · original ParticleGAN 1200 251 | 10 / 10 | 0 |
| More lab data · Curve | 10 / 10 | 0 |
| More lab data · Uniform | 10 / 10 | 0 |
| More lab data · fitted ParticleGAN 1200 22 | 10 / 10 | 0 |
| More lab data · original ParticleGAN 1200 22 | 10 / 10 | 0 |
| More lab data · original ParticleGAN 1200 251 | 10 / 10 | 0 |
| Original training · CellGemma generated | 10 / 10 | 0 |
| Original training · CellGemma measured | 10 / 10 | 0 |
| Original training · Stack without generated | 10 / 10 | 0 |
| Original training · Uniform | 10 / 10 | 0 |
| Original training · fitted ParticleGAN 1200 251 | 10 / 10 | 0 |
| Original training · original ParticleGAN 1200 22 | 10 / 10 | 0 |
| Original training · original ParticleGAN 1200 251 | 10 / 10 | 0 |
| Original training · v17 ParticleGAN repeat | 10 / 10 | 0 |
| Original training · v17 Reordered diagnostic | 10 / 10 | 0 |
| Separate lab coding · CellGemma generated | 10 / 10 | 0 |
| Separate lab coding · Stack | 10 / 10 | 0 |
| Separate lab coding · Stack without generated | 10 / 10 | 0 |
| Separate lab coding · Uniform | 10 / 10 | 0 |
| Separate lab coding · fitted ParticleGAN 1200 22 | 10 / 10 | 0 |
| Separate lab coding · fitted ParticleGAN 1200 251 | 10 / 10 | 0 |
| Separate lab coding · original ParticleGAN 1200 22 | 10 / 10 | 0 |
| Separate lab coding · original ParticleGAN 1200 251 | 10 / 10 | 0 |
| Exclude shared scans · Curve | 9 / 10 | 0 |
| Exclude shared scans · Distribution | 9 / 10 | 0 |
| Exclude shared scans · Stack without generated | 9 / 10 | 0 |
| Exclude shared scans · fitted ParticleGAN 1200 22 | 9 / 10 | 0 |
| Exclude shared scans · fitted ParticleGAN 1200 251 | 9 / 10 | 0 |
| More lab data · CellGemma generated | 9 / 10 | 0 |
| More lab data · CellGemma measured | 9 / 10 | 0 |
| More lab data · Distribution | 9 / 10 | 0 |
| More lab data · Stack | 9 / 10 | 0 |
| More lab data · Stack without generated | 9 / 10 | 0 |
| More lab data · fitted ParticleGAN 1200 251 | 9 / 10 | 0 |
| Original training · Best component | 9 / 10 | 0 |
| Original training · Curve | 9 / 10 | 0 |
| Original training · Distribution | 9 / 10 | 0 |
| Original training · Stack | 9 / 10 | 0 |
| Original training · Trees | 9 / 10 | 0 |
| Original training · fitted ParticleGAN 1200 22 | 9 / 10 | 0 |
| Separate lab coding · Best component | 9 / 10 | 0 |
| Separate lab coding · CellGemma measured | 9 / 10 | 0 |
| Separate lab coding · Curve | 9 / 10 | 0 |
| Separate lab coding · Distribution | 9 / 10 | 0 |
| Separate lab coding · Trees | 9 / 10 | 0 |
| More lab data · Best component | 8 / 10 | 0 |
| More lab data · Trees | 8 / 10 | 0 |
| Exclude shared scans · Best component | 7 / 10 | 0 |
| Exclude shared scans · Trees | 7 / 10 | 0 |
| Exclude shared scans · Highest level | 4 / 10 | 0 |
| Exclude shared scans · Lowest PRISM median | 4 / 10 | 0 |
| Exclude shared scans · Median | 4 / 10 | 0 |
| More lab data · Highest level | 4 / 10 | 0 |
| More lab data · Lowest PRISM median | 4 / 10 | 0 |
| More lab data · Median | 4 / 10 | 0 |
| Original training · Highest level | 4 / 10 | 0 |
| Original training · Lowest PRISM median | 4 / 10 | 0 |
| Original training · Median | 4 / 10 | 0 |
| Separate lab coding · Highest level | 4 / 10 | 0 |
| Separate lab coding · Lowest PRISM median | 4 / 10 | 0 |
| Separate lab coding · Median | 4 / 10 | 0 |

### COPD · second airway donor on the shared list

Higher four-day airway growth reporter in donor 2a. No claim of repair. Five per held group. One donor available where stated. 774 shared compounds. [Source](research/treatment/current_v17/THREE_GROWTH_PLAN.md) · [Registered lists](research/rounds/2026-12-20-airway-growth/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Break ties with donor 1 | 10 / 20 | 0 |
| First regression | 10 / 20 | 0 |
| First score | 10 / 20 | 0 |
| Forced ParticleGAN | 10 / 20 | 0 |
| Fresh | 10 / 20 | 0 |
| Local | 10 / 20 | 0 |
| Pairs / Forced ParticleGAN | 10 / 20 | 0 |
| Pairs / Fresh | 10 / 20 | 0 |
| Pairs / Local | 10 / 20 | 0 |
| Pairs / ParticleGAN | 10 / 20 | 0 |
| Pairs / ParticleGAN 22 | 10 / 20 | 0 |
| Pairs / ParticleGAN 251 | 10 / 20 | 0 |
| Pairs / Starting winner | 10 / 20 | 0 |
| ParticleGAN | 10 / 20 | 0 |
| ParticleGAN 22 | 10 / 20 | 0 |
| ParticleGAN 251 | 10 / 20 | 0 |
| Ridge | 10 / 20 | 0 |
| Scaled first | 10 / 20 | 0 |
| Similar first values | 10 / 20 | 0 |
| Starting winner | 10 / 20 | 0 |
| Without CellGemma / Forced ParticleGAN | 10 / 20 | 0 |
| Without CellGemma / Fresh | 10 / 20 | 0 |
| Without CellGemma / Local | 10 / 20 | 0 |
| Without CellGemma / ParticleGAN | 10 / 20 | 0 |
| Without CellGemma / ParticleGAN 22 | 10 / 20 | 0 |
| Without CellGemma / ParticleGAN 251 | 10 / 20 | 0 |
| Without CellGemma / Starting winner | 10 / 20 | 0 |
| Without generated / Fresh | 10 / 20 | 0 |
| Without generated / Local | 10 / 20 | 0 |
| Without generated / ParticleGAN | 10 / 20 | 0 |
| Without generated / ParticleGAN 22 | 10 / 20 | 0 |
| Without generated / ParticleGAN 251 | 10 / 20 | 0 |
| Without generated / Starting winner | 10 / 20 | 0 |
| Example mean | 9 / 20 | 0 |
| First detail B | 9 / 20 | 0 |
| Full regression | 9 / 20 | 0 |
| Pairs / Example mean | 9 / 20 | 0 |
| Without CellGemma / Example mean | 9 / 20 | 0 |
| Without generated / Example mean | 9 / 20 | 0 |
| Without generated / Forced ParticleGAN | 9 / 20 | 0 |
| Similar first hits | 8 / 20 | 0 |
| First detail A | 4 / 20 | 0 |
| Equal vote | 2 / 20 | 0 |
| Pairs without first / Example mean | 1 / 20 | 0 |
| Without first / Example mean | 1 / 20 | 0 |
| Without first / Forced ParticleGAN | 1 / 20 | 0 |
| Without first / Fresh | 1 / 20 | 0 |
| Without first / Local | 1 / 20 | 0 |
| Without first / ParticleGAN | 1 / 20 | 0 |
| Without first / ParticleGAN 22 | 1 / 20 | 0 |
| Without first / ParticleGAN 251 | 1 / 20 | 0 |
| Without first / Starting winner | 1 / 20 | 0 |
| CellGemma generated ridge | 0 / 20 | 0 |
| CellGemma measured ridge | 0 / 20 | 0 |
| CellGemma projected ridge | 0 / 20 | 0 |
| CellGemma reference ridge | 0 / 20 | 0 |
| Chemistry neighbors | 0 / 20 | 0 |
| Chemistry ridge | 0 / 20 | 0 |
| Count at 10 | 0 / 20 | 0 |
| Count at 3.33 | 0 / 20 | 0 |
| Drug regression | 0 / 20 | 0 |
| Image ridge | 0 / 20 | 0 |
| Pairs without first / Forced ParticleGAN | 0 / 20 | 0 |
| Pairs without first / Fresh | 0 / 20 | 0 |
| Pairs without first / Local | 0 / 20 | 0 |
| Pairs without first / ParticleGAN | 0 / 20 | 0 |
| Pairs without first / ParticleGAN 22 | 0 / 20 | 0 |
| Pairs without first / ParticleGAN 251 | 0 / 20 | 0 |
| Pairs without first / Starting winner | 0 / 20 | 0 |
| RNA ridge | 0 / 20 | 0 |

### COPD · all blood tests

A pass means an opposing gene change in all three people with a check on cell proportions at 1 µM. This cannot show treatment benefit. Ten choices from 121 drugs. Retrospective test. [Source](research/treatment/current_v17/BLOOD_PLAN.md) · [Registered lists](research/rounds/2026-12-20-blood-all/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| All genes with CellGemma | 0 / 10 | 0 |
| Alphabetical | 0 / 10 | 0 |
| Compressed with CellGemma | 0 / 10 | 0 |
| Control cells with CellGemma | 0 / 10 | 0 |
| Control cells without blank correction | 0 / 10 | 0 |
| Earlier tissue with CellGemma | 0 / 10 | 0 |
| ParticleGAN with CellGemma | 0 / 10 | 0 |
| ParticleGAN without blank correction | 0 / 10 | 0 |
| Selected genes with CellGemma | 0 / 10 | 0 |

### COPD · two screens at similar amounts

A pass means an opposing gene change in all three people with a check on cell proportions at 1 µM. This cannot show treatment benefit. Ten choices from 107 drugs. Retrospective test. [Source](research/treatment/current_v17/BLOOD_SECOND_PLAN.md) · [Registered lists](research/rounds/2026-12-20-blood-compare/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| All genes with CellGemma | 0 / 10 | 0 |
| Alphabetical | 0 / 10 | 0 |
| Average of starting finalists | 0 / 10 | 0 |
| Best single score in training | 0 / 10 | 0 |
| Best starting weights | 0 / 10 | 0 |
| Compressed with CellGemma | 0 / 10 | 0 |
| Control cells with CellGemma | 0 / 10 | 0 |
| Control cells without blank correction | 0 / 10 | 0 |
| Earlier tissue with CellGemma | 0 / 10 | 0 |
| Equal weights | 0 / 10 | 0 |
| LINCS with inferred genes, ParticleGAN | 0 / 10 | 0 |
| LINCS with inferred genes, all | 0 / 10 | 0 |
| LINCS with inferred genes, compressed | 0 / 10 | 0 |
| LINCS with inferred genes, selected | 0 / 10 | 0 |
| LINCS, ParticleGAN | 0 / 10 | 0 |
| LINCS, all | 0 / 10 | 0 |
| LINCS, compressed | 0 / 10 | 0 |
| LINCS, selected | 0 / 10 | 0 |
| Measured and CellGemma plus LINCS | 0 / 10 | 0 |
| Measured pair with inferred genes | 0 / 10 | 0 |
| ParticleGAN and CellGemma plus LINCS | 0 / 10 | 0 |
| ParticleGAN pair with inferred genes | 0 / 10 | 0 |
| ParticleGAN search, run 1 | 0 / 10 | 0 |
| ParticleGAN search, run 2 | 0 / 10 | 0 |
| ParticleGAN weight search | 0 / 10 | 0 |
| ParticleGAN with CellGemma | 0 / 10 | 0 |
| ParticleGAN without blank correction | 0 / 10 | 0 |
| Proposals only, run 1 | 0 / 10 | 0 |
| Proposals only, run 2 | 0 / 10 | 0 |
| Proposed weights only | 0 / 10 | 0 |
| Random search | 0 / 10 | 0 |
| Selected genes with CellGemma | 0 / 10 | 0 |
| Six inputs without generation | 0 / 10 | 0 |
| Small changes to finalists | 0 / 10 | 0 |

### COPD · two screens at the same amount

A pass means an opposing gene change in all three people with a check on cell proportions at 1 µM. This cannot show treatment benefit. Ten choices from 32 drugs. Retrospective test. [Source](research/treatment/current_v17/BLOOD_SECOND_PLAN.md) · [Registered lists](research/rounds/2026-12-20-blood-exact/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| All genes with CellGemma | 0 / 10 | 0 |
| Alphabetical | 0 / 10 | 0 |
| Average of starting finalists | 0 / 10 | 0 |
| Best single score in training | 0 / 10 | 0 |
| Best starting weights | 0 / 10 | 0 |
| Compressed with CellGemma | 0 / 10 | 0 |
| Control cells with CellGemma | 0 / 10 | 0 |
| Control cells without blank correction | 0 / 10 | 0 |
| Earlier tissue with CellGemma | 0 / 10 | 0 |
| Equal weights | 0 / 10 | 0 |
| LINCS with inferred genes, ParticleGAN | 0 / 10 | 0 |
| LINCS with inferred genes, all | 0 / 10 | 0 |
| LINCS with inferred genes, compressed | 0 / 10 | 0 |
| LINCS with inferred genes, selected | 0 / 10 | 0 |
| LINCS, ParticleGAN | 0 / 10 | 0 |
| LINCS, all | 0 / 10 | 0 |
| LINCS, compressed | 0 / 10 | 0 |
| LINCS, selected | 0 / 10 | 0 |
| Measured and CellGemma plus LINCS | 0 / 10 | 0 |
| Measured pair with inferred genes | 0 / 10 | 0 |
| ParticleGAN and CellGemma plus LINCS | 0 / 10 | 0 |
| ParticleGAN pair with inferred genes | 0 / 10 | 0 |
| ParticleGAN search, run 1 | 0 / 10 | 0 |
| ParticleGAN search, run 2 | 0 / 10 | 0 |
| ParticleGAN weight search | 0 / 10 | 0 |
| ParticleGAN with CellGemma | 0 / 10 | 0 |
| ParticleGAN without blank correction | 0 / 10 | 0 |
| Proposals only, run 1 | 0 / 10 | 0 |
| Proposals only, run 2 | 0 / 10 | 0 |
| Proposed weights only | 0 / 10 | 0 |
| Random search | 0 / 10 | 0 |
| Selected genes with CellGemma | 0 / 10 | 0 |
| Six inputs without generation | 0 / 10 | 0 |
| Small changes to finalists | 0 / 10 | 0 |

### COPD · can other cells pick a bronchial response?

Two positive RNA scores in bronchial cells at one amount. No function or safety test. Historical test. Ten of 80 drug, amount and series combinations, each measured twice. [Source](research/treatment/current_v17/BRONCHIAL_PLAN.md) · [Registered lists](research/rounds/2026-12-20-bronchial/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| A549 compressed_half | 8 / 10 | 0 |
| A549 direct_half | 8 / 10 | 0 |
| A549 ParticleGAN | 7 / 10 | 0 |
| A549 ParticleGAN_half | 7 / 10 | 0 |
| A549 compressed | 7 / 10 | 0 |
| A549 seed_22 | 7 / 10 | 0 |
| A549 seed_251 | 7 / 10 | 0 |
| A549 step_1500 | 7 / 10 | 0 |
| A549 step_750 | 7 / 10 | 0 |
| Other ParticleGAN | 7 / 10 | 0 |
| Other ParticleGAN_half | 7 / 10 | 0 |
| Other compressed | 7 / 10 | 0 |
| Other compressed_half | 7 / 10 | 0 |
| Other direct | 7 / 10 | 0 |
| Other direct_half | 7 / 10 | 0 |
| Other seed_22 | 7 / 10 | 0 |
| Other seed_251 | 7 / 10 | 0 |
| Other step_1500 | 7 / 10 | 0 |
| Other step_750 | 7 / 10 | 0 |
| Panel ParticleGAN | 7 / 10 | 0 |
| Panel ParticleGAN_half | 7 / 10 | 0 |
| Panel compressed | 7 / 10 | 0 |
| Panel direct | 7 / 10 | 0 |
| Panel direct_half | 7 / 10 | 0 |
| Panel seed_22 | 7 / 10 | 0 |
| Panel seed_251 | 7 / 10 | 0 |
| Panel step_1500 | 7 / 10 | 0 |
| Panel step_750 | 7 / 10 | 0 |
| A549 direct | 6 / 10 | 0 |
| Panel compressed_half | 6 / 10 | 0 |
| Other Low counts | 4 / 10 | 0 |
| Panel Low counts | 4 / 10 | 0 |
| A549 Low counts | 2 / 10 | 0 |

### COPD · which tests need a closer look?

A pass here means we correctly flagged low airway growth in either donor. It is a laboratory warning. Historical check. Five choices per held group of drug families. Finding a warning does not count as a treatment success. [Source](research/treatment/current_v17/WARNING_PLAN.md) · [Registered lists](research/rounds/2026-12-20-cell-warnings/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Average of 6 lab scores | 2 / 20 | 0 |
| Chemistry neighbors | 2 / 20 | 0 |
| Chemistry ridge | 2 / 20 | 0 |
| Example mean | 2 / 20 | 0 |
| Image change | 2 / 20 | 0 |
| All inputs ridge | 1 / 20 | 0 |
| Availability only | 1 / 20 | 0 |
| Average of 16 | 1 / 20 | 0 |
| CellGemma generated ridge | 1 / 20 | 0 |
| CellGemma reference length | 1 / 20 | 0 |
| CellGemma reference ridge | 1 / 20 | 0 |
| Chemistry only | 1 / 20 | 0 |
| Count at 10 | 1 / 20 | 0 |
| Count at 3.33 | 1 / 20 | 0 |
| Image agreement | 1 / 20 | 0 |
| Image ridge | 1 / 20 | 0 |
| Lab and chemistry | 1 / 20 | 0 |
| No generated profile | 1 / 20 | 0 |
| Original best | 1 / 20 | 0 |
| RNA ridge | 1 / 20 | 0 |
| Shuffled training | 1 / 20 | 0 |
| CellGemma generated length | 0 / 20 | 0 |
| CellGemma measured length | 0 / 20 | 0 |
| CellGemma measured ridge | 0 / 20 | 0 |
| CellGemma projected length | 0 / 20 | 0 |
| CellGemma projected ridge | 0 / 20 | 0 |
| Local search | 0 / 20 | 0 |
| ParticleGAN | 0 / 20 | 0 |
| ParticleGAN 22 | 0 / 20 | 0 |
| ParticleGAN 251 | 0 / 20 | 0 |
| Random order | 0 / 20 | 0 |
| Random search | 0 / 20 | 0 |
| Simulated and chemistry | 0 / 20 | 0 |

### Predicting separate control results

Active in both CFTR variant follow-ups. An unresolved result is never counted as a pass. Known outcomes, four held groups of families. Five choices each. [Source](research/treatment/current_v17/COMPONENT_PLAN.md) · [Registered lists](research/rounds/2026-12-20-components/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Combined only / Fresh | 16 / 20 | 0 |
| Combined only / Local | 16 / 20 | 0 |
| Combined only / ParticleGAN | 16 / 20 | 0 |
| Combined only / ParticleGAN 22 | 16 / 20 | 0 |
| Combined only / ParticleGAN 251 | 16 / 20 | 0 |
| Combined only / Starting winner | 16 / 20 | 0 |
| Forest | 16 / 20 | 0 |
| Full models only / Example mean | 16 / 20 | 0 |
| Full models only / Forced ParticleGAN | 16 / 20 | 0 |
| Full models only / Fresh | 16 / 20 | 0 |
| Full models only / Local | 16 / 20 | 0 |
| Full models only / ParticleGAN | 16 / 20 | 0 |
| Full models only / ParticleGAN 22 | 16 / 20 | 0 |
| Full models only / ParticleGAN 251 | 16 / 20 | 0 |
| Full models only / Starting winner | 16 / 20 | 0 |
| Joint Full forest | 16 / 20 | 0 |
| Minimum Full forest | 15 / 20 | 0 |
| Minimum Full logistic | 15 / 20 | 0 |
| Product Full forest | 15 / 20 | 0 |
| Product Full logistic | 15 / 20 | 0 |
| Stack forest | 15 / 20 | 0 |
| Average First logistic | 14 / 20 | 0 |
| Average Full forest | 14 / 20 | 0 |
| Average Full logistic | 14 / 20 | 0 |
| Centered / Forced ParticleGAN | 14 / 20 | 0 |
| Combined only / Example mean | 14 / 20 | 0 |
| Earlier ParticleGAN | 14 / 20 | 0 |
| Full logistic | 14 / 20 | 0 |
| Joint Full logistic | 14 / 20 | 0 |
| Original inputs / Forced ParticleGAN | 14 / 20 | 0 |
| Original inputs / ParticleGAN | 14 / 20 | 0 |
| Original inputs / ParticleGAN 22 | 14 / 20 | 0 |
| Original inputs / ParticleGAN 251 | 14 / 20 | 0 |
| Product First logistic | 14 / 20 | 0 |
| Separate only / ParticleGAN | 14 / 20 | 0 |
| Separate only / ParticleGAN 22 | 14 / 20 | 0 |
| Separate only / ParticleGAN 251 | 14 / 20 | 0 |
| Centered / Fresh | 13 / 20 | 0 |
| Centered / Local | 13 / 20 | 0 |
| Centered / ParticleGAN | 13 / 20 | 0 |
| Centered / ParticleGAN 22 | 13 / 20 | 0 |
| Centered / Starting winner | 13 / 20 | 0 |
| Combined only / Forced ParticleGAN | 13 / 20 | 0 |
| First logistic | 13 / 20 | 0 |
| Fresh | 13 / 20 | 0 |
| Full ridge | 13 / 20 | 0 |
| Joint First logistic | 13 / 20 | 0 |
| Local | 13 / 20 | 0 |
| Original inputs / Example mean | 13 / 20 | 0 |
| Original inputs / Fresh | 13 / 20 | 0 |
| Original inputs / Local | 13 / 20 | 0 |
| Original inputs / Starting winner | 13 / 20 | 0 |
| ParticleGAN 251 | 13 / 20 | 0 |
| Product consensus | 13 / 20 | 0 |
| Separate only / Fresh | 13 / 20 | 0 |
| Separate only / Starting winner | 13 / 20 | 0 |
| Starting winner | 13 / 20 | 0 |
| Centered / Example mean | 12 / 20 | 0 |
| Centered / ParticleGAN 251 | 12 / 20 | 0 |
| Equal vote | 12 / 20 | 0 |
| Example mean | 12 / 20 | 0 |
| Minimum First logistic | 12 / 20 | 0 |
| ParticleGAN | 12 / 20 | 0 |
| ParticleGAN 22 | 12 / 20 | 0 |
| Separate only / Example mean | 12 / 20 | 0 |
| Separate only / Forced ParticleGAN | 12 / 20 | 0 |
| Separate only / Local | 12 / 20 | 0 |
| Stack logistic | 12 / 20 | 0 |
| Stack ridge | 12 / 20 | 0 |
| Forced ParticleGAN | 11 / 20 | 0 |
| Joint First boosting | 11 / 20 | 0 |
| Joint First forest | 11 / 20 | 0 |
| Minimum First forest | 11 / 20 | 0 |
| Readable | 11 / 20 | 0 |
| Average First boosting | 10 / 20 | 0 |
| Minimum First boosting | 10 / 20 | 0 |
| Deposited score | 9 / 20 | 0 |
| Product First boosting | 9 / 20 | 0 |
| Product First forest | 9 / 20 | 0 |
| Average First forest | 6 / 20 | 0 |
| Shuffled / Example mean | 5 / 20 | 0 |
| Shuffled / Forced ParticleGAN | 5 / 20 | 0 |
| Shuffled / Fresh | 5 / 20 | 0 |
| Shuffled / Local | 5 / 20 | 0 |
| Shuffled / ParticleGAN | 5 / 20 | 0 |
| Shuffled / ParticleGAN 22 | 5 / 20 | 0 |
| Shuffled / ParticleGAN 251 | 5 / 20 | 0 |
| Shuffled / Starting winner | 5 / 20 | 0 |

### COPD · what to tell CellGemma about untreated cells

A favorable RNA direction on two bronchial repeats at one amount. No patient outcomes. Ten picks from 72 combinations of drug, level and series. Same 6,934 genes and drug list in all methods. Full computation is primary. [Source](research/treatment/current_v17/CONTROL_PLAN.md) · [Registered lists](research/rounds/2026-12-20-control-cells/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Bronchial controls | 5 / 10 | 0 |
| Bronchial controls (cached) | 5 / 10 | 0 |
| Bronchial plus ParticleGAN (cached) | 5 / 10 | 0 |
| Direct lung | 5 / 10 | 0 |
| Direct lung (cached) | 5 / 10 | 0 |
| Reference lung | 5 / 10 | 0 |
| Reference lung (cached) | 5 / 10 | 0 |
| A549 controls | 4 / 10 | 0 |
| A549 controls (cached) | 4 / 10 | 0 |
| Bronchial plus ParticleGAN | 4 / 10 | 0 |
| Bronchial plus compression | 4 / 10 | 0 |
| Bronchial plus compression (cached) | 4 / 10 | 0 |
| Bronchial plus direct | 4 / 10 | 0 |
| Bronchial plus direct (cached) | 4 / 10 | 0 |
| Compressed lung | 4 / 10 | 0 |
| Compressed lung (cached) | 4 / 10 | 0 |
| ParticleGAN lung | 4 / 10 | 0 |
| ParticleGAN lung (cached) | 4 / 10 | 0 |
| Other bronchial series | 3 / 10 | 0 |
| Other bronchial series (cached) | 3 / 10 | 0 |

### COPD · should we keep the first rule?

A hit identifies low airway growth in either donor. It is a laboratory warning. Retrospective check of training choices. Five places per held group of chemical families, 20 in total. [Source](research/treatment/current_v17/CONTROLLER_PLAN.md) · [Registered lists](research/rounds/2026-12-20-controllers/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Reading / Local search | 4 / 20 | 0 |
| Reading / Local search 22 | 3 / 20 | 0 |
| Reading / Image change | 2 / 20 | 0 |
| Reading / Local search 251 | 2 / 20 | 0 |
| Reading / Random search 251 | 2 / 20 | 0 |
| Reading / Random search with retention 251 | 2 / 20 | 0 |
| Warning / Example mean | 2 / 20 | 0 |
| Warning / Image change | 2 / 20 | 0 |
| Warning / Local search with retention | 2 / 20 | 0 |
| Warning / Proposal mean | 2 / 20 | 0 |
| Reading / Example mean | 1 / 20 | 0 |
| Reading / Input mean | 1 / 20 | 0 |
| Reading / Local search with retention 22 | 1 / 20 | 0 |
| Reading / ParticleGAN | 1 / 20 | 0 |
| Reading / ParticleGAN 22 | 1 / 20 | 0 |
| Reading / Proposal mean | 1 / 20 | 0 |
| Reading / Random search 22 | 1 / 20 | 0 |
| Reading / Ridge | 1 / 20 | 0 |
| Warning / Input mean | 1 / 20 | 0 |
| Warning / Local search with retention 22 | 1 / 20 | 0 |
| Warning / Local search with retention 251 | 1 / 20 | 0 |
| Warning / Negative mean | 1 / 20 | 0 |
| Warning / Original best | 1 / 20 | 0 |
| Warning / ParticleGAN with retention | 1 / 20 | 0 |
| Warning / ParticleGAN with retention 22 | 1 / 20 | 0 |
| Warning / ParticleGAN with retention 251 | 1 / 20 | 0 |
| Warning / Random search with retention | 1 / 20 | 0 |
| Warning / Random search with retention 22 | 1 / 20 | 0 |
| Warning / Random search with retention 251 | 1 / 20 | 0 |
| Warning / Ridge | 1 / 20 | 0 |
| Reading / Local search with retention | 0 / 20 | 0 |
| Reading / Local search with retention 251 | 0 / 20 | 0 |
| Reading / Negative mean | 0 / 20 | 0 |
| Reading / Original best | 0 / 20 | 0 |
| Reading / ParticleGAN 251 | 0 / 20 | 0 |
| Reading / ParticleGAN with retention | 0 / 20 | 0 |
| Reading / ParticleGAN with retention 22 | 0 / 20 | 0 |
| Reading / ParticleGAN with retention 251 | 0 / 20 | 0 |
| Reading / Random search | 0 / 20 | 0 |
| Reading / Random search with retention | 0 / 20 | 0 |
| Reading / Random search with retention 22 | 0 / 20 | 0 |
| Warning / Local search | 0 / 20 | 0 |
| Warning / Local search 22 | 0 / 20 | 0 |
| Warning / Local search 251 | 0 / 20 | 0 |
| Warning / ParticleGAN | 0 / 20 | 0 |
| Warning / ParticleGAN 22 | 0 / 20 | 0 |
| Warning / ParticleGAN 251 | 0 / 20 | 0 |
| Warning / Random search | 0 / 20 | 0 |
| Warning / Random search 22 | 0 / 20 | 0 |
| Warning / Random search 251 | 0 / 20 | 0 |

### COPD breathing questionnaire · molecule ranking

Nominal superiority in copd breathing questionnaire. A test of ranking only. Larger effects, harms and replication are separate. Retrospective. One selected placebo comparison per parent. Includes previously reviewed trials and secondary measures. [Source](research/treatment/current_v17/EVERYDAY_PLAN.md) · [Registered lists](research/rounds/2026-12-20-everyday-structure/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| CellGemma blood 324136 · ParticleGAN | 1 / 4 | 1 |
| CellGemma blood 324136 · complete | 1 / 4 | 1 |
| CellGemma blood 324136 · compressed | 1 / 4 | 1 |
| CellGemma blood 324136 · measured | 1 / 4 | 1 |
| CellGemma tissue and blood · ParticleGAN | 1 / 4 | 1 |
| CellGemma tissue and blood · compressed | 1 / 4 | 2 |
| CellGemma tissue and blood · measured | 1 / 4 | 1 |
| CellGemma tissue difference · ParticleGAN | 1 / 4 | 2 |
| CellGemma tissue difference · compressed | 1 / 4 | 2 |
| CellGemma tissue difference · measured | 1 / 4 | 2 |
| CellGemma tissue · ParticleGAN | 1 / 4 | 2 |
| CellGemma tissue · compressed | 1 / 4 | 2 |
| CellGemma tissue · measured | 1 / 4 | 2 |
| Alphabetical | 0 / 4 | 1 |
| Compressed target | 0 / 4 | 2 |
| Measured target | 0 / 4 | 2 |
| Number of drugs | 0 / 4 | 2 |
| Other indications | 0 / 4 | 3 |
| ParticleGAN target | 0 / 4 | 2 |
| Reference target activity | 0 / 4 | 2 |
| Study size | 0 / 4 | 3 |

### COPD breathing questionnaire · target ranking

Nominal superiority in copd breathing questionnaire. A test of ranking only. Larger effects, harms and replication are separate. Retrospective. One selected placebo comparison per parent. Includes previously reviewed trials and secondary measures. [Source](research/treatment/current_v17/EVERYDAY_PLAN.md) · [Registered lists](research/rounds/2026-12-20-everyday-target/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Alphabetical | 0 / 4 | 1 |
| Compressed target | 0 / 4 | 3 |
| Measured target | 0 / 4 | 1 |
| Number of drugs | 0 / 4 | 2 |
| Other indications | 0 / 4 | 3 |
| ParticleGAN target | 0 / 4 | 3 |
| Reference target activity | 0 / 4 | 2 |
| Study size | 0 / 4 | 3 |

### COPD · growth in a second donor

COPD · growth in a second donor in a historical screen. Laboratory measurements only. Earlier measurement given to the method. Keep related drugs in the same held group. Five choices per group. [Source](research/treatment/current_v17/FIRST_PLAN.md) · [Registered lists](research/rounds/2026-12-20-first/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| First detail B | 8 / 20 | 0 |
| First only / Example mean | 8 / 20 | 0 |
| First only / Forced ParticleGAN | 8 / 20 | 0 |
| First only / Fresh | 8 / 20 | 0 |
| First only / Local | 8 / 20 | 0 |
| First only / ParticleGAN | 8 / 20 | 0 |
| First only / ParticleGAN 22 | 8 / 20 | 0 |
| First only / ParticleGAN 251 | 8 / 20 | 0 |
| First only / Starting winner | 8 / 20 | 0 |
| First regression | 8 / 20 | 0 |
| First score | 8 / 20 | 0 |
| Forced ParticleGAN | 8 / 20 | 0 |
| Fresh | 8 / 20 | 0 |
| Full regression | 8 / 20 | 0 |
| Local | 8 / 20 | 0 |
| ParticleGAN | 8 / 20 | 0 |
| ParticleGAN 22 | 8 / 20 | 0 |
| ParticleGAN 251 | 8 / 20 | 0 |
| Ridge | 8 / 20 | 0 |
| Similar first values | 8 / 20 | 0 |
| Starting winner | 8 / 20 | 0 |
| Without CellGemma / Example mean | 8 / 20 | 0 |
| Without CellGemma / Forced ParticleGAN | 8 / 20 | 0 |
| Without CellGemma / Fresh | 8 / 20 | 0 |
| Without CellGemma / Local | 8 / 20 | 0 |
| Without CellGemma / ParticleGAN | 8 / 20 | 0 |
| Without CellGemma / ParticleGAN 22 | 8 / 20 | 0 |
| Without CellGemma / ParticleGAN 251 | 8 / 20 | 0 |
| Without CellGemma / Starting winner | 8 / 20 | 0 |
| Without generated / Forced ParticleGAN | 8 / 20 | 0 |
| Without generated / Fresh | 8 / 20 | 0 |
| Without generated / Local | 8 / 20 | 0 |
| Without generated / ParticleGAN | 8 / 20 | 0 |
| Without generated / ParticleGAN 22 | 8 / 20 | 0 |
| Without generated / ParticleGAN 251 | 8 / 20 | 0 |
| Without generated / Starting winner | 8 / 20 | 0 |
| Example mean | 6 / 20 | 0 |
| Similar first hits | 6 / 20 | 0 |
| Without generated / Example mean | 6 / 20 | 0 |
| Chemistry ridge | 3 / 20 | 0 |
| Equal vote | 2 / 20 | 0 |
| First detail A | 2 / 20 | 0 |
| CellGemma projected ridge | 1 / 20 | 0 |
| Chemistry neighbors | 1 / 20 | 0 |
| CellGemma generated ridge | 0 / 20 | 0 |
| CellGemma measured ridge | 0 / 20 | 0 |
| CellGemma reference ridge | 0 / 20 | 0 |
| Count at 10 | 0 / 20 | 0 |
| Count at 3.33 | 0 / 20 | 0 |
| Image ridge | 0 / 20 | 0 |
| RNA ridge | 0 / 20 | 0 |
| Without first / Example mean | 0 / 20 | 0 |
| Without first / Forced ParticleGAN | 0 / 20 | 0 |
| Without first / Fresh | 0 / 20 | 0 |
| Without first / Local | 0 / 20 | 0 |
| Without first / ParticleGAN | 0 / 20 | 0 |
| Without first / ParticleGAN 22 | 0 / 20 | 0 |
| Without first / ParticleGAN 251 | 0 / 20 | 0 |
| Without first / Starting winner | 0 / 20 | 0 |

### Learning from the strongest proposals

Active in both CFTR variant follow-ups. A missing result does not count as a pass. Known results. Five picks in each of four groups of held chemical families. [Source](research/treatment/current_v17/ITERATION_PLAN.md) · [Registered lists](research/rounds/2026-12-20-iteration/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Forest | 16 / 20 | 0 |
| Joint Full forest | 16 / 20 | 0 |
| Minimum Full forest | 15 / 20 | 0 |
| Minimum Full logistic | 15 / 20 | 0 |
| Product Full forest | 15 / 20 | 0 |
| Product Full logistic | 15 / 20 | 0 |
| Stack forest | 15 / 20 | 0 |
| Average First logistic | 14 / 20 | 0 |
| Average Full forest | 14 / 20 | 0 |
| Average Full logistic | 14 / 20 | 0 |
| Earlier ParticleGAN | 14 / 20 | 0 |
| Fixed examples | 14 / 20 | 0 |
| Full logistic | 14 / 20 | 0 |
| Joint Full logistic | 14 / 20 | 0 |
| Local round 2 | 14 / 20 | 0 |
| Local round 3 | 14 / 20 | 0 |
| Product First logistic | 14 / 20 | 0 |
| Covariance | 13 / 20 | 0 |
| Covariance round 1 | 13 / 20 | 0 |
| Covariance round 2 | 13 / 20 | 0 |
| Covariance round 3 | 13 / 20 | 0 |
| First logistic | 13 / 20 | 0 |
| Fixed examples round 1 | 13 / 20 | 0 |
| Fixed examples round 3 | 13 / 20 | 0 |
| Fresh | 13 / 20 | 0 |
| Fresh round 1 | 13 / 20 | 0 |
| Fresh round 2 | 13 / 20 | 0 |
| Fresh round 3 | 13 / 20 | 0 |
| Full ridge | 13 / 20 | 0 |
| Joint First logistic | 13 / 20 | 0 |
| Local | 13 / 20 | 0 |
| Local round 1 | 13 / 20 | 0 |
| ParticleGAN | 13 / 20 | 0 |
| ParticleGAN 22 | 13 / 20 | 0 |
| Product consensus | 13 / 20 | 0 |
| Round 1 | 13 / 20 | 0 |
| Round 3 | 13 / 20 | 0 |
| Starting winner | 13 / 20 | 0 |
| Equal vote | 12 / 20 | 0 |
| Example mean | 12 / 20 | 0 |
| Fixed examples round 2 | 12 / 20 | 0 |
| Minimum First logistic | 12 / 20 | 0 |
| ParticleGAN 251 | 12 / 20 | 0 |
| Previous component search | 12 / 20 | 0 |
| Round 2 | 12 / 20 | 0 |
| Stack logistic | 12 / 20 | 0 |
| Stack ridge | 12 / 20 | 0 |
| Joint First boosting | 11 / 20 | 0 |
| Joint First forest | 11 / 20 | 0 |
| Minimum First forest | 11 / 20 | 0 |
| Readable | 11 / 20 | 0 |
| Average First boosting | 10 / 20 | 0 |
| Minimum First boosting | 10 / 20 | 0 |
| Deposited score | 9 / 20 | 0 |
| Product First boosting | 9 / 20 | 0 |
| Product First forest | 9 / 20 | 0 |
| Average First forest | 6 / 20 | 0 |
| Shuffled | 5 / 20 | 0 |

### COPD · higher growth in another compound library

Published ENZO growth Z above 1.96 at 5 µM Five ENZO compounds each. One shared donor. Compare allowing and excluding relatives. [Source](research/treatment/current_v17/LIBRARY_PLAN.md) · [Registered lists](research/rounds/2026-12-20-library/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| strict / Morgan ridge | 3 / 5 | 0 |
| all / Chemical logistic | 2 / 5 | 0 |
| all / Earlier ridge | 2 / 5 | 0 |
| all / Example mean | 2 / 5 | 0 |
| all / Forced ParticleGAN | 2 / 5 | 0 |
| all / Fresh | 2 / 5 | 0 |
| all / Local | 2 / 5 | 0 |
| all / MACCS binary ridge | 2 / 5 | 0 |
| all / MACCS nearest hit | 2 / 5 | 0 |
| all / MACCS ridge | 2 / 5 | 0 |
| all / MACCS three neighbors | 2 / 5 | 0 |
| all / Morgan binary ridge | 2 / 5 | 0 |
| all / Morgan nearest hit | 2 / 5 | 0 |
| all / Morgan ridge | 2 / 5 | 0 |
| all / Morgan three neighbors | 2 / 5 | 0 |
| all / Pairs / Example mean | 2 / 5 | 0 |
| all / Pairs / Forced ParticleGAN | 2 / 5 | 0 |
| all / Pairs / ParticleGAN | 2 / 5 | 0 |
| all / Pairs / ParticleGAN 22 | 2 / 5 | 0 |
| all / Pairs / ParticleGAN 251 | 2 / 5 | 0 |
| all / ParticleGAN | 2 / 5 | 0 |
| all / ParticleGAN 22 | 2 / 5 | 0 |
| all / ParticleGAN 251 | 2 / 5 | 0 |
| all / Starting winner | 2 / 5 | 0 |
| all / Three earlier hits | 2 / 5 | 0 |
| all / Training winner | 2 / 5 | 0 |
| all / Without generated / Example mean | 2 / 5 | 0 |
| all / Without generated / Forced ParticleGAN | 2 / 5 | 0 |
| all / Without generated / Fresh | 2 / 5 | 0 |
| all / Without generated / Local | 2 / 5 | 0 |
| all / Without generated / ParticleGAN | 2 / 5 | 0 |
| all / Without generated / ParticleGAN 22 | 2 / 5 | 0 |
| all / Without generated / ParticleGAN 251 | 2 / 5 | 0 |
| all / Without generated / Starting winner | 2 / 5 | 0 |
| all / Without neural / Example mean | 2 / 5 | 0 |
| all / Without neural / Forced ParticleGAN | 2 / 5 | 0 |
| all / Without neural / Fresh | 2 / 5 | 0 |
| all / Without neural / Local | 2 / 5 | 0 |
| all / Without neural / ParticleGAN | 2 / 5 | 0 |
| all / Without neural / ParticleGAN 22 | 2 / 5 | 0 |
| all / Without neural / ParticleGAN 251 | 2 / 5 | 0 |
| all / Without neural / Starting winner | 2 / 5 | 0 |
| strict / Earlier ridge | 2 / 5 | 0 |
| strict / MACCS ridge | 2 / 5 | 0 |
| strict / Three earlier hits | 2 / 5 | 0 |
| all / Chemical ridge | 1 / 5 | 0 |
| all / Generated ridge | 1 / 5 | 0 |
| all / Linear ridge | 1 / 5 | 0 |
| all / Logistic | 1 / 5 | 0 |
| all / Measured ridge | 1 / 5 | 0 |
| all / Shuffled / Fresh | 1 / 5 | 0 |
| all / Shuffled / Local | 1 / 5 | 0 |
| all / Shuffled / ParticleGAN | 1 / 5 | 0 |
| all / Shuffled / ParticleGAN 22 | 1 / 5 | 0 |
| all / Shuffled / ParticleGAN 251 | 1 / 5 | 0 |
| all / Shuffled / Starting winner | 1 / 5 | 0 |
| strict / Generated ridge | 1 / 5 | 0 |
| strict / MACCS three neighbors | 1 / 5 | 0 |
| strict / Measured ridge | 1 / 5 | 0 |
| strict / Shuffled / Forced ParticleGAN | 1 / 5 | 0 |
| strict / Shuffled / Fresh | 1 / 5 | 0 |
| strict / Shuffled / Local | 1 / 5 | 0 |
| strict / Shuffled / ParticleGAN | 1 / 5 | 0 |
| strict / Shuffled / ParticleGAN 22 | 1 / 5 | 0 |
| strict / Shuffled / ParticleGAN 251 | 1 / 5 | 0 |
| strict / Shuffled / Starting winner | 1 / 5 | 0 |
| strict / Without chemistry / Example mean | 1 / 5 | 0 |
| strict / Without neural / Example mean | 1 / 5 | 0 |
| all / Equal vote | 0 / 5 | 0 |
| all / Generated binary ridge | 0 / 5 | 0 |
| all / Measured binary ridge | 0 / 5 | 0 |
| all / Pairs / Fresh | 0 / 5 | 0 |
| all / Pairs / Local | 0 / 5 | 0 |
| all / Pairs / Starting winner | 0 / 5 | 0 |
| all / Projected binary ridge | 0 / 5 | 0 |
| all / Projected ridge | 0 / 5 | 0 |
| all / Reference binary ridge | 0 / 5 | 0 |
| all / Reference ridge | 0 / 5 | 0 |
| all / Shuffled / Example mean | 0 / 5 | 0 |
| all / Shuffled / Forced ParticleGAN | 0 / 5 | 0 |
| all / Without chemistry / Example mean | 0 / 5 | 0 |
| all / Without chemistry / Forced ParticleGAN | 0 / 5 | 0 |
| all / Without chemistry / Fresh | 0 / 5 | 0 |
| all / Without chemistry / Local | 0 / 5 | 0 |
| all / Without chemistry / ParticleGAN | 0 / 5 | 0 |
| all / Without chemistry / ParticleGAN 22 | 0 / 5 | 0 |
| all / Without chemistry / ParticleGAN 251 | 0 / 5 | 0 |
| all / Without chemistry / Starting winner | 0 / 5 | 0 |
| strict / Chemical logistic | 0 / 5 | 0 |
| strict / Chemical ridge | 0 / 5 | 0 |
| strict / Equal vote | 0 / 5 | 0 |
| strict / Example mean | 0 / 5 | 0 |
| strict / Forced ParticleGAN | 0 / 5 | 0 |
| strict / Fresh | 0 / 5 | 0 |
| strict / Generated binary ridge | 0 / 5 | 0 |
| strict / Linear ridge | 0 / 5 | 0 |
| strict / Local | 0 / 5 | 0 |
| strict / Logistic | 0 / 5 | 0 |
| strict / MACCS binary ridge | 0 / 5 | 0 |
| strict / MACCS nearest hit | 0 / 5 | 0 |
| strict / Measured binary ridge | 0 / 5 | 0 |
| strict / Morgan binary ridge | 0 / 5 | 0 |
| strict / Morgan nearest hit | 0 / 5 | 0 |
| strict / Morgan three neighbors | 0 / 5 | 0 |
| strict / Pairs / Example mean | 0 / 5 | 0 |
| strict / Pairs / Forced ParticleGAN | 0 / 5 | 0 |
| strict / Pairs / Fresh | 0 / 5 | 0 |
| strict / Pairs / Local | 0 / 5 | 0 |
| strict / Pairs / ParticleGAN | 0 / 5 | 0 |
| strict / Pairs / ParticleGAN 22 | 0 / 5 | 0 |
| strict / Pairs / ParticleGAN 251 | 0 / 5 | 0 |
| strict / Pairs / Starting winner | 0 / 5 | 0 |
| strict / ParticleGAN | 0 / 5 | 0 |
| strict / ParticleGAN 22 | 0 / 5 | 0 |
| strict / ParticleGAN 251 | 0 / 5 | 0 |
| strict / Projected binary ridge | 0 / 5 | 0 |
| strict / Projected ridge | 0 / 5 | 0 |
| strict / Reference binary ridge | 0 / 5 | 0 |
| strict / Reference ridge | 0 / 5 | 0 |
| strict / Shuffled / Example mean | 0 / 5 | 0 |
| strict / Starting winner | 0 / 5 | 0 |
| strict / Training winner | 0 / 5 | 0 |
| strict / Without chemistry / Forced ParticleGAN | 0 / 5 | 0 |
| strict / Without chemistry / Fresh | 0 / 5 | 0 |
| strict / Without chemistry / Local | 0 / 5 | 0 |
| strict / Without chemistry / ParticleGAN | 0 / 5 | 0 |
| strict / Without chemistry / ParticleGAN 22 | 0 / 5 | 0 |
| strict / Without chemistry / ParticleGAN 251 | 0 / 5 | 0 |
| strict / Without chemistry / Starting winner | 0 / 5 | 0 |
| strict / Without generated / Example mean | 0 / 5 | 0 |
| strict / Without generated / Forced ParticleGAN | 0 / 5 | 0 |
| strict / Without generated / Fresh | 0 / 5 | 0 |
| strict / Without generated / Local | 0 / 5 | 0 |
| strict / Without generated / ParticleGAN | 0 / 5 | 0 |
| strict / Without generated / ParticleGAN 22 | 0 / 5 | 0 |
| strict / Without generated / ParticleGAN 251 | 0 / 5 | 0 |
| strict / Without generated / Starting winner | 0 / 5 | 0 |
| strict / Without neural / Forced ParticleGAN | 0 / 5 | 0 |
| strict / Without neural / Fresh | 0 / 5 | 0 |
| strict / Without neural / Local | 0 / 5 | 0 |
| strict / Without neural / ParticleGAN | 0 / 5 | 0 |
| strict / Without neural / ParticleGAN 22 | 0 / 5 | 0 |
| strict / Without neural / ParticleGAN 251 | 0 / 5 | 0 |
| strict / Without neural / Starting winner | 0 / 5 | 0 |

### Additional placebo comparisons · CellGemma and molecule

Favorable estimate on one specified primary measure with a two-sided P below 0.05 or a 95% interval excluding no effect. Historical trial lookup. First matching dose, largest additional trial per parent. Distinct clinical outcomes. This does not establish safety or benefit for an individual. [Source](research/treatment/current_v17/MULTI_PLAN.md) · [Registered lists](research/rounds/2026-12-20-more-molecule/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| CellGemma reversal with Compressed change | 4 / 4 | 0 |
| CellGemma reversal with ParticleGAN v21 | 4 / 4 | 0 |
| Number of drugs | 4 / 4 | 0 |
| Other indications | 4 / 4 | 0 |
| CellGemma change with Compressed change | 3 / 4 | 0 |
| CellGemma change with ParticleGAN v21 | 3 / 4 | 0 |
| CellGemma reversal with Measured change | 3 / 4 | 0 |
| Measured change | 3 / 4 | 0 |
| Reference abundance | 3 / 4 | 0 |
| Separate v17 | 3 / 4 | 0 |
| CellGemma change with Measured change | 2 / 4 | 1 |
| Joint v17 | 2 / 4 | 0 |
| Compressed change | 1 / 4 | 2 |
| Enrollment | 1 / 4 | 0 |
| ParticleGAN v21 | 1 / 4 | 2 |

### Additional placebo comparisons · mapped targets

Favorable estimate on one specified primary measure with a two-sided P below 0.05 or a 95% interval excluding no effect. Historical trial lookup. First matching dose, largest additional trial per parent. Distinct clinical outcomes. This does not establish safety or benefit for an individual. [Source](research/treatment/current_v17/MULTI_PLAN.md) · [Registered lists](research/rounds/2026-12-20-more-target/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Number of drugs | 5 / 5 | 0 |
| Other indications | 5 / 5 | 0 |
| Reference abundance | 5 / 5 | 0 |
| Measured change | 4 / 5 | 0 |
| Separate v17 | 3 / 5 | 0 |
| Enrollment | 2 / 5 | 1 |
| Joint v17 | 2 / 5 | 0 |
| Compressed change | 1 / 5 | 2 |
| ParticleGAN v21 | 1 / 5 | 2 |

### Low cell activity · paired ParticleGAN

Low cell activity in the earlier screen. No patient outcomes. Predict two lab measurements. Hold out chemical families and select five per group. [Source](research/treatment/current_v17/PAIRED_PLAN.md) · [Registered lists](research/rounds/2026-12-20-paired/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Input Chemistry neighbors | 3 / 20 | 0 |
| Full lab average | 2 / 20 | 0 |
| Input Image change | 2 / 20 | 0 |
| Lab average | 2 / 20 | 0 |
| Full single ridge | 1 / 20 | 0 |
| Input CellGemma generated ridge | 1 / 20 | 0 |
| Input CellGemma measured ridge | 1 / 20 | 0 |
| Input CellGemma projected ridge | 1 / 20 | 0 |
| Input CellGemma reference length | 1 / 20 | 0 |
| Input Chemistry ridge | 1 / 20 | 0 |
| Input Count at 10 | 1 / 20 | 0 |
| Input Count at 3.33 | 1 / 20 | 0 |
| Input Image agreement | 1 / 20 | 0 |
| Mean | 1 / 20 | 0 |
| No CellGemma 22 | 1 / 20 | 0 |
| No generated state | 1 / 20 | 0 |
| No generated state 22 | 1 / 20 | 0 |
| ParticleGAN E22 22 | 1 / 20 | 0 |
| ParticleGAN E22 251 | 1 / 20 | 0 |
| Ridge | 1 / 20 | 0 |
| Standalone E22 | 1 / 20 | 0 |
| Standalone E22 251 | 1 / 20 | 0 |
| Input CellGemma generated length | 0 / 20 | 0 |
| Input CellGemma measured length | 0 / 20 | 0 |
| Input CellGemma projected length | 0 / 20 | 0 |
| Input CellGemma reference ridge | 0 / 20 | 0 |
| Input Image ridge | 0 / 20 | 0 |
| Input RNA ridge | 0 / 20 | 0 |
| No CellGemma | 0 / 20 | 0 |
| No CellGemma 251 | 0 / 20 | 0 |
| No CellGemma at 100 | 0 / 20 | 0 |
| No generated state 251 | 0 / 20 | 0 |
| No generated state at 100 | 0 / 20 | 0 |
| ParticleGAN E22 | 0 / 20 | 0 |
| ParticleGAN E22 at 100 | 0 / 20 | 0 |
| ParticleGAN v21 search | 0 / 20 | 0 |
| Ridge with guard | 0 / 20 | 0 |
| Single ridge | 0 / 20 | 0 |
| Squared error | 0 / 20 | 0 |
| Squared error 22 | 0 / 20 | 0 |
| Squared error 251 | 0 / 20 | 0 |
| Squared error at 100 | 0 / 20 | 0 |
| Standalone E22 22 | 0 / 20 | 0 |
| Standalone E22 at 100 | 0 / 20 | 0 |

### Do fair training comparisons keep useful airway measurements?

Positive direct bronchial RNA direction twice. No measurement of function or health. Repeat on the same 72 conditions. Exclude both training families before comparing their scores. [Source](research/treatment/current_v17/VOTE_PLAN.md) · [Registered lists](research/rounds/2026-12-20-paired-responses/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Equal votes | 8 / 10 | 0 |
| Paired / Forced ParticleGAN | 8 / 10 | 0 |
| Panel RNA | 8 / 10 | 0 |
| Vote Panel RNA | 8 / 10 | 0 |
| Chemical structure | 7 / 10 | 0 |
| Other direct | 7 / 10 | 0 |
| Panel direct | 7 / 10 | 0 |
| Single / Example mean | 7 / 10 | 0 |
| Vote Chemical structure | 7 / 10 | 0 |
| Vote Other direct | 7 / 10 | 0 |
| Vote Panel direct | 7 / 10 | 0 |
| Without CellGemma / Forced ParticleGAN | 7 / 10 | 0 |
| Without generated / Forced ParticleGAN | 7 / 10 | 0 |
| A549 direct | 6 / 10 | 0 |
| Other RNA | 6 / 10 | 0 |
| Paired / Example mean | 6 / 10 | 0 |
| Paired signed / Original best | 6 / 10 | 0 |
| Paired signed / ParticleGAN 251 | 6 / 10 | 0 |
| Panel ParticleGAN | 6 / 10 | 0 |
| Panel compressed | 6 / 10 | 0 |
| Single signed / Original best | 6 / 10 | 0 |
| Single signed / ParticleGAN 22 | 6 / 10 | 0 |
| Single signed / ParticleGAN 251 | 6 / 10 | 0 |
| Vote A549 direct | 6 / 10 | 0 |
| Vote CellGemma projected | 6 / 10 | 0 |
| Vote Panel ParticleGAN | 6 / 10 | 0 |
| Vote Panel compressed | 6 / 10 | 0 |
| Vote Six direct | 6 / 10 | 0 |
| Without CellGemma / Example mean | 6 / 10 | 0 |
| Without generated / Example mean | 6 / 10 | 0 |
| Eight kernels | 5 / 10 | 0 |
| Paired / Fresh | 5 / 10 | 0 |
| Paired / Local | 5 / 10 | 0 |
| Paired / ParticleGAN | 5 / 10 | 0 |
| Paired / ParticleGAN 22 | 5 / 10 | 0 |
| Paired / ParticleGAN 251 | 5 / 10 | 0 |
| Paired / Starting winner | 5 / 10 | 0 |
| Paired signed / ParticleGAN | 5 / 10 | 0 |
| Single / Forced ParticleGAN | 5 / 10 | 0 |
| Single / Fresh | 5 / 10 | 0 |
| Single / Local | 5 / 10 | 0 |
| Single / ParticleGAN | 5 / 10 | 0 |
| Single / ParticleGAN 22 | 5 / 10 | 0 |
| Single / ParticleGAN 251 | 5 / 10 | 0 |
| Single / Starting winner | 5 / 10 | 0 |
| Single signed / Example mean | 5 / 10 | 0 |
| Single signed / Local search | 5 / 10 | 0 |
| Single signed / ParticleGAN | 5 / 10 | 0 |
| Three RNA panels | 5 / 10 | 0 |
| Vote CellGemma direct | 5 / 10 | 0 |
| Vote CellGemma generated | 5 / 10 | 0 |
| Vote CellGemma reference | 5 / 10 | 0 |
| Vote Other RNA | 5 / 10 | 0 |
| Without CellGemma / Fresh | 5 / 10 | 0 |
| Without CellGemma / Local | 5 / 10 | 0 |
| Without CellGemma / ParticleGAN | 5 / 10 | 0 |
| Without CellGemma / ParticleGAN 22 | 5 / 10 | 0 |
| Without CellGemma / ParticleGAN 251 | 5 / 10 | 0 |
| Without CellGemma / Starting winner | 5 / 10 | 0 |
| Without generated / Fresh | 5 / 10 | 0 |
| Without generated / Local | 5 / 10 | 0 |
| Without generated / ParticleGAN | 5 / 10 | 0 |
| Without generated / ParticleGAN 22 | 5 / 10 | 0 |
| Without generated / ParticleGAN 251 | 5 / 10 | 0 |
| Without generated / Starting winner | 5 / 10 | 0 |
| All / ParticleGAN | 4 / 10 | 0 |
| Paired signed / Example mean | 4 / 10 | 0 |
| Paired signed / Local search | 4 / 10 | 0 |
| Paired signed / ParticleGAN 22 | 4 / 10 | 0 |
| Vote Six ParticleGAN | 4 / 10 | 0 |
| Vote Six compressed | 4 / 10 | 0 |
| A549 RNA | 3 / 10 | 0 |
| Paired signed / Random search | 3 / 10 | 0 |
| Vote A549 RNA | 3 / 10 | 0 |
| Single signed / Random search | 2 / 10 | 0 |

### Higher airway growth in two donors · paired ParticleGAN

Higher airway growth in two donors in the earlier screen. No patient outcomes. Predict two lab measurements. Hold out chemical families and select five per group. [Source](research/treatment/current_v17/PAIRED_PLAN.md) · [Registered lists](research/rounds/2026-12-20-paired-signals/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| No CellGemma at 100 | 1 / 20 | 0 |
| No generated state 22 | 1 / 20 | 0 |
| No generated state at 100 | 1 / 20 | 0 |
| ParticleGAN E22 22 | 1 / 20 | 0 |
| ParticleGAN E22 at 100 | 1 / 20 | 0 |
| ParticleGAN v21 search | 1 / 20 | 0 |
| Ridge | 1 / 20 | 0 |
| Ridge with guard | 1 / 20 | 0 |
| Squared error | 1 / 20 | 0 |
| Squared error 22 | 1 / 20 | 0 |
| Squared error 251 | 1 / 20 | 0 |
| Squared error at 100 | 1 / 20 | 0 |
| Standalone E22 22 | 1 / 20 | 0 |
| Standalone E22 at 100 | 1 / 20 | 0 |
| Lab average | 0 / 20 | 0 |
| Mean | 0 / 20 | 0 |
| No CellGemma | 0 / 20 | 0 |
| No CellGemma 22 | 0 / 20 | 0 |
| No CellGemma 251 | 0 / 20 | 0 |
| No generated state | 0 / 20 | 0 |
| No generated state 251 | 0 / 20 | 0 |
| ParticleGAN E22 | 0 / 20 | 0 |
| ParticleGAN E22 251 | 0 / 20 | 0 |
| Single ridge | 0 / 20 | 0 |
| Standalone E22 | 0 / 20 | 0 |
| Standalone E22 251 | 0 / 20 | 0 |

### Checking a local numerical repair

Active in both CFTR variant follow-ups. The incomplete primary fits remain in the first comparison. The previous reference rows are repeated for comparison. This diagnostic adds no measurements. [Source](research/treatment/current_v17/PRECISION_PLAN.md) · [Registered lists](research/rounds/2026-12-20-precision/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Forest | 16 / 20 | 0 |
| Joint Full forest | 16 / 20 | 0 |
| Minimum Full forest | 15 / 20 | 0 |
| Minimum Full logistic | 15 / 20 | 0 |
| Product Full forest | 15 / 20 | 0 |
| Product Full logistic | 15 / 20 | 0 |
| Stack forest | 15 / 20 | 0 |
| Average First logistic | 14 / 20 | 0 |
| Average Full forest | 14 / 20 | 0 |
| Average Full logistic | 14 / 20 | 0 |
| Earlier ParticleGAN | 14 / 20 | 0 |
| Fixed examples | 14 / 20 | 0 |
| Full logistic | 14 / 20 | 0 |
| Joint Full logistic | 14 / 20 | 0 |
| Local round 2 | 14 / 20 | 0 |
| Local round 3 | 14 / 20 | 0 |
| Precision fixed examples | 14 / 20 | 0 |
| Product First logistic | 14 / 20 | 0 |
| Covariance | 13 / 20 | 0 |
| Covariance round 1 | 13 / 20 | 0 |
| Covariance round 2 | 13 / 20 | 0 |
| Covariance round 3 | 13 / 20 | 0 |
| First logistic | 13 / 20 | 0 |
| Fixed examples round 1 | 13 / 20 | 0 |
| Fixed examples round 3 | 13 / 20 | 0 |
| Fresh | 13 / 20 | 0 |
| Fresh round 1 | 13 / 20 | 0 |
| Fresh round 2 | 13 / 20 | 0 |
| Fresh round 3 | 13 / 20 | 0 |
| Full ridge | 13 / 20 | 0 |
| Joint First logistic | 13 / 20 | 0 |
| Local | 13 / 20 | 0 |
| Local round 1 | 13 / 20 | 0 |
| ParticleGAN | 13 / 20 | 0 |
| ParticleGAN 22 | 13 / 20 | 0 |
| Precision repair | 13 / 20 | 0 |
| Precision repair 22 | 13 / 20 | 0 |
| Precision round 1 | 13 / 20 | 0 |
| Precision round 3 | 13 / 20 | 0 |
| Product consensus | 13 / 20 | 0 |
| Round 1 | 13 / 20 | 0 |
| Round 3 | 13 / 20 | 0 |
| Starting winner | 13 / 20 | 0 |
| Equal vote | 12 / 20 | 0 |
| Example mean | 12 / 20 | 0 |
| Fixed examples round 2 | 12 / 20 | 0 |
| Minimum First logistic | 12 / 20 | 0 |
| ParticleGAN 251 | 12 / 20 | 0 |
| Precision repair 251 | 12 / 20 | 0 |
| Precision round 2 | 12 / 20 | 0 |
| Previous component search | 12 / 20 | 0 |
| Round 2 | 12 / 20 | 0 |
| Stack logistic | 12 / 20 | 0 |
| Stack ridge | 12 / 20 | 0 |
| Joint First boosting | 11 / 20 | 0 |
| Joint First forest | 11 / 20 | 0 |
| Minimum First forest | 11 / 20 | 0 |
| Readable | 11 / 20 | 0 |
| Average First boosting | 10 / 20 | 0 |
| Minimum First boosting | 10 / 20 | 0 |
| Deposited score | 9 / 20 | 0 |
| Product First boosting | 9 / 20 | 0 |
| Product First forest | 9 / 20 | 0 |
| Average First forest | 6 / 20 | 0 |
| Precision shuffled | 5 / 20 | 0 |
| Shuffled | 5 / 20 | 0 |

### Matched laboratory retests · Active in both CFTR variant follow-ups

Active in both CFTR variant follow-ups. Inconclusive stays unknown. Five per held group. Families are held out together. [Source](research/treatment/current_v17/RECHECK_FIT_PLAN.md) · [Registered lists](research/rounds/2026-12-20-recheck/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Forest | 16 / 20 | 0 |
| Pairs / ParticleGAN 22 | 15 / 20 | 0 |
| ParticleGAN 251 | 15 / 20 | 0 |
| Full logistic | 14 / 20 | 0 |
| Local | 14 / 20 | 0 |
| Pairs / Example mean | 14 / 20 | 0 |
| Pairs / ParticleGAN | 14 / 20 | 0 |
| Pairs / ParticleGAN 251 | 14 / 20 | 0 |
| ParticleGAN | 14 / 20 | 0 |
| ParticleGAN 22 | 14 / 20 | 0 |
| Published tokenizer / Forced ParticleGAN | 14 / 20 | 0 |
| Published tokenizer / Fresh | 14 / 20 | 0 |
| Published tokenizer / Local | 14 / 20 | 0 |
| Published tokenizer / ParticleGAN | 14 / 20 | 0 |
| Published tokenizer / ParticleGAN 251 | 14 / 20 | 0 |
| Published tokenizer / Starting winner | 14 / 20 | 0 |
| Without networks / Example mean | 14 / 20 | 0 |
| Without networks / Forced ParticleGAN | 14 / 20 | 0 |
| Without networks / ParticleGAN 22 | 14 / 20 | 0 |
| Without other screens / Forced ParticleGAN | 14 / 20 | 0 |
| Without other screens / Fresh | 14 / 20 | 0 |
| Equal vote | 13 / 20 | 0 |
| Example mean | 13 / 20 | 0 |
| First logistic | 13 / 20 | 0 |
| Forced ParticleGAN | 13 / 20 | 0 |
| Fresh | 13 / 20 | 0 |
| Full ridge | 13 / 20 | 0 |
| Pairs / Forced ParticleGAN | 13 / 20 | 0 |
| Pairs / Fresh | 13 / 20 | 0 |
| Published tokenizer / ParticleGAN 22 | 13 / 20 | 0 |
| Starting winner | 13 / 20 | 0 |
| Without networks / Fresh | 13 / 20 | 0 |
| Without networks / Local | 13 / 20 | 0 |
| Without networks / Starting winner | 13 / 20 | 0 |
| Without other screens / Example mean | 13 / 20 | 0 |
| Without other screens / ParticleGAN | 13 / 20 | 0 |
| Without other screens / ParticleGAN 22 | 13 / 20 | 0 |
| Without other screens / ParticleGAN 251 | 13 / 20 | 0 |
| Without other screens / Starting winner | 13 / 20 | 0 |
| First ridge | 12 / 20 | 0 |
| Pairs / Local | 12 / 20 | 0 |
| Pairs / Starting winner | 12 / 20 | 0 |
| Published tokenizer / Example mean | 12 / 20 | 0 |
| Without networks / ParticleGAN | 12 / 20 | 0 |
| Without networks / ParticleGAN 251 | 12 / 20 | 0 |
| Without other screens / Local | 12 / 20 | 0 |
| Without structures / ParticleGAN 251 | 11 / 20 | 0 |
| Morgan ridge | 10 / 20 | 0 |
| Published ChemBERTa | 10 / 20 | 0 |
| Scaled ChemBERTa | 10 / 20 | 0 |
| Scaled Mean | 10 / 20 | 0 |
| ChemBERTa | 9 / 20 | 0 |
| Deposited score | 9 / 20 | 0 |
| First only / Example mean | 9 / 20 | 0 |
| First only / Forced ParticleGAN | 9 / 20 | 0 |
| First only / Fresh | 9 / 20 | 0 |
| First only / Local | 9 / 20 | 0 |
| First only / ParticleGAN | 9 / 20 | 0 |
| First only / ParticleGAN 22 | 9 / 20 | 0 |
| First only / ParticleGAN 251 | 9 / 20 | 0 |
| First only / Starting winner | 9 / 20 | 0 |
| Mean | 9 / 20 | 0 |
| Minimum | 9 / 20 | 0 |
| Scaled Deposited score | 9 / 20 | 0 |
| Scaled Minimum | 9 / 20 | 0 |
| Scaled Morgan ridge | 9 / 20 | 0 |
| Without structures / Fresh | 9 / 20 | 0 |
| Without structures / ParticleGAN | 9 / 20 | 0 |
| MACCS ridge | 8 / 20 | 0 |
| Without structures / Example mean | 8 / 20 | 0 |
| Without structures / ParticleGAN 22 | 8 / 20 | 0 |
| Without structures / Starting winner | 8 / 20 | 0 |
| Morgan neighbors | 7 / 20 | 0 |
| Scaled MACCS ridge | 7 / 20 | 0 |
| Scaled Morgan neighbors | 7 / 20 | 0 |
| Without structures / Forced ParticleGAN | 7 / 20 | 0 |
| AID 1006 | 6 / 20 | 0 |
| Scaled AID 1006 | 6 / 20 | 0 |
| Scaled AID 1468 | 6 / 20 | 0 |
| Training winner | 6 / 20 | 0 |
| Without first / Example mean | 6 / 20 | 0 |
| Without structures / Local | 6 / 20 | 0 |
| AID 1468 | 5 / 20 | 0 |
| Without first / Fresh | 5 / 20 | 0 |
| Without first / Local | 5 / 20 | 0 |
| ALZ networks | 4 / 20 | 0 |
| Scaled ALZ networks | 4 / 20 | 0 |
| Shuffled / Example mean | 4 / 20 | 0 |
| Without first / Forced ParticleGAN | 4 / 20 | 0 |
| AID 1276 | 3 / 20 | 0 |
| Active fraction | 3 / 20 | 0 |
| Agreement count | 3 / 20 | 0 |
| Original call | 3 / 20 | 0 |
| Scaled AID 1276 | 3 / 20 | 0 |
| Scaled Active fraction | 3 / 20 | 0 |
| AID 1285 | 2 / 20 | 0 |
| AID 588674 | 2 / 20 | 0 |
| Availability | 2 / 20 | 0 |
| Negative range | 2 / 20 | 0 |
| Scaled AID 1285 | 2 / 20 | 0 |
| Scaled AID 588342 | 2 / 20 | 0 |
| Scaled Negative range | 2 / 20 | 0 |
| Shuffled / Forced ParticleGAN | 2 / 20 | 0 |
| Shuffled / Fresh | 2 / 20 | 0 |
| Without first / ParticleGAN | 2 / 20 | 0 |
| Without first / ParticleGAN 22 | 2 / 20 | 0 |
| Without first / ParticleGAN 251 | 2 / 20 | 0 |
| Without first / Starting winner | 2 / 20 | 0 |
| AID 588342 | 1 / 20 | 0 |
| Scaled AID 588674 | 1 / 20 | 0 |
| Shuffled / Local | 1 / 20 | 0 |
| Shuffled / ParticleGAN | 1 / 20 | 0 |
| Shuffled / ParticleGAN 22 | 1 / 20 | 0 |
| Shuffled / ParticleGAN 251 | 1 / 20 | 0 |
| Shuffled / Starting winner | 1 / 20 | 0 |

### COPD · does the full response help us choose?

Positive measured RNA direction in two bronchial readings at one amount. No function or safety test. Historical transfer of rankings between two screening series with all shared families excluded from training. [Source](research/treatment/current_v17/BRONCHIAL_LEARNING.md) · [Registered lists](research/rounds/2026-12-20-responses/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| No CellGemma / Replace starter | 9 / 10 | 0 |
| Panel RNA | 8 / 10 | 0 |
| A549 ParticleGAN | 7 / 10 | 0 |
| A549 compressed | 7 / 10 | 0 |
| All / Average | 7 / 10 | 0 |
| Chemical structure | 7 / 10 | 0 |
| No CellGemma / Average | 7 / 10 | 0 |
| No CellGemma / ParticleGAN | 7 / 10 | 0 |
| No CellGemma / ParticleGAN 22 | 7 / 10 | 0 |
| No generator contexts / Average | 7 / 10 | 0 |
| Other direct | 7 / 10 | 0 |
| Panel direct | 7 / 10 | 0 |
| A549 direct | 6 / 10 | 0 |
| All / Local search 22 | 6 / 10 | 0 |
| CellGemma projected | 6 / 10 | 0 |
| No CellGemma / Linear regression | 6 / 10 | 0 |
| No CellGemma / Local search 251 | 6 / 10 | 0 |
| No CellGemma / Original best | 6 / 10 | 0 |
| No CellGemma / Random search | 6 / 10 | 0 |
| No CellGemma / Random search 22 | 6 / 10 | 0 |
| No CellGemma / Random search 251 | 6 / 10 | 0 |
| No generator contexts / Replace starter | 6 / 10 | 0 |
| Other ParticleGAN | 6 / 10 | 0 |
| Other RNA | 6 / 10 | 0 |
| Other compressed | 6 / 10 | 0 |
| Panel ParticleGAN | 6 / 10 | 0 |
| Panel compressed | 6 / 10 | 0 |
| Six direct | 6 / 10 | 0 |
| All / Example mean | 5 / 10 | 0 |
| All / ParticleGAN 22 | 5 / 10 | 0 |
| All / Random search | 5 / 10 | 0 |
| CellGemma direct | 5 / 10 | 0 |
| CellGemma generated | 5 / 10 | 0 |
| CellGemma reference | 5 / 10 | 0 |
| Eight kernels | 5 / 10 | 0 |
| No CellGemma / Example mean | 5 / 10 | 0 |
| No CellGemma / Local search | 5 / 10 | 0 |
| No CellGemma / Local search 22 | 5 / 10 | 0 |
| Three RNA panels | 5 / 10 | 0 |
| All / Linear regression | 4 / 10 | 0 |
| All / Local search | 4 / 10 | 0 |
| All / Local search 251 | 4 / 10 | 0 |
| All / Original best | 4 / 10 | 0 |
| All / ParticleGAN | 4 / 10 | 0 |
| All / Random search 22 | 4 / 10 | 0 |
| All / Random search 251 | 4 / 10 | 0 |
| Drug text | 4 / 10 | 0 |
| No CellGemma / ParticleGAN 251 | 4 / 10 | 0 |
| No generator contexts / Example mean | 4 / 10 | 0 |
| No generator contexts / Linear regression | 4 / 10 | 0 |
| Six ParticleGAN | 4 / 10 | 0 |
| Six compressed | 4 / 10 | 0 |
| A549 RNA | 3 / 10 | 0 |
| All / ParticleGAN 251 | 3 / 10 | 0 |
| No generator contexts / Local search | 3 / 10 | 0 |
| No generator contexts / Local search 22 | 3 / 10 | 0 |
| No generator contexts / Local search 251 | 3 / 10 | 0 |
| No generator contexts / Original best | 3 / 10 | 0 |
| No generator contexts / ParticleGAN | 3 / 10 | 0 |
| No generator contexts / ParticleGAN 22 | 3 / 10 | 0 |
| No generator contexts / ParticleGAN 251 | 3 / 10 | 0 |
| No generator contexts / Random search | 3 / 10 | 0 |
| No generator contexts / Random search 22 | 3 / 10 | 0 |
| No generator contexts / Random search 251 | 3 / 10 | 0 |
| All / Replace starter | 2 / 10 | 0 |

### COPD · which first readings justify a retest?

Above the fixed gene activity threshold on another plate. This does not establish a treatment effect. Retrospective development study. Hold out entire series and chemical families. Five choices per group, 20 in total. [Source](research/treatment/current_v17/RETEST_PLAN.md) · [Registered lists](research/rounds/2026-12-20-retest/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Average precision / Example mean | 12 / 20 | 0 |
| Average precision / Local | 12 / 20 | 0 |
| Average precision / ParticleGAN 22 | 12 / 20 | 0 |
| Average precision / Starting winner | 12 / 20 | 0 |
| Fresh | 12 / 20 | 0 |
| Average precision / Forced ParticleGAN | 11 / 20 | 0 |
| Average precision / Fresh | 11 / 20 | 0 |
| Average precision / ParticleGAN | 11 / 20 | 0 |
| Average precision / ParticleGAN 251 | 11 / 20 | 0 |
| Example mean | 11 / 20 | 0 |
| Forced ParticleGAN | 11 / 20 | 0 |
| Ordering / ParticleGAN | 11 / 20 | 0 |
| ParticleGAN | 11 / 20 | 0 |
| ParticleGAN 22 | 11 / 20 | 0 |
| Compressed | 10 / 20 | 0 |
| Generated | 10 / 20 | 0 |
| Ordering / Forced ParticleGAN | 10 / 20 | 0 |
| Ordering / Fresh | 10 / 20 | 0 |
| Ordering / Local | 10 / 20 | 0 |
| Solvent | 10 / 20 | 0 |
| Starting winner | 10 / 20 | 0 |
| Without generated / Example mean | 10 / 20 | 0 |
| Without generated / Local | 10 / 20 | 0 |
| Without profiles / Example mean | 10 / 20 | 0 |
| Without profiles / Forced ParticleGAN | 10 / 20 | 0 |
| Direct | 9 / 20 | 0 |
| First and level | 9 / 20 | 0 |
| Local | 9 / 20 | 0 |
| Ordering / Example mean | 9 / 20 | 0 |
| Ordering / ParticleGAN 22 | 9 / 20 | 0 |
| Ordering / ParticleGAN 251 | 9 / 20 | 0 |
| Ordering / Starting winner | 9 / 20 | 0 |
| ParticleGAN 251 | 9 / 20 | 0 |
| Without generated / Fresh | 9 / 20 | 0 |
| Equal vote | 8 / 20 | 0 |
| RNA signs | 8 / 20 | 0 |
| Without generated / Forced ParticleGAN | 8 / 20 | 0 |
| Without generated / Starting winner | 8 / 20 | 0 |
| Without profiles / Fresh | 8 / 20 | 0 |
| Without profiles / Local | 8 / 20 | 0 |
| Without profiles / ParticleGAN | 8 / 20 | 0 |
| Without profiles / ParticleGAN 22 | 8 / 20 | 0 |
| Without profiles / ParticleGAN 251 | 8 / 20 | 0 |
| Without profiles / Starting winner | 8 / 20 | 0 |
| RNA cubic | 7 / 20 | 0 |
| Without generated / ParticleGAN | 7 / 20 | 0 |
| Without generated / ParticleGAN 22 | 7 / 20 | 0 |
| Fitted mixture | 6 / 20 | 0 |
| RNA 10 | 6 / 20 | 0 |
| RNA event | 6 / 20 | 0 |
| Without generated / ParticleGAN 251 | 6 / 20 | 0 |
| RNA 1 | 5 / 20 | 0 |
| RNA ranks | 5 / 20 | 0 |
| RNA 0.1 | 4 / 20 | 0 |
| RNA quadratic | 4 / 20 | 0 |
| RNA neighbors | 3 / 20 | 0 |
| Chemical ridge | 2 / 20 | 0 |
| RNA size | 1 / 20 | 0 |

### Second gene · COPD breathing questionnaire · molecule ranking

Nominal superiority in copd breathing questionnaire. A test of ranking only. Larger effects, harms and replication are separate. Development comparison on previously observed trials with the same labels and budget. Do not combine panels. [Source](research/treatment/current_v17/SECOND_GENE_PLAN.md) · [Registered lists](research/rounds/2026-12-20-second-daily/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Both signs · Measured | 1 / 4 | 2 |
| CellGemma blood 324136 · ParticleGAN | 1 / 4 | 1 |
| CellGemma blood 324136 · complete | 1 / 4 | 1 |
| CellGemma blood 324136 · compressed | 1 / 4 | 1 |
| CellGemma blood 324136 · measured | 1 / 4 | 1 |
| CellGemma tissue and blood · ParticleGAN | 1 / 4 | 1 |
| CellGemma tissue and blood · compressed | 1 / 4 | 2 |
| CellGemma tissue and blood · measured | 1 / 4 | 1 |
| CellGemma tissue difference · ParticleGAN | 1 / 4 | 2 |
| CellGemma tissue difference · compressed | 1 / 4 | 2 |
| CellGemma tissue difference · measured | 1 / 4 | 2 |
| CellGemma tissue · ParticleGAN | 1 / 4 | 2 |
| CellGemma tissue · compressed | 1 / 4 | 2 |
| CellGemma tissue · measured | 1 / 4 | 2 |
| Even points · Measured | 1 / 4 | 1 |
| First gene replay · Compressed | 1 / 4 | 2 |
| First gene replay · Measured | 1 / 4 | 2 |
| First gene replay · ParticleGAN | 1 / 4 | 2 |
| Negative only · Measured | 1 / 4 | 2 |
| Odd points · Compressed | 1 / 4 | 2 |
| Odd points · Measured | 1 / 4 | 2 |
| Odd points · ParticleGAN | 1 / 4 | 2 |
| Positive only · Compressed | 1 / 4 | 2 |
| Positive only · Measured | 1 / 4 | 2 |
| Positive only · ParticleGAN | 1 / 4 | 2 |
| Subtract reference · Measured | 1 / 4 | 2 |
| Alphabetical | 0 / 4 | 1 |
| Both signs · Compressed | 0 / 4 | 2 |
| Both signs · ParticleGAN | 0 / 4 | 2 |
| Compressed target | 0 / 4 | 2 |
| Even points · Compressed | 0 / 4 | 2 |
| Even points · ParticleGAN | 0 / 4 | 2 |
| Measured target | 0 / 4 | 2 |
| Negative only · Compressed | 0 / 4 | 3 |
| Negative only · ParticleGAN | 0 / 4 | 1 |
| Number of drugs | 0 / 4 | 2 |
| Other indications | 0 / 4 | 3 |
| ParticleGAN target | 0 / 4 | 2 |
| Reference target activity | 0 / 4 | 2 |
| Study size | 0 / 4 | 3 |
| Subtract reference · Compressed | 0 / 4 | 2 |
| Subtract reference · ParticleGAN | 0 / 4 | 3 |

### Second gene · Additional placebo comparisons · CellGemma and molecule

Favorable estimate on one specified primary measure with a two-sided P below 0.05 or a 95% interval excluding no effect. Development comparison on previously observed trials with the same labels and budget. Do not combine panels. [Source](research/treatment/current_v17/SECOND_GENE_PLAN.md) · [Registered lists](research/rounds/2026-12-20-second-primary/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Both signs · Compressed | 4 / 4 | 0 |
| Both signs · Measured | 4 / 4 | 0 |
| Both signs · ParticleGAN | 4 / 4 | 0 |
| CellGemma reversal with Compressed change | 4 / 4 | 0 |
| CellGemma reversal with ParticleGAN v21 | 4 / 4 | 0 |
| Even points · Compressed | 4 / 4 | 0 |
| Even points · Measured | 4 / 4 | 0 |
| Even points · ParticleGAN | 4 / 4 | 0 |
| First gene replay · Compressed | 4 / 4 | 0 |
| First gene replay · ParticleGAN | 4 / 4 | 0 |
| Negative only · ParticleGAN | 4 / 4 | 0 |
| Number of drugs | 4 / 4 | 0 |
| Odd points · Compressed | 4 / 4 | 0 |
| Odd points · Measured | 4 / 4 | 0 |
| Odd points · ParticleGAN | 4 / 4 | 0 |
| Other indications | 4 / 4 | 0 |
| Positive only · Compressed | 4 / 4 | 0 |
| Positive only · ParticleGAN | 4 / 4 | 0 |
| CellGemma change with Compressed change | 3 / 4 | 0 |
| CellGemma change with ParticleGAN v21 | 3 / 4 | 0 |
| CellGemma reversal with Measured change | 3 / 4 | 0 |
| First gene replay · Measured | 3 / 4 | 0 |
| Measured change | 3 / 4 | 0 |
| Negative only · Compressed | 3 / 4 | 0 |
| Negative only · Measured | 3 / 4 | 0 |
| Positive only · Measured | 3 / 4 | 0 |
| Reference abundance | 3 / 4 | 0 |
| Separate v17 | 3 / 4 | 0 |
| Subtract reference · Compressed | 3 / 4 | 1 |
| Subtract reference · ParticleGAN | 3 / 4 | 1 |
| CellGemma change with Measured change | 2 / 4 | 1 |
| Joint v17 | 2 / 4 | 0 |
| Subtract reference · Measured | 2 / 4 | 0 |
| Compressed change | 1 / 4 | 2 |
| Enrollment | 1 / 4 | 0 |
| ParticleGAN v21 | 1 / 4 | 2 |

### Allowing negative weights in the search

Active in both CFTR variant follow-ups. A missing result earns no pass. Retrospective. Five choices per held group of chemical families. Earlier assay results were known. [Source](research/treatment/current_v17/SIGNED_PLAN.md) · [Registered lists](research/rounds/2026-12-20-signed/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Forest | 16 / 20 | 0 |
| Joint Full forest | 16 / 20 | 0 |
| Local | 15 / 20 | 0 |
| Local round 1 | 15 / 20 | 0 |
| Local round 3 | 15 / 20 | 0 |
| Minimum Full forest | 15 / 20 | 0 |
| Minimum Full logistic | 15 / 20 | 0 |
| Product Full forest | 15 / 20 | 0 |
| Product Full logistic | 15 / 20 | 0 |
| Stack forest | 15 / 20 | 0 |
| Average First logistic | 14 / 20 | 0 |
| Average Full forest | 14 / 20 | 0 |
| Average Full logistic | 14 / 20 | 0 |
| Covariance | 14 / 20 | 0 |
| Covariance round 1 | 14 / 20 | 0 |
| Earlier ParticleGAN | 14 / 20 | 0 |
| Full logistic | 14 / 20 | 0 |
| Joint Full logistic | 14 / 20 | 0 |
| Local round 2 | 14 / 20 | 0 |
| Positive Fixed examples | 14 / 20 | 0 |
| Product First logistic | 14 / 20 | 0 |
| Covariance round 2 | 13 / 20 | 0 |
| Covariance round 3 | 13 / 20 | 0 |
| First logistic | 13 / 20 | 0 |
| Fixed examples | 13 / 20 | 0 |
| Fixed examples round 1 | 13 / 20 | 0 |
| Fixed examples round 2 | 13 / 20 | 0 |
| Fixed examples round 3 | 13 / 20 | 0 |
| Fresh round 1 | 13 / 20 | 0 |
| Fresh round 2 | 13 / 20 | 0 |
| Fresh round 3 | 13 / 20 | 0 |
| Full ridge | 13 / 20 | 0 |
| Joint First logistic | 13 / 20 | 0 |
| ParticleGAN | 13 / 20 | 0 |
| ParticleGAN 251 | 13 / 20 | 0 |
| Positive Covariance | 13 / 20 | 0 |
| Positive Fresh | 13 / 20 | 0 |
| Positive Local | 13 / 20 | 0 |
| Positive feedback | 13 / 20 | 0 |
| Positive first round | 13 / 20 | 0 |
| Product consensus | 13 / 20 | 0 |
| Round 1 | 13 / 20 | 0 |
| Round 3 | 13 / 20 | 0 |
| Starting winner | 13 / 20 | 0 |
| Equal vote | 12 / 20 | 0 |
| Example mean | 12 / 20 | 0 |
| Fresh | 12 / 20 | 0 |
| Minimum First logistic | 12 / 20 | 0 |
| ParticleGAN 22 | 12 / 20 | 0 |
| Previous component search | 12 / 20 | 0 |
| Round 2 | 12 / 20 | 0 |
| Stack logistic | 12 / 20 | 0 |
| Stack ridge | 12 / 20 | 0 |
| Joint First boosting | 11 / 20 | 0 |
| Joint First forest | 11 / 20 | 0 |
| Minimum First forest | 11 / 20 | 0 |
| Readable | 11 / 20 | 0 |
| Average First boosting | 10 / 20 | 0 |
| Minimum First boosting | 10 / 20 | 0 |
| Deposited score | 9 / 20 | 0 |
| Product First boosting | 9 / 20 | 0 |
| Product First forest | 9 / 20 | 0 |
| Average First forest | 6 / 20 | 0 |
| Positive Shuffled | 5 / 20 | 0 |
| Shuffled | 5 / 20 | 0 |

### COPD · low growth in airway cells · three cell screens

COPD · low growth in airway cells. One hit means a laboratory warning that needs a tissue check. Four chemical family groups. Five picks per group. Other tissues supplied where stated. [Source](research/treatment/current_v17/THREE_FIT_PLAN.md) · [Registered lists](research/rounds/2026-12-20-three/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| CellGemma bone generated | 2 / 20 | 0 |
| Full ridge | 2 / 20 | 0 |
| Max percentile | 2 / 20 | 0 |
| Other bone indicator | 2 / 20 | 0 |
| Other neuron | 2 / 20 | 0 |
| RNA ridge | 2 / 20 | 0 |
| Regression without other assays | 2 / 20 | 0 |
| Shuffled / Example mean | 2 / 20 | 0 |
| Shuffled / Fresh | 2 / 20 | 0 |
| Shuffled / ParticleGAN | 2 / 20 | 0 |
| Shuffled / ParticleGAN 22 | 2 / 20 | 0 |
| Availability only | 1 / 20 | 0 |
| CellGemma bone5 | 1 / 20 | 0 |
| CellGemma generated | 1 / 20 | 0 |
| CellGemma neuron generated | 1 / 20 | 0 |
| CellGemma only / ParticleGAN | 1 / 20 | 0 |
| CellGemma only / ParticleGAN 251 | 1 / 20 | 0 |
| CellGemma only / Starting winner | 1 / 20 | 0 |
| CellGemma projected | 1 / 20 | 0 |
| CellGemma reference | 1 / 20 | 0 |
| Chemistry ridge | 1 / 20 | 0 |
| Count at 3.33 | 1 / 20 | 0 |
| Full regression | 1 / 20 | 0 |
| Image ridge | 1 / 20 | 0 |
| Local states only / Forced ParticleGAN | 1 / 20 | 0 |
| Local states only / ParticleGAN | 1 / 20 | 0 |
| Local states only / ParticleGAN 22 | 1 / 20 | 0 |
| Other bone | 1 / 20 | 0 |
| Other neuron indicator | 1 / 20 | 0 |
| Shuffled / Forced ParticleGAN | 1 / 20 | 0 |
| Shuffled / Local | 1 / 20 | 0 |
| Shuffled / ParticleGAN 251 | 1 / 20 | 0 |
| Shuffled / Starting winner | 1 / 20 | 0 |
| Two assay regression | 1 / 20 | 0 |
| Without CellGemma / Example mean | 1 / 20 | 0 |
| Without CellGemma / Forced ParticleGAN | 1 / 20 | 0 |
| Without CellGemma / Local | 1 / 20 | 0 |
| Without other assays / Forced ParticleGAN | 1 / 20 | 0 |
| Without other assays / Fresh | 1 / 20 | 0 |
| Without other assays / Local | 1 / 20 | 0 |
| Without other assays / ParticleGAN | 1 / 20 | 0 |
| Without other assays / ParticleGAN 22 | 1 / 20 | 0 |
| Without other assays / ParticleGAN 251 | 1 / 20 | 0 |
| Without other assays / Starting winner | 1 / 20 | 0 |
| CellGemma direct | 0 / 20 | 0 |
| CellGemma only / Example mean | 0 / 20 | 0 |
| CellGemma only / Forced ParticleGAN | 0 / 20 | 0 |
| CellGemma only / Fresh | 0 / 20 | 0 |
| CellGemma only / Local | 0 / 20 | 0 |
| CellGemma only / ParticleGAN 22 | 0 / 20 | 0 |
| Chemistry neighbors | 0 / 20 | 0 |
| Count at 10 | 0 / 20 | 0 |
| Example mean | 0 / 20 | 0 |
| Forced ParticleGAN | 0 / 20 | 0 |
| Fresh | 0 / 20 | 0 |
| Local | 0 / 20 | 0 |
| Local states only / Example mean | 0 / 20 | 0 |
| Local states only / Fresh | 0 / 20 | 0 |
| Local states only / Local | 0 / 20 | 0 |
| Local states only / ParticleGAN 251 | 0 / 20 | 0 |
| Local states only / Starting winner | 0 / 20 | 0 |
| Mean percentile | 0 / 20 | 0 |
| Mean vote | 0 / 20 | 0 |
| Other assays only / Example mean | 0 / 20 | 0 |
| Other assays only / Forced ParticleGAN | 0 / 20 | 0 |
| Other assays only / Fresh | 0 / 20 | 0 |
| Other assays only / Local | 0 / 20 | 0 |
| Other assays only / ParticleGAN | 0 / 20 | 0 |
| Other assays only / ParticleGAN 22 | 0 / 20 | 0 |
| Other assays only / ParticleGAN 251 | 0 / 20 | 0 |
| Other assays only / Starting winner | 0 / 20 | 0 |
| Pairs / Example mean | 0 / 20 | 0 |
| Pairs / Forced ParticleGAN | 0 / 20 | 0 |
| Pairs / Fresh | 0 / 20 | 0 |
| Pairs / Local | 0 / 20 | 0 |
| Pairs / ParticleGAN | 0 / 20 | 0 |
| Pairs / ParticleGAN 22 | 0 / 20 | 0 |
| Pairs / ParticleGAN 251 | 0 / 20 | 0 |
| Pairs / Starting winner | 0 / 20 | 0 |
| ParticleGAN | 0 / 20 | 0 |
| ParticleGAN 22 | 0 / 20 | 0 |
| ParticleGAN 251 | 0 / 20 | 0 |
| Starting winner | 0 / 20 | 0 |
| Strongest individual | 0 / 20 | 0 |
| Without CellGemma / Fresh | 0 / 20 | 0 |
| Without CellGemma / ParticleGAN | 0 / 20 | 0 |
| Without CellGemma / ParticleGAN 22 | 0 / 20 | 0 |
| Without CellGemma / ParticleGAN 251 | 0 / 20 | 0 |
| Without CellGemma / Starting winner | 0 / 20 | 0 |
| Without generated / Example mean | 0 / 20 | 0 |
| Without generated / Forced ParticleGAN | 0 / 20 | 0 |
| Without generated / Fresh | 0 / 20 | 0 |
| Without generated / Local | 0 / 20 | 0 |
| Without generated / ParticleGAN | 0 / 20 | 0 |
| Without generated / ParticleGAN 22 | 0 / 20 | 0 |
| Without generated / ParticleGAN 251 | 0 / 20 | 0 |
| Without generated / Starting winner | 0 / 20 | 0 |
| Without labs / Example mean | 0 / 20 | 0 |
| Without labs / Forced ParticleGAN | 0 / 20 | 0 |
| Without labs / Fresh | 0 / 20 | 0 |
| Without labs / Local | 0 / 20 | 0 |
| Without labs / ParticleGAN | 0 / 20 | 0 |
| Without labs / ParticleGAN 22 | 0 / 20 | 0 |
| Without labs / ParticleGAN 251 | 0 / 20 | 0 |
| Without labs / Starting winner | 0 / 20 | 0 |
| Without other assays / Example mean | 0 / 20 | 0 |

### Which medicine in each of 13 trials had fewer serious reports?

An exact two-sided 95% interval below equal odds for the chosen medicine on “Chronic obstructive pulmonary disease”. Retain all missing or inconclusive outcomes. Development comparison. One decision per trial. Same medicines may recur. A tie uses a slot and stays unresolved. Do not treat slots as independent treatments. [Source](research/treatment/current_v17/ADDITIONAL_PLAN.md) · [Registered lists](research/rounds/2026-12-21-additional-pairs/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Alphabetical | 0 / 13 | 13 |
| Compressed target | 0 / 13 | 13 |
| Compressed · Both signs | 0 / 13 | 13 |
| Compressed · Even points | 0 / 13 | 13 |
| Compressed · First gene replay | 0 / 13 | 13 |
| Compressed · Negative only | 0 / 13 | 13 |
| Compressed · Odd points | 0 / 13 | 13 |
| Compressed · Positive only | 0 / 13 | 13 |
| Compressed · Subtract reference | 0 / 13 | 13 |
| Measured target | 0 / 13 | 13 |
| Measured · Both signs | 0 / 13 | 13 |
| Measured · Even points | 0 / 13 | 13 |
| Measured · First gene replay | 0 / 13 | 13 |
| Measured · Negative only | 0 / 13 | 13 |
| Measured · Odd points | 0 / 13 | 13 |
| Measured · Positive only | 0 / 13 | 13 |
| Measured · Subtract reference | 0 / 13 | 13 |
| Number of drugs | 0 / 13 | 13 |
| Other indications | 0 / 13 | 13 |
| ParticleGAN target | 0 / 13 | 13 |
| ParticleGAN · Both signs | 0 / 13 | 13 |
| ParticleGAN · Even points | 0 / 13 | 13 |
| ParticleGAN · First gene replay | 0 / 13 | 13 |
| ParticleGAN · Negative only | 0 / 13 | 13 |
| ParticleGAN · Odd points | 0 / 13 | 13 |
| ParticleGAN · Positive only | 0 / 13 | 13 |
| ParticleGAN · Subtract reference | 0 / 13 | 13 |
| Reference target activity | 0 / 13 | 13 |
| Study size | 0 / 13 | 13 |

### Testing a fifth choice by agreement

Active in both CFTR variant follow-ups. A missing result earns no pass. Retrospective. Five choices per held group of chemical families. Earlier assay results were known. [Source](research/treatment/current_v17/AGREEMENT_PLAN.md) · [Registered lists](research/rounds/2026-12-21-agreement/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Forest | 16 / 20 | 0 |
| Joint Full forest | 16 / 20 | 0 |
| Local | 15 / 20 | 0 |
| Local change | 15 / 20 | 0 |
| Local points | 15 / 20 | 0 |
| Local round 1 | 15 / 20 | 0 |
| Local round 3 | 15 / 20 | 0 |
| Minimum Full forest | 15 / 20 | 0 |
| Minimum Full logistic | 15 / 20 | 0 |
| Product Full forest | 15 / 20 | 0 |
| Product Full logistic | 15 / 20 | 0 |
| Stack forest | 15 / 20 | 0 |
| Average First logistic | 14 / 20 | 0 |
| Average Full forest | 14 / 20 | 0 |
| Average Full logistic | 14 / 20 | 0 |
| Covariance | 14 / 20 | 0 |
| Covariance round 1 | 14 / 20 | 0 |
| Earlier ParticleGAN | 14 / 20 | 0 |
| Fixed examples change | 14 / 20 | 0 |
| Full logistic | 14 / 20 | 0 |
| Initial agreement | 14 / 20 | 0 |
| Joint Full logistic | 14 / 20 | 0 |
| Local round 2 | 14 / 20 | 0 |
| ParticleGAN points | 14 / 20 | 0 |
| Positive Fixed examples | 14 / 20 | 0 |
| Product First logistic | 14 / 20 | 0 |
| Covariance points | 13 / 20 | 0 |
| Covariance round 2 | 13 / 20 | 0 |
| Covariance round 3 | 13 / 20 | 0 |
| Covariance votes | 13 / 20 | 0 |
| First logistic | 13 / 20 | 0 |
| Fixed examples | 13 / 20 | 0 |
| Fixed examples points | 13 / 20 | 0 |
| Fixed examples round 1 | 13 / 20 | 0 |
| Fixed examples round 2 | 13 / 20 | 0 |
| Fixed examples round 3 | 13 / 20 | 0 |
| Fixed examples votes | 13 / 20 | 0 |
| Fresh round 1 | 13 / 20 | 0 |
| Fresh round 2 | 13 / 20 | 0 |
| Fresh round 3 | 13 / 20 | 0 |
| Full ridge | 13 / 20 | 0 |
| Joint First logistic | 13 / 20 | 0 |
| Local votes | 13 / 20 | 0 |
| ParticleGAN | 13 / 20 | 0 |
| ParticleGAN 251 | 13 / 20 | 0 |
| ParticleGAN votes | 13 / 20 | 0 |
| Positive Covariance | 13 / 20 | 0 |
| Positive Fresh | 13 / 20 | 0 |
| Positive Local | 13 / 20 | 0 |
| Positive feedback | 13 / 20 | 0 |
| Positive first round | 13 / 20 | 0 |
| Product consensus | 13 / 20 | 0 |
| Round 1 | 13 / 20 | 0 |
| Round 3 | 13 / 20 | 0 |
| Signed winner | 13 / 20 | 0 |
| Starting winner | 13 / 20 | 0 |
| Covariance change | 12 / 20 | 0 |
| Equal vote | 12 / 20 | 0 |
| Example mean | 12 / 20 | 0 |
| Fresh | 12 / 20 | 0 |
| Minimum First logistic | 12 / 20 | 0 |
| ParticleGAN 22 | 12 / 20 | 0 |
| Previous component search | 12 / 20 | 0 |
| Round 2 | 12 / 20 | 0 |
| Stack logistic | 12 / 20 | 0 |
| Stack ridge | 12 / 20 | 0 |
| Fresh change | 11 / 20 | 0 |
| Joint First boosting | 11 / 20 | 0 |
| Joint First forest | 11 / 20 | 0 |
| Minimum First forest | 11 / 20 | 0 |
| Readable | 11 / 20 | 0 |
| Average First boosting | 10 / 20 | 0 |
| Minimum First boosting | 10 / 20 | 0 |
| Deposited score | 9 / 20 | 0 |
| Fresh votes | 9 / 20 | 0 |
| Product First boosting | 9 / 20 | 0 |
| Product First forest | 9 / 20 | 0 |
| Fresh points | 7 / 20 | 0 |
| Average First forest | 6 / 20 | 0 |
| Positive Shuffled | 5 / 20 | 0 |
| Shuffled | 5 / 20 | 0 |
| Shuffled change | 4 / 20 | 0 |

### COPD · learning airway RNA

A positive direct airway RNA score in both lab measurements. Retrospective. Pick five in each of two held-out blocks. Remove related drugs from training. [Source](research/treatment/current_v17/CALIBRATION_PLAN.md) · [Registered lists](research/rounds/2026-12-21-calibration/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Fit Tissue | 7 / 10 | 0 |
| Training mean | 6 / 10 | 0 |
| Amount | 5 / 10 | 0 |
| Chemistry | 5 / 10 | 0 |
| Fit Measured | 5 / 10 | 0 |
| Fit Vehicle | 5 / 10 | 0 |
| Raw Vehicle | 5 / 10 | 0 |
| Three neighbors | 5 / 10 | 0 |
| Chemistry + Compressed | 4 / 10 | 0 |
| Chemistry + ParticleGAN | 4 / 10 | 0 |
| Chemistry + Tissue | 4 / 10 | 0 |
| Chemistry + Vehicle | 4 / 10 | 0 |
| Fit Compressed | 4 / 10 | 0 |
| Fit ParticleGAN | 4 / 10 | 0 |
| Projection | 4 / 10 | 0 |
| Raw ParticleGAN | 4 / 10 | 0 |
| Shuffled training | 4 / 10 | 0 |
| Chemistry + Measured | 3 / 10 | 0 |
| Raw Compressed | 3 / 10 | 0 |
| Raw Measured | 3 / 10 | 0 |
| Raw Tissue | 3 / 10 | 0 |

### COPD breathing questionnaire · Additional controls · molecule

Nominal superiority on the selected patient outcome. Harms and clinical size assessed separately. Retrospective comparison of interventions with matched placebo or common background. Select the largest trial per drug. [Source](research/treatment/current_v17/COMPARATORS_PLAN.md) · [Registered lists](research/rounds/2026-12-21-comparators-molecule/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Both signs · Compressed | 3 / 3 | 0 |
| Both signs · ParticleGAN | 3 / 3 | 0 |
| Even points · Compressed | 3 / 3 | 0 |
| Even points · ParticleGAN | 3 / 3 | 0 |
| First gene replay · Compressed | 3 / 3 | 0 |
| First gene replay · ParticleGAN | 3 / 3 | 0 |
| Odd points · Compressed | 3 / 3 | 0 |
| Odd points · ParticleGAN | 3 / 3 | 0 |
| Positive only · Compressed | 3 / 3 | 0 |
| Positive only · ParticleGAN | 3 / 3 | 0 |
| Study size | 3 / 3 | 0 |
| Subtract reference · Compressed | 3 / 3 | 0 |
| Subtract reference · Measured | 3 / 3 | 0 |
| Subtract reference · ParticleGAN | 3 / 3 | 0 |
| Alphabetical | 2 / 3 | 0 |
| Both signs · Measured | 2 / 3 | 1 |
| Compressed target | 2 / 3 | 1 |
| Even points · Measured | 2 / 3 | 1 |
| First gene replay · Measured | 2 / 3 | 1 |
| Measured target | 2 / 3 | 1 |
| Negative only · Compressed | 2 / 3 | 0 |
| Negative only · Measured | 2 / 3 | 1 |
| Negative only · ParticleGAN | 2 / 3 | 0 |
| Number of drugs | 2 / 3 | 0 |
| Odd points · Measured | 2 / 3 | 1 |
| Other indications | 2 / 3 | 0 |
| ParticleGAN target | 2 / 3 | 1 |
| Positive only · Measured | 2 / 3 | 1 |
| Reference target activity | 1 / 3 | 1 |

### COPD breathing questionnaire · Additional controls · target

Nominal superiority on the selected patient outcome. Harms and clinical size assessed separately. Retrospective comparison of interventions with matched placebo or common background. Select the largest trial per drug. [Source](research/treatment/current_v17/COMPARATORS_PLAN.md) · [Registered lists](research/rounds/2026-12-21-comparators-target/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Number of drugs | 3 / 4 | 0 |
| Other indications | 3 / 4 | 0 |
| Study size | 3 / 4 | 0 |
| Alphabetical | 2 / 4 | 1 |
| Compressed target | 2 / 4 | 2 |
| Measured target | 2 / 4 | 1 |
| ParticleGAN target | 2 / 4 | 2 |
| Reference target activity | 1 / 4 | 2 |

### Longer responses · COPD breathing questionnaire · molecule ranking

Nominal superiority in copd breathing questionnaire. A test of ranking only. Larger effects, harms and replication are separate. Retrospective comparison on known outcomes with frozen daily and primary panels. Do not combine panels. [Source](research/treatment/current_v17/FULL_DECODER_PLAN.md) · [Registered lists](research/rounds/2026-12-21-decoder-daily/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| 1,024 tokens · Compressed | 1 / 4 | 2 |
| 1,024 tokens · Compressed · Seed 61 | 1 / 4 | 2 |
| 1,024 tokens · ParticleGAN · Seed 127 | 1 / 4 | 1 |
| 8,192 tokens · Compressed · Seed 61 | 1 / 4 | 2 |
| 8,192 tokens · ParticleGAN · Seed 127 | 1 / 4 | 1 |
| Both signs · Measured | 1 / 4 | 2 |
| CellGemma blood 324136 · ParticleGAN | 1 / 4 | 1 |
| CellGemma blood 324136 · complete | 1 / 4 | 1 |
| CellGemma blood 324136 · compressed | 1 / 4 | 1 |
| CellGemma blood 324136 · measured | 1 / 4 | 1 |
| CellGemma tissue and blood · ParticleGAN | 1 / 4 | 1 |
| CellGemma tissue and blood · compressed | 1 / 4 | 2 |
| CellGemma tissue and blood · measured | 1 / 4 | 1 |
| CellGemma tissue difference · ParticleGAN | 1 / 4 | 2 |
| CellGemma tissue difference · compressed | 1 / 4 | 2 |
| CellGemma tissue difference · measured | 1 / 4 | 2 |
| CellGemma tissue · ParticleGAN | 1 / 4 | 2 |
| CellGemma tissue · compressed | 1 / 4 | 2 |
| CellGemma tissue · measured | 1 / 4 | 2 |
| Even points · Measured | 1 / 4 | 1 |
| First gene replay · Compressed | 1 / 4 | 2 |
| First gene replay · Measured | 1 / 4 | 2 |
| First gene replay · ParticleGAN | 1 / 4 | 2 |
| Negative only · Measured | 1 / 4 | 2 |
| Odd points · Compressed | 1 / 4 | 2 |
| Odd points · Measured | 1 / 4 | 2 |
| Odd points · ParticleGAN | 1 / 4 | 2 |
| Positive only · Compressed | 1 / 4 | 2 |
| Positive only · Measured | 1 / 4 | 2 |
| Positive only · ParticleGAN | 1 / 4 | 2 |
| Signed presence · Compressed · Seed 293 | 1 / 4 | 2 |
| Signed presence · Measured | 1 / 4 | 2 |
| Signed presence · Measured · Mean vector | 1 / 4 | 2 |
| Signed presence · Measured · Seed 293 | 1 / 4 | 3 |
| Signed presence · ParticleGAN · Seed 127 | 1 / 4 | 1 |
| Subtract reference · Measured | 1 / 4 | 2 |
| 1,024 tokens · Compressed · Mean vector | 0 / 4 | 3 |
| 1,024 tokens · Compressed · Seed 127 | 0 / 4 | 3 |
| 1,024 tokens · Compressed · Seed 293 | 0 / 4 | 2 |
| 1,024 tokens · Measured | 0 / 4 | 3 |
| 1,024 tokens · Measured · Mean vector | 0 / 4 | 4 |
| 1,024 tokens · Measured · Seed 127 | 0 / 4 | 2 |
| 1,024 tokens · Measured · Seed 293 | 0 / 4 | 3 |
| 1,024 tokens · Measured · Seed 61 | 0 / 4 | 1 |
| 1,024 tokens · ParticleGAN | 0 / 4 | 2 |
| 1,024 tokens · ParticleGAN · Mean vector | 0 / 4 | 2 |
| 1,024 tokens · ParticleGAN · Seed 293 | 0 / 4 | 3 |
| 1,024 tokens · ParticleGAN · Seed 61 | 0 / 4 | 2 |
| 8,192 tokens · Compressed | 0 / 4 | 3 |
| 8,192 tokens · Compressed · Mean vector | 0 / 4 | 3 |
| 8,192 tokens · Compressed · Seed 127 | 0 / 4 | 2 |
| 8,192 tokens · Compressed · Seed 293 | 0 / 4 | 2 |
| 8,192 tokens · Measured | 0 / 4 | 3 |
| 8,192 tokens · Measured · Mean vector | 0 / 4 | 3 |
| 8,192 tokens · Measured · Seed 127 | 0 / 4 | 3 |
| 8,192 tokens · Measured · Seed 293 | 0 / 4 | 2 |
| 8,192 tokens · Measured · Seed 61 | 0 / 4 | 1 |
| 8,192 tokens · ParticleGAN | 0 / 4 | 3 |
| 8,192 tokens · ParticleGAN · Mean vector | 0 / 4 | 4 |
| 8,192 tokens · ParticleGAN · Seed 293 | 0 / 4 | 3 |
| 8,192 tokens · ParticleGAN · Seed 61 | 0 / 4 | 3 |
| Alphabetical | 0 / 4 | 1 |
| Both signs · Compressed | 0 / 4 | 2 |
| Both signs · ParticleGAN | 0 / 4 | 2 |
| Compressed target | 0 / 4 | 2 |
| Even points · Compressed | 0 / 4 | 2 |
| Even points · ParticleGAN | 0 / 4 | 2 |
| Measured target | 0 / 4 | 2 |
| Negative only · Compressed | 0 / 4 | 3 |
| Negative only · ParticleGAN | 0 / 4 | 1 |
| Number of drugs | 0 / 4 | 2 |
| Other indications | 0 / 4 | 3 |
| ParticleGAN target | 0 / 4 | 2 |
| Reference target activity | 0 / 4 | 2 |
| Signed presence · Compressed | 0 / 4 | 3 |
| Signed presence · Compressed · Mean vector | 0 / 4 | 3 |
| Signed presence · Compressed · Seed 127 | 0 / 4 | 3 |
| Signed presence · Compressed · Seed 61 | 0 / 4 | 2 |
| Signed presence · Measured · Seed 127 | 0 / 4 | 3 |
| Signed presence · Measured · Seed 61 | 0 / 4 | 1 |
| Signed presence · ParticleGAN | 0 / 4 | 4 |
| Signed presence · ParticleGAN · Mean vector | 0 / 4 | 4 |
| Signed presence · ParticleGAN · Seed 293 | 0 / 4 | 3 |
| Signed presence · ParticleGAN · Seed 61 | 0 / 4 | 4 |
| Study size | 0 / 4 | 3 |
| Subtract reference · Compressed | 0 / 4 | 2 |
| Subtract reference · ParticleGAN | 0 / 4 | 3 |

### Longer responses · Additional placebo comparisons · CellGemma and molecule

Favorable estimate on one specified primary measure with a two-sided P below 0.05 or a 95% interval excluding no effect. Retrospective comparison on known outcomes with frozen daily and primary panels. Do not combine panels. [Source](research/treatment/current_v17/FULL_DECODER_PLAN.md) · [Registered lists](research/rounds/2026-12-21-decoder-primary/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| 1,024 tokens · Measured · Seed 61 | 4 / 4 | 0 |
| 8,192 tokens · Measured · Seed 61 | 4 / 4 | 0 |
| Both signs · Compressed | 4 / 4 | 0 |
| Both signs · Measured | 4 / 4 | 0 |
| Both signs · ParticleGAN | 4 / 4 | 0 |
| CellGemma reversal with Compressed change | 4 / 4 | 0 |
| CellGemma reversal with ParticleGAN v21 | 4 / 4 | 0 |
| Even points · Compressed | 4 / 4 | 0 |
| Even points · Measured | 4 / 4 | 0 |
| Even points · ParticleGAN | 4 / 4 | 0 |
| First gene replay · Compressed | 4 / 4 | 0 |
| First gene replay · ParticleGAN | 4 / 4 | 0 |
| Negative only · ParticleGAN | 4 / 4 | 0 |
| Number of drugs | 4 / 4 | 0 |
| Odd points · Compressed | 4 / 4 | 0 |
| Odd points · Measured | 4 / 4 | 0 |
| Odd points · ParticleGAN | 4 / 4 | 0 |
| Other indications | 4 / 4 | 0 |
| Positive only · Compressed | 4 / 4 | 0 |
| Positive only · ParticleGAN | 4 / 4 | 0 |
| Signed presence · Compressed · Seed 127 | 4 / 4 | 0 |
| Signed presence · Compressed · Seed 61 | 4 / 4 | 0 |
| Signed presence · Measured · Seed 61 | 4 / 4 | 0 |
| 1,024 tokens · Compressed · Mean vector | 3 / 4 | 0 |
| 1,024 tokens · Compressed · Seed 293 | 3 / 4 | 0 |
| 1,024 tokens · Measured · Seed 293 | 3 / 4 | 1 |
| 1,024 tokens · ParticleGAN | 3 / 4 | 0 |
| 1,024 tokens · ParticleGAN · Seed 61 | 3 / 4 | 1 |
| 8,192 tokens · Compressed | 3 / 4 | 0 |
| 8,192 tokens · Compressed · Mean vector | 3 / 4 | 0 |
| 8,192 tokens · Compressed · Seed 61 | 3 / 4 | 0 |
| 8,192 tokens · Measured · Seed 293 | 3 / 4 | 0 |
| 8,192 tokens · ParticleGAN · Seed 127 | 3 / 4 | 0 |
| 8,192 tokens · ParticleGAN · Seed 293 | 3 / 4 | 1 |
| 8,192 tokens · ParticleGAN · Seed 61 | 3 / 4 | 1 |
| CellGemma change with Compressed change | 3 / 4 | 0 |
| CellGemma change with ParticleGAN v21 | 3 / 4 | 0 |
| CellGemma reversal with Measured change | 3 / 4 | 0 |
| First gene replay · Measured | 3 / 4 | 0 |
| Measured change | 3 / 4 | 0 |
| Negative only · Compressed | 3 / 4 | 0 |
| Negative only · Measured | 3 / 4 | 0 |
| Positive only · Measured | 3 / 4 | 0 |
| Reference abundance | 3 / 4 | 0 |
| Separate v17 | 3 / 4 | 0 |
| Signed presence · Compressed | 3 / 4 | 0 |
| Signed presence · Compressed · Mean vector | 3 / 4 | 0 |
| Signed presence · Compressed · Seed 293 | 3 / 4 | 1 |
| Signed presence · Measured | 3 / 4 | 0 |
| Signed presence · Measured · Mean vector | 3 / 4 | 0 |
| Subtract reference · Compressed | 3 / 4 | 1 |
| Subtract reference · ParticleGAN | 3 / 4 | 1 |
| 1,024 tokens · Compressed | 2 / 4 | 0 |
| 1,024 tokens · Compressed · Seed 61 | 2 / 4 | 0 |
| 1,024 tokens · Measured | 2 / 4 | 0 |
| 1,024 tokens · ParticleGAN · Mean vector | 2 / 4 | 0 |
| 1,024 tokens · ParticleGAN · Seed 127 | 2 / 4 | 0 |
| 8,192 tokens · Compressed · Seed 127 | 2 / 4 | 0 |
| 8,192 tokens · Compressed · Seed 293 | 2 / 4 | 0 |
| CellGemma change with Measured change | 2 / 4 | 1 |
| Joint v17 | 2 / 4 | 0 |
| Signed presence · Measured · Seed 127 | 2 / 4 | 1 |
| Signed presence · Measured · Seed 293 | 2 / 4 | 1 |
| Signed presence · ParticleGAN | 2 / 4 | 0 |
| Signed presence · ParticleGAN · Mean vector | 2 / 4 | 0 |
| Signed presence · ParticleGAN · Seed 127 | 2 / 4 | 1 |
| Signed presence · ParticleGAN · Seed 293 | 2 / 4 | 1 |
| Signed presence · ParticleGAN · Seed 61 | 2 / 4 | 1 |
| Subtract reference · Measured | 2 / 4 | 0 |
| 1,024 tokens · Compressed · Seed 127 | 1 / 4 | 0 |
| 1,024 tokens · Measured · Mean vector | 1 / 4 | 0 |
| 1,024 tokens · Measured · Seed 127 | 1 / 4 | 0 |
| 1,024 tokens · ParticleGAN · Seed 293 | 1 / 4 | 2 |
| 8,192 tokens · Measured | 1 / 4 | 0 |
| 8,192 tokens · Measured · Mean vector | 1 / 4 | 0 |
| 8,192 tokens · Measured · Seed 127 | 1 / 4 | 0 |
| 8,192 tokens · ParticleGAN | 1 / 4 | 0 |
| 8,192 tokens · ParticleGAN · Mean vector | 1 / 4 | 0 |
| Compressed change | 1 / 4 | 2 |
| Enrollment | 1 / 4 | 0 |
| ParticleGAN v21 | 1 / 4 | 2 |

### Can four inputs help ParticleGAN choose what to measure?

Active in both CFTR variant follow-ups. We proposed combinations in four directions learned inside the training set. Each control had the same budget. Each method chose five compounds in each group of held-out families. [Source](research/treatment/current_v17/DIRECTIONS_PLAN.md) · [Registered lists](research/rounds/2026-12-21-directions/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Forest | 16 / 20 | 0 |
| Joint Full forest | 16 / 20 | 0 |
| Minimum Full forest | 15 / 20 | 0 |
| Product Full forest | 15 / 20 | 0 |
| Earlier ParticleGAN | 14 / 20 | 0 |
| Fixed examples | 14 / 20 | 0 |
| Gaussian directions | 14 / 20 | 0 |
| Covariance | 13 / 20 | 0 |
| First logistic | 13 / 20 | 0 |
| Fresh | 13 / 20 | 0 |
| Local | 13 / 20 | 0 |
| Local directions | 13 / 20 | 0 |
| ParticleGAN | 13 / 20 | 0 |
| ParticleGAN 0.19.1 | 13 / 20 | 0 |
| Round 1 | 13 / 20 | 0 |
| Starting winner | 13 / 20 | 0 |
| Untrained directions | 13 / 20 | 0 |
| First four-direction round | 12 / 20 | 0 |
| Four directions | 12 / 20 | 0 |
| Previous component search | 12 / 20 | 0 |
| Stack logistic | 12 / 20 | 0 |
| Shuffled | 5 / 20 | 0 |
| Shuffled directions | 5 / 20 | 0 |

### COPD · extending the search · all compounds

Both airway growth Z scores above 1.96 at 5 µM Retrospective. Hold out whole chemical families. Compare five picks on exactly the same drugs. [Source](research/treatment/current_v17/EXPANDED_PLAN.md) · [Registered lists](research/rounds/2026-12-21-expanded-all/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Forward + chemistry fill | 1 / 5 | 0 |
| Forward + hidden | 1 / 5 | 0 |
| Forward + hidden · measured tissue | 1 / 5 | 0 |
| Forward + landmarks | 1 / 5 | 0 |
| Forward + output | 1 / 5 | 0 |
| Chemistry | 0 / 5 | 0 |
| Chemistry estimates only | 0 / 5 | 0 |
| Chemistry fill | 0 / 5 | 0 |
| Estimates only | 0 / 5 | 0 |
| Forward | 0 / 5 | 0 |
| Forward + chemistry estimates only | 0 / 5 | 0 |
| Forward + estimates only | 0 / 5 | 0 |
| Forward + first layer | 0 / 5 | 0 |
| Forward + hidden · compressed tissue | 0 / 5 | 0 |
| Forward + opposite | 0 / 5 | 0 |
| Forward + shuffled | 0 / 5 | 0 |
| Hidden | 0 / 5 | 0 |
| Opposite | 0 / 5 | 0 |
| Three neighbors | 0 / 5 | 0 |

### COPD · extending the search · compounds with measured RNA

Both airway growth Z scores above 1.96 at 5 µM Retrospective. Hold out whole chemical families. Compare five picks on exactly the same drugs. [Source](research/treatment/current_v17/EXPANDED_PLAN.md) · [Registered lists](research/rounds/2026-12-21-expanded-near/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Forward + first layer | 1 / 5 | 0 |
| Forward + hidden | 1 / 5 | 0 |
| Forward + hidden · measured tissue | 1 / 5 | 0 |
| Forward + landmarks | 1 / 5 | 0 |
| Forward + output | 1 / 5 | 0 |
| Chemistry | 0 / 5 | 0 |
| Chemistry estimates only | 0 / 5 | 0 |
| Earlier combination | 0 / 5 | 0 |
| Estimates only | 0 / 5 | 0 |
| Forward | 0 / 5 | 0 |
| Forward + chemistry estimates only | 0 / 5 | 0 |
| Forward + estimates only | 0 / 5 | 0 |
| Forward + hidden · compressed tissue | 0 / 5 | 0 |
| Forward + opposite | 0 / 5 | 0 |
| Forward + shuffled | 0 / 5 | 0 |
| Hidden | 0 / 5 | 0 |
| Opposite | 0 / 5 | 0 |
| Three neighbors | 0 / 5 | 0 |

### Which inhaled steroid reduced COPD flare-ups on the same background therapy?

A lower rate of moderate or severe flare-ups with a 95% upper rate ratio below one or two-sided P below .05 in the specified comparison. Retrospective. One choice from three inhaled steroids. Trials used different combinations. This cannot rank clinical efficacy between inhalers. [Source](research/treatment/current_v17/INHALER_BONE_PLAN.md) · [Registered lists](research/rounds/2026-12-21-inhaler-bone/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Compressed · Both signs | 1 / 1 | 0 |
| Compressed · Even points | 1 / 1 | 0 |
| Compressed · First gene replay | 1 / 1 | 0 |
| Compressed · Negative only | 1 / 1 | 0 |
| Compressed · Odd points | 1 / 1 | 0 |
| Compressed · Positive only | 1 / 1 | 0 |
| Compressed · Subtract reference | 1 / 1 | 0 |
| Measured · Both signs | 1 / 1 | 0 |
| Measured · Even points | 1 / 1 | 0 |
| Measured · First gene replay | 1 / 1 | 0 |
| Measured · Negative only | 1 / 1 | 0 |
| Measured · Odd points | 1 / 1 | 0 |
| Measured · Positive only | 1 / 1 | 0 |
| Measured · Subtract reference | 1 / 1 | 0 |
| ParticleGAN · Both signs | 1 / 1 | 0 |
| ParticleGAN · Even points | 1 / 1 | 0 |
| ParticleGAN · First gene replay | 1 / 1 | 0 |
| ParticleGAN · Negative only | 1 / 1 | 0 |
| ParticleGAN · Odd points | 1 / 1 | 0 |
| ParticleGAN · Positive only | 1 / 1 | 0 |
| ParticleGAN · Subtract reference | 1 / 1 | 0 |

### COPD · reverse drug search · daily

Nominal superiority in copd breathing questionnaire. A test of ranking only. Larger effects, harms and replication are separate. Retrospective. Same compounds and slots for each ranking, frozen before grading. [Source](research/treatment/current_v17/INVERSE_PLAN.md) · [Registered lists](research/rounds/2026-12-21-inverse-daily/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Blank | 0 / 4 | 3 |
| Combined | 0 / 4 | 2 |
| Combined unscaled | 0 / 4 | 3 |
| Combined · measured | 0 / 4 | 3 |
| Combined · projected average | 0 / 4 | 2 |
| Difference | 0 / 4 | 3 |
| Enrollment | 0 / 4 | 3 |
| Forward | 0 / 4 | 2 |
| Forward · measured | 0 / 4 | 2 |
| Forward · projected average | 0 / 4 | 2 |
| Opposite | 0 / 4 | 3 |
| Reverse | 0 / 4 | 4 |
| Reverse · measured | 0 / 4 | 4 |
| Reverse · projected average | 0 / 4 | 4 |
| Unscaled | 0 / 4 | 4 |

### COPD · reverse drug search · lab

Both airway growth Z scores above 1.96 at 5 µM Retrospective. Same compounds and slots for each ranking, frozen before grading. [Source](research/treatment/current_v17/INVERSE_PLAN.md) · [Registered lists](research/rounds/2026-12-21-inverse-lab/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Blank | 1 / 5 | 0 |
| Chemistry | 0 / 5 | 0 |
| Combined | 0 / 5 | 0 |
| Combined unscaled | 0 / 5 | 0 |
| Combined · measured | 0 / 5 | 0 |
| Combined · projected average | 0 / 5 | 0 |
| Difference | 0 / 5 | 0 |
| Forward | 0 / 5 | 0 |
| Forward · measured | 0 / 5 | 0 |
| Forward · projected average | 0 / 5 | 0 |
| Opposite | 0 / 5 | 0 |
| Reverse | 0 / 5 | 0 |
| Reverse · measured | 0 / 5 | 0 |
| Reverse · projected average | 0 / 5 | 0 |
| Three neighbors | 0 / 5 | 0 |
| Unscaled | 0 / 5 | 0 |

### COPD · reverse drug search · rna

A positive direct airway RNA score in both lab measurements. Retrospective. Same compounds and slots for each ranking, frozen before grading. [Source](research/treatment/current_v17/INVERSE_PLAN.md) · [Registered lists](research/rounds/2026-12-21-inverse-rna/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Chemistry | 5 / 10 | 0 |
| Difference | 4 / 10 | 0 |
| Forward | 4 / 10 | 0 |
| Forward · measured | 4 / 10 | 0 |
| Forward · projected average | 4 / 10 | 0 |
| Three neighbors | 4 / 10 | 0 |
| Blank | 3 / 10 | 0 |
| Combined · projected average | 3 / 10 | 0 |
| Reverse | 3 / 10 | 0 |
| Reverse · projected average | 3 / 10 | 0 |
| Combined | 2 / 10 | 0 |
| Combined · measured | 2 / 10 | 0 |
| Reverse · measured | 2 / 10 | 0 |
| Opposite | 1 / 10 | 0 |

### Does covering all four targets change which medicines we would test?

Fewer serious reports coded “Chronic obstructive pulmonary disease” in at least two informative trials, with a pooled upper 95% odds ratio limit below one. Secondary airway check. The earlier target coverage was known. Drugs with the same target tie. Use the same serious reports as the whole-lung comparison. [Source](research/treatment/current_v17/METABOLIC_AIRWAY.md) · [Registered lists](research/rounds/2026-12-21-metabolic-airway/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Alphabetical | 1 / 3 | 2 |
| Compressed target | 0 / 3 | 2 |
| Measured target | 0 / 3 | 2 |
| Number of drugs | 0 / 3 | 2 |
| Other indications | 0 / 3 | 3 |
| ParticleGAN target | 0 / 3 | 2 |
| Reference target activity | 0 / 3 | 3 |
| Study size | 0 / 3 | 3 |

### Which three of nine small molecules merit a closer look at serious event reports?

Fewer serious reports coded “Chronic obstructive pulmonary disease” in at least two informative trials, with a pooled upper 95% odds ratio limit below one. Retrospective. Trials for other conditions. Unknown includes absent or inconclusive reports. A flag only merits review. Target ties use alphabetical order. [Source](research/treatment/current_v17/METABOLIC_PLAN.md) · [Registered lists](research/rounds/2026-12-21-metabolic-molecule/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Alphabetical | 1 / 3 | 2 |
| Compressed target | 1 / 3 | 2 |
| Measured target | 1 / 3 | 2 |
| ParticleGAN target | 1 / 3 | 2 |
| Reference target activity | 1 / 3 | 2 |
| Compressed · Both signs | 0 / 3 | 2 |
| Compressed · Even points | 0 / 3 | 2 |
| Compressed · First gene replay | 0 / 3 | 2 |
| Compressed · Negative only | 0 / 3 | 3 |
| Compressed · Odd points | 0 / 3 | 3 |
| Compressed · Positive only | 0 / 3 | 2 |
| Compressed · Subtract reference | 0 / 3 | 2 |
| Measured · Both signs | 0 / 3 | 3 |
| Measured · Even points | 0 / 3 | 3 |
| Measured · First gene replay | 0 / 3 | 3 |
| Measured · Negative only | 0 / 3 | 2 |
| Measured · Odd points | 0 / 3 | 3 |
| Measured · Positive only | 0 / 3 | 3 |
| Measured · Subtract reference | 0 / 3 | 2 |
| Number of drugs | 0 / 3 | 2 |
| Other indications | 0 / 3 | 2 |
| ParticleGAN · Both signs | 0 / 3 | 3 |
| ParticleGAN · Even points | 0 / 3 | 3 |
| ParticleGAN · First gene replay | 0 / 3 | 3 |
| ParticleGAN · Negative only | 0 / 3 | 3 |
| ParticleGAN · Odd points | 0 / 3 | 2 |
| ParticleGAN · Positive only | 0 / 3 | 3 |
| ParticleGAN · Subtract reference | 0 / 3 | 2 |
| Study size | 0 / 3 | 2 |

### Which three of all 15 medicines merit a closer look at serious event reports?

Fewer serious reports coded “Chronic obstructive pulmonary disease” in at least two informative trials, with a pooled upper 95% odds ratio limit below one. Retrospective. Trials for other conditions. Unknown includes absent or inconclusive reports. A flag only merits review. Target ties use alphabetical order. [Source](research/treatment/current_v17/METABOLIC_PLAN.md) · [Registered lists](research/rounds/2026-12-21-metabolic-target/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Alphabetical | 1 / 3 | 2 |
| Compressed target | 0 / 3 | 3 |
| Measured target | 0 / 3 | 3 |
| Number of drugs | 0 / 3 | 2 |
| Other indications | 0 / 3 | 3 |
| ParticleGAN target | 0 / 3 | 3 |
| Reference target activity | 0 / 3 | 3 |
| Study size | 0 / 3 | 3 |

### Equivalent notation · COPD breathing questionnaire · molecule ranking

Nominal superiority in copd breathing questionnaire. A test of ranking only. Larger effects, harms and replication are separate. Sensitivity on existing outcomes. Same parents and budget. Three input strings are still one drug. The mean combines prediction vectors before scoring. [Source](research/treatment/current_v17/NOTATION_PLAN.md) · [Registered lists](research/rounds/2026-12-21-notation-daily/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Compressed · Both signs · Worst rank | 1 / 4 | 1 |
| Compressed · Positive only · Canonical | 1 / 4 | 2 |
| Compressed · Positive only · Canonical and A | 1 / 4 | 2 |
| Measured · Both signs · Canonical | 1 / 4 | 2 |
| Measured · Negative only · Canonical | 1 / 4 | 2 |
| Measured · Positive only · Canonical | 1 / 4 | 2 |
| Measured · Positive only · Canonical and A | 1 / 4 | 2 |
| Measured · Positive only · Rewrite A | 1 / 4 | 2 |
| Measured · Subtract reference · Canonical | 1 / 4 | 2 |
| Measured · Subtract reference · Canonical and A | 1 / 4 | 2 |
| ParticleGAN · Positive only · Canonical | 1 / 4 | 2 |
| ParticleGAN · Positive only · Canonical and A | 1 / 4 | 2 |
| Compressed · Both signs · A and B | 0 / 4 | 2 |
| Compressed · Both signs · Canonical | 0 / 4 | 2 |
| Compressed · Both signs · Canonical and A | 0 / 4 | 2 |
| Compressed · Both signs · Canonical and B | 0 / 4 | 2 |
| Compressed · Both signs · Mean of three | 0 / 4 | 2 |
| Compressed · Both signs · Rewrite A | 0 / 4 | 1 |
| Compressed · Both signs · Rewrite B | 0 / 4 | 2 |
| Compressed · Negative only · A and B | 0 / 4 | 3 |
| Compressed · Negative only · Canonical | 0 / 4 | 3 |
| Compressed · Negative only · Canonical and A | 0 / 4 | 2 |
| Compressed · Negative only · Canonical and B | 0 / 4 | 3 |
| Compressed · Negative only · Mean of three | 0 / 4 | 3 |
| Compressed · Negative only · Rewrite A | 0 / 4 | 2 |
| Compressed · Negative only · Rewrite B | 0 / 4 | 3 |
| Compressed · Negative only · Worst rank | 0 / 4 | 2 |
| Compressed · Positive only · A and B | 0 / 4 | 1 |
| Compressed · Positive only · Canonical and B | 0 / 4 | 3 |
| Compressed · Positive only · Mean of three | 0 / 4 | 2 |
| Compressed · Positive only · Rewrite A | 0 / 4 | 2 |
| Compressed · Positive only · Rewrite B | 0 / 4 | 2 |
| Compressed · Positive only · Worst rank | 0 / 4 | 2 |
| Compressed · Subtract reference · A and B | 0 / 4 | 3 |
| Compressed · Subtract reference · Canonical | 0 / 4 | 2 |
| Compressed · Subtract reference · Canonical and A | 0 / 4 | 3 |
| Compressed · Subtract reference · Canonical and B | 0 / 4 | 2 |
| Compressed · Subtract reference · Mean of three | 0 / 4 | 3 |
| Compressed · Subtract reference · Rewrite A | 0 / 4 | 4 |
| Compressed · Subtract reference · Rewrite B | 0 / 4 | 2 |
| Compressed · Subtract reference · Worst rank | 0 / 4 | 2 |
| Measured · Both signs · A and B | 0 / 4 | 4 |
| Measured · Both signs · Canonical and A | 0 / 4 | 3 |
| Measured · Both signs · Canonical and B | 0 / 4 | 4 |
| Measured · Both signs · Mean of three | 0 / 4 | 4 |
| Measured · Both signs · Rewrite A | 0 / 4 | 3 |
| Measured · Both signs · Rewrite B | 0 / 4 | 4 |
| Measured · Both signs · Worst rank | 0 / 4 | 4 |
| Measured · Negative only · A and B | 0 / 4 | 3 |
| Measured · Negative only · Canonical and A | 0 / 4 | 2 |
| Measured · Negative only · Canonical and B | 0 / 4 | 2 |
| Measured · Negative only · Mean of three | 0 / 4 | 3 |
| Measured · Negative only · Rewrite A | 0 / 4 | 3 |
| Measured · Negative only · Rewrite B | 0 / 4 | 3 |
| Measured · Negative only · Worst rank | 0 / 4 | 2 |
| Measured · Positive only · A and B | 0 / 4 | 3 |
| Measured · Positive only · Canonical and B | 0 / 4 | 3 |
| Measured · Positive only · Mean of three | 0 / 4 | 3 |
| Measured · Positive only · Rewrite B | 0 / 4 | 2 |
| Measured · Positive only · Worst rank | 0 / 4 | 3 |
| Measured · Subtract reference · A and B | 0 / 4 | 4 |
| Measured · Subtract reference · Canonical and B | 0 / 4 | 2 |
| Measured · Subtract reference · Mean of three | 0 / 4 | 4 |
| Measured · Subtract reference · Rewrite A | 0 / 4 | 3 |
| Measured · Subtract reference · Rewrite B | 0 / 4 | 3 |
| Measured · Subtract reference · Worst rank | 0 / 4 | 2 |
| ParticleGAN · Both signs · A and B | 0 / 4 | 1 |
| ParticleGAN · Both signs · Canonical | 0 / 4 | 2 |
| ParticleGAN · Both signs · Canonical and A | 0 / 4 | 2 |
| ParticleGAN · Both signs · Canonical and B | 0 / 4 | 2 |
| ParticleGAN · Both signs · Mean of three | 0 / 4 | 2 |
| ParticleGAN · Both signs · Rewrite A | 0 / 4 | 2 |
| ParticleGAN · Both signs · Rewrite B | 0 / 4 | 3 |
| ParticleGAN · Both signs · Worst rank | 0 / 4 | 2 |
| ParticleGAN · Negative only · A and B | 0 / 4 | 3 |
| ParticleGAN · Negative only · Canonical | 0 / 4 | 1 |
| ParticleGAN · Negative only · Canonical and A | 0 / 4 | 3 |
| ParticleGAN · Negative only · Canonical and B | 0 / 4 | 3 |
| ParticleGAN · Negative only · Mean of three | 0 / 4 | 3 |
| ParticleGAN · Negative only · Rewrite A | 0 / 4 | 3 |
| ParticleGAN · Negative only · Rewrite B | 0 / 4 | 3 |
| ParticleGAN · Negative only · Worst rank | 0 / 4 | 1 |
| ParticleGAN · Positive only · A and B | 0 / 4 | 1 |
| ParticleGAN · Positive only · Canonical and B | 0 / 4 | 3 |
| ParticleGAN · Positive only · Mean of three | 0 / 4 | 1 |
| ParticleGAN · Positive only · Rewrite A | 0 / 4 | 2 |
| ParticleGAN · Positive only · Rewrite B | 0 / 4 | 2 |
| ParticleGAN · Positive only · Worst rank | 0 / 4 | 2 |
| ParticleGAN · Subtract reference · A and B | 0 / 4 | 4 |
| ParticleGAN · Subtract reference · Canonical | 0 / 4 | 3 |
| ParticleGAN · Subtract reference · Canonical and A | 0 / 4 | 3 |
| ParticleGAN · Subtract reference · Canonical and B | 0 / 4 | 2 |
| ParticleGAN · Subtract reference · Mean of three | 0 / 4 | 3 |
| ParticleGAN · Subtract reference · Rewrite A | 0 / 4 | 4 |
| ParticleGAN · Subtract reference · Rewrite B | 0 / 4 | 3 |
| ParticleGAN · Subtract reference · Worst rank | 0 / 4 | 3 |
| Study size | 0 / 4 | 3 |

### Equivalent notation · Additional placebo comparisons · CellGemma and molecule

Favorable estimate on one specified primary measure with a two-sided P below 0.05 or a 95% interval excluding no effect. Sensitivity on existing outcomes. Same parents and budget. Three input strings are still one drug. The mean combines prediction vectors before scoring. [Source](research/treatment/current_v17/NOTATION_PLAN.md) · [Registered lists](research/rounds/2026-12-21-notation-primary/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Compressed · Both signs · Canonical | 4 / 4 | 0 |
| Compressed · Both signs · Canonical and A | 4 / 4 | 0 |
| Compressed · Both signs · Worst rank | 4 / 4 | 0 |
| Compressed · Negative only · Canonical and A | 4 / 4 | 0 |
| Compressed · Negative only · Mean of three | 4 / 4 | 0 |
| Compressed · Positive only · Canonical | 4 / 4 | 0 |
| Measured · Both signs · Canonical | 4 / 4 | 0 |
| ParticleGAN · Both signs · Canonical | 4 / 4 | 0 |
| ParticleGAN · Negative only · Canonical | 4 / 4 | 0 |
| ParticleGAN · Positive only · Canonical | 4 / 4 | 0 |
| ParticleGAN · Positive only · Canonical and A | 4 / 4 | 0 |
| Compressed · Both signs · Canonical and B | 3 / 4 | 0 |
| Compressed · Both signs · Mean of three | 3 / 4 | 0 |
| Compressed · Both signs · Rewrite A | 3 / 4 | 1 |
| Compressed · Negative only · Canonical | 3 / 4 | 0 |
| Compressed · Negative only · Canonical and B | 3 / 4 | 0 |
| Compressed · Negative only · Rewrite A | 3 / 4 | 1 |
| Compressed · Negative only · Rewrite B | 3 / 4 | 0 |
| Compressed · Negative only · Worst rank | 3 / 4 | 0 |
| Compressed · Positive only · Canonical and A | 3 / 4 | 0 |
| Compressed · Positive only · Mean of three | 3 / 4 | 0 |
| Compressed · Positive only · Rewrite A | 3 / 4 | 0 |
| Compressed · Subtract reference · Canonical | 3 / 4 | 1 |
| Compressed · Subtract reference · Canonical and A | 3 / 4 | 1 |
| Compressed · Subtract reference · Rewrite A | 3 / 4 | 0 |
| Compressed · Subtract reference · Worst rank | 3 / 4 | 1 |
| Measured · Both signs · Canonical and A | 3 / 4 | 0 |
| Measured · Negative only · Canonical | 3 / 4 | 0 |
| Measured · Negative only · Canonical and A | 3 / 4 | 1 |
| Measured · Negative only · Rewrite A | 3 / 4 | 1 |
| Measured · Positive only · Canonical | 3 / 4 | 0 |
| Measured · Positive only · Canonical and A | 3 / 4 | 0 |
| Measured · Positive only · Canonical and B | 3 / 4 | 1 |
| ParticleGAN · Both signs · Canonical and A | 3 / 4 | 1 |
| ParticleGAN · Both signs · Rewrite A | 3 / 4 | 1 |
| ParticleGAN · Both signs · Worst rank | 3 / 4 | 1 |
| ParticleGAN · Negative only · Canonical and A | 3 / 4 | 1 |
| ParticleGAN · Negative only · Canonical and B | 3 / 4 | 1 |
| ParticleGAN · Negative only · Mean of three | 3 / 4 | 1 |
| ParticleGAN · Negative only · Worst rank | 3 / 4 | 0 |
| ParticleGAN · Positive only · Canonical and B | 3 / 4 | 0 |
| ParticleGAN · Positive only · Mean of three | 3 / 4 | 0 |
| ParticleGAN · Positive only · Rewrite A | 3 / 4 | 0 |
| ParticleGAN · Subtract reference · Canonical | 3 / 4 | 1 |
| ParticleGAN · Subtract reference · Canonical and A | 3 / 4 | 0 |
| ParticleGAN · Subtract reference · Worst rank | 3 / 4 | 0 |
| Compressed · Both signs · A and B | 2 / 4 | 0 |
| Compressed · Both signs · Rewrite B | 2 / 4 | 0 |
| Compressed · Negative only · A and B | 2 / 4 | 1 |
| Compressed · Positive only · A and B | 2 / 4 | 0 |
| Compressed · Positive only · Canonical and B | 2 / 4 | 0 |
| Compressed · Positive only · Worst rank | 2 / 4 | 0 |
| Compressed · Subtract reference · Canonical and B | 2 / 4 | 1 |
| Compressed · Subtract reference · Mean of three | 2 / 4 | 1 |
| Compressed · Subtract reference · Rewrite B | 2 / 4 | 0 |
| Measured · Both signs · A and B | 2 / 4 | 0 |
| Measured · Both signs · Canonical and B | 2 / 4 | 1 |
| Measured · Both signs · Mean of three | 2 / 4 | 1 |
| Measured · Negative only · A and B | 2 / 4 | 1 |
| Measured · Negative only · Canonical and B | 2 / 4 | 1 |
| Measured · Negative only · Mean of three | 2 / 4 | 1 |
| Measured · Negative only · Rewrite B | 2 / 4 | 1 |
| Measured · Negative only · Worst rank | 2 / 4 | 1 |
| Measured · Positive only · A and B | 2 / 4 | 0 |
| Measured · Positive only · Mean of three | 2 / 4 | 0 |
| Measured · Positive only · Rewrite A | 2 / 4 | 0 |
| Measured · Subtract reference · Canonical | 2 / 4 | 0 |
| Measured · Subtract reference · Canonical and A | 2 / 4 | 0 |
| Measured · Subtract reference · Canonical and B | 2 / 4 | 1 |
| Measured · Subtract reference · Rewrite B | 2 / 4 | 0 |
| ParticleGAN · Both signs · A and B | 2 / 4 | 1 |
| ParticleGAN · Both signs · Canonical and B | 2 / 4 | 1 |
| ParticleGAN · Both signs · Rewrite B | 2 / 4 | 1 |
| ParticleGAN · Negative only · A and B | 2 / 4 | 1 |
| ParticleGAN · Negative only · Rewrite A | 2 / 4 | 1 |
| ParticleGAN · Negative only · Rewrite B | 2 / 4 | 1 |
| ParticleGAN · Positive only · A and B | 2 / 4 | 0 |
| ParticleGAN · Positive only · Rewrite B | 2 / 4 | 0 |
| ParticleGAN · Positive only · Worst rank | 2 / 4 | 0 |
| ParticleGAN · Subtract reference · Canonical and B | 2 / 4 | 1 |
| ParticleGAN · Subtract reference · Rewrite B | 2 / 4 | 0 |
| Compressed · Positive only · Rewrite B | 1 / 4 | 0 |
| Compressed · Subtract reference · A and B | 1 / 4 | 1 |
| Measured · Both signs · Rewrite A | 1 / 4 | 1 |
| Measured · Both signs · Rewrite B | 1 / 4 | 0 |
| Measured · Both signs · Worst rank | 1 / 4 | 1 |
| Measured · Positive only · Rewrite B | 1 / 4 | 0 |
| Measured · Positive only · Worst rank | 1 / 4 | 1 |
| Measured · Subtract reference · A and B | 1 / 4 | 0 |
| Measured · Subtract reference · Mean of three | 1 / 4 | 1 |
| Measured · Subtract reference · Rewrite A | 1 / 4 | 0 |
| Measured · Subtract reference · Worst rank | 1 / 4 | 1 |
| ParticleGAN · Both signs · Mean of three | 1 / 4 | 1 |
| ParticleGAN · Subtract reference · A and B | 1 / 4 | 1 |
| ParticleGAN · Subtract reference · Mean of three | 1 / 4 | 1 |
| ParticleGAN · Subtract reference · Rewrite A | 1 / 4 | 1 |
| Study size | 1 / 4 | 0 |

### Which five compounds would we pick if medicines had their own slots?

Active in both CFTR variant follow-ups. Retrospective. We reserved every candidate family across all groups and compared five choices per rule. Clinical and historical database matches can include experimental or withdrawn compounds. The smaller product subset and earlier search are reported separately. [Source](research/treatment/current_v17/PRIOR_USE_PLAN.md) · [Registered lists](research/rounds/2026-12-21-prior-use/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Joint First logistic | 2 / 5 | 0 |
| Raw Joint First logistic | 2 / 5 | 0 |
| Covariance | 1 / 5 | 0 |
| Deposited score | 1 / 5 | 0 |
| Equal vote | 1 / 5 | 0 |
| Example mean | 1 / 5 | 0 |
| Fixed examples | 1 / 5 | 0 |
| Fresh | 1 / 5 | 0 |
| Joint First boosting | 1 / 5 | 0 |
| Joint First forest | 1 / 5 | 0 |
| Joint Full forest | 1 / 5 | 0 |
| Joint Full logistic | 1 / 5 | 0 |
| Local | 1 / 5 | 0 |
| Minimum First boosting | 1 / 5 | 0 |
| Minimum First forest | 1 / 5 | 0 |
| Minimum First logistic | 1 / 5 | 0 |
| Minimum Full forest | 1 / 5 | 0 |
| ParticleGAN | 1 / 5 | 0 |
| Product First boosting | 1 / 5 | 0 |
| Product First forest | 1 / 5 | 0 |
| Product First logistic | 1 / 5 | 0 |
| Product Full forest | 1 / 5 | 0 |
| Product consensus | 1 / 5 | 0 |
| Raw Average First boosting | 1 / 5 | 0 |
| Raw Average First forest | 1 / 5 | 0 |
| Raw Average Full forest | 1 / 5 | 0 |
| Raw Joint First boosting | 1 / 5 | 0 |
| Raw Joint First forest | 1 / 5 | 0 |
| Raw Joint Full forest | 1 / 5 | 0 |
| Raw Joint Full logistic | 1 / 5 | 0 |
| Raw Minimum First boosting | 1 / 5 | 0 |
| Raw Minimum First forest | 1 / 5 | 0 |
| Raw Minimum First logistic | 1 / 5 | 0 |
| Raw Minimum Full forest | 1 / 5 | 0 |
| Raw Product First boosting | 1 / 5 | 0 |
| Raw Product First forest | 1 / 5 | 0 |
| Raw Product First logistic | 1 / 5 | 0 |
| Raw Product Full forest | 1 / 5 | 0 |
| Raw Product consensus | 1 / 5 | 0 |
| Round 1 | 1 / 5 | 0 |
| Starting winner | 1 / 5 | 0 |
| Minimum Full logistic | 0 / 5 | 0 |
| Product Full logistic | 0 / 5 | 0 |
| Raw Average First logistic | 0 / 5 | 0 |
| Raw Average Full logistic | 0 / 5 | 0 |
| Raw Minimum Full logistic | 0 / 5 | 0 |
| Raw Product Full logistic | 0 / 5 | 0 |
| Shuffled | 0 / 5 | 0 |

### Does ParticleGAN 0.19.1 change which compounds we would test?

Active in both CFTR variant follow-ups. We repeated the same four-round search and varied when the calculation switched precision. Shuffled controls break the training association. The same measurements are reused. [Source](research/treatment/current_v17/RIDGE_PLAN.md) · [Registered lists](research/rounds/2026-12-21-ridge/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Forest | 16 / 20 | 0 |
| Joint Full forest | 16 / 20 | 0 |
| Minimum Full forest | 15 / 20 | 0 |
| Precision fixed examples | 14 / 20 | 0 |
| Earlier precision switch | 13 / 20 | 0 |
| First logistic | 13 / 20 | 0 |
| ParticleGAN | 13 / 20 | 0 |
| ParticleGAN 0.19.1 | 13 / 20 | 0 |
| Precision repair | 13 / 20 | 0 |
| Starting winner | 13 / 20 | 0 |
| Stack logistic | 12 / 20 | 0 |
| Earlier precision switch shuffled | 5 / 20 | 0 |
| ParticleGAN 0.19.1 shuffled | 5 / 20 | 0 |

### Can other diseases help us rank drugs for breathing and daily activity in COPD?

A reported favorable statistical comparison for breathing and daily activity in COPD in the first eligible study. Larger benefits, repeat evidence and harms are separate checks. Retrospective. We chose 16 weights on the other two diseases. ParticleGAN tried to improve on 64 starting rules in 1,200 updates. The distance and precision changes are separate software checks. [Source](research/treatment/current_v17/RANK_TRANSFER_PLAN.md) · [Registered lists](research/rounds/2026-12-22-ranking-transfer/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| 1,024 tokens · compressed tissue | 1 / 4 | 2 |
| Average difference | 1 / 4 | 2 |
| Average of the top 24 | 1 / 4 | 2 |
| Best starting rule | 1 / 4 | 1 |
| Both changes | 1 / 4 | 1 |
| Both directions · measured tissue | 1 / 4 | 2 |
| Equal weights | 1 / 4 | 1 |
| First position minus reference on generated tissue | 1 / 4 | 2 |
| First position · compressed tissue | 1 / 4 | 2 |
| First position · generated tissue | 1 / 4 | 2 |
| First position · measured tissue | 1 / 4 | 2 |
| Initial distance change | 1 / 4 | 1 |
| ParticleGAN 0.19.1 | 1 / 4 | 1 |
| Precision change | 1 / 4 | 1 |
| Random proposals | 1 / 4 | 1 |
| Ridge regression | 1 / 4 | 2 |
| Small changes to the best 24 | 1 / 4 | 1 |
| 1,024 tokens · generated tissue | 0 / 4 | 2 |
| 1,024 tokens · measured tissue | 0 / 4 | 3 |
| 8,192 tokens · compressed tissue | 0 / 4 | 3 |
| 8,192 tokens · generated tissue | 0 / 4 | 3 |
| 8,192 tokens · measured tissue | 0 / 4 | 3 |
| Both directions · compressed tissue | 0 / 4 | 2 |
| Both directions · generated tissue | 0 / 4 | 2 |
| Target · compressed tissue | 0 / 4 | 2 |
| Target · generated tissue | 0 / 4 | 2 |
| Target · measured tissue | 0 / 4 | 2 |
| Trial size | 0 / 4 | 3 |

### Can a wider search improve our picks for breathing and daily activity in COPD?

A favorable statistical comparison for breathing and daily activity in COPD in the largest eligible study after the updated review. We check repeat results and harms separately. Retrospective. We gave ParticleGAN the same 24 examples under four settings. Only complete pairs at 1,200 updates on the published release appear here. The effect size and software checks are separate. [Source](research/treatment/current_v17/PREFERENCE_PLAN.md) · [Registered lists](research/rounds/2026-12-22-search-diversity/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Average difference | 2 / 4 | 1 |
| Average of the top 24 | 2 / 4 | 1 |
| Both directions · measured tissue | 2 / 4 | 1 |
| Ridge regression | 2 / 4 | 1 |
| Trial size | 2 / 4 | 1 |
| 1,024 tokens · compressed tissue | 1 / 4 | 2 |
| Alzheimer’s settings | 1 / 4 | 1 |
| Alzheimer’s settings with bounded outputs | 1 / 4 | 1 |
| Best starting rule | 1 / 4 | 1 |
| Both directions · compressed tissue | 1 / 4 | 1 |
| Both directions · generated tissue | 1 / 4 | 1 |
| Controller | 1 / 4 | 1 |
| Controller with linear outputs | 1 / 4 | 1 |
| Equal weights | 1 / 4 | 1 |
| First position minus reference on generated tissue | 1 / 4 | 2 |
| First position · compressed tissue | 1 / 4 | 2 |
| First position · generated tissue | 1 / 4 | 2 |
| First position · measured tissue | 1 / 4 | 2 |
| Random proposals | 1 / 4 | 1 |
| Small changes to the best 24 | 1 / 4 | 1 |
| 1,024 tokens · generated tissue | 0 / 4 | 2 |
| 1,024 tokens · measured tissue | 0 / 4 | 3 |
| 8,192 tokens · compressed tissue | 0 / 4 | 3 |
| 8,192 tokens · generated tissue | 0 / 4 | 3 |
| 8,192 tokens · measured tissue | 0 / 4 | 3 |
| Target · compressed tissue | 0 / 4 | 2 |
| Target · generated tissue | 0 / 4 | 2 |
| Target · measured tissue | 0 / 4 | 2 |

### Did population simulation identify more lab results for COPD? Blood peak subset

Airway cell growth above the cutoff in both donors at 5 µM. The repeat purchase is a separate check. Retrospective comparison of 46 listed medicines. The first lists used predicted RNA. The diagnostic lists used recorded drug RNA. The exposure subset uses an estimated blood peak. Tissue levels remain unknown. [Source](research/treatment/simulation/PLAN.md) · [Registered lists](research/rounds/2026-12-24-simulation-peak/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| ParticleGAN · predicted RNA | 0 / 3 | 0 |
| Observed mean · predicted RNA | 0 / 3 | 0 |
| Observed population · predicted RNA | 0 / 3 | 0 |
| Projected population · predicted RNA | 0 / 3 | 0 |
| ParticleGAN mean · predicted RNA | 0 / 3 | 0 |
| Three neighbors and observed mean · predicted RNA | 0 / 3 | 0 |
| Opposite step in ParticleGAN · predicted RNA | 0 / 3 | 0 |
| ParticleGAN · measured RNA | 0 / 3 | 0 |
| Observed mean · measured RNA | 0 / 3 | 0 |
| Observed population · measured RNA | 0 / 3 | 0 |
| Projected population · measured RNA | 0 / 3 | 0 |
| ParticleGAN mean · measured RNA | 0 / 3 | 0 |
| Opposite step in ParticleGAN · measured RNA | 0 / 3 | 0 |

### Did population simulation identify more lab results for COPD?

Airway cell growth above the cutoff in both donors at 5 µM. The repeat purchase is a separate check. Retrospective comparison of 304 listed medicines. The first lists used predicted RNA. The diagnostic lists used recorded drug RNA. [Source](research/treatment/simulation/PLAN.md) · [Registered lists](research/rounds/2026-12-24-simulation-screen/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| ParticleGAN · measured RNA | 1 / 5 | 0 |
| Projected population · measured RNA | 1 / 5 | 0 |
| ParticleGAN mean · measured RNA | 1 / 5 | 0 |
| ParticleGAN · predicted RNA | 0 / 5 | 0 |
| Observed mean · predicted RNA | 0 / 5 | 0 |
| Observed population · predicted RNA | 0 / 5 | 0 |
| Projected population · predicted RNA | 0 / 5 | 0 |
| ParticleGAN mean · predicted RNA | 0 / 5 | 0 |
| Three neighbors and observed mean · predicted RNA | 0 / 5 | 0 |
| Opposite step in ParticleGAN · predicted RNA | 0 / 5 | 0 |
| Observed mean · measured RNA | 0 / 5 | 0 |
| Observed population · measured RNA | 0 / 5 | 0 |
| Opposite step in ParticleGAN · measured RNA | 0 / 5 | 0 |

### Did gene activity point the same way at two concentrations for COPD?

Agreement of the two drug responses with each other and with the external tissue reference. Retrospective. Pick three from 170 medicines using only the higher concentration. The other concentration and growth warnings were checked separately. [Source](research/treatment/simulation/LEVEL_PLAN.md) · [Registered lists](research/rounds/2026-12-24-simulation-two-levels/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| ParticleGAN | 0 / 3 | 0 |
| Observed mean | 0 / 3 | 0 |
| Projected population | 0 / 3 | 0 |
| Opposite step in ParticleGAN | 0 / 3 | 0 |

<!-- end follow-ups -->

## Evidence and reproduction

### Could azithromycin prevent more COPD flare-ups?

**About 11 fewer people per 100 had a treated flare-up** when azithromycin was added to usual care for one year in a selected high-risk group. Hearing changes, heart rhythm risks and antibiotic resistance limit who might benefit.

[Check the trial counts and safety limits](https://difflabai.github.io/copd-perturb-gan/flare-ups.html) · [View the chart](docs/flare-ups.svg) · [Sources and limitations](research/treatment/evidence_update/README.md)

Run `python3 -B research/build.py --check` from the repository root to verify the scored round and report. The JSON includes each selected identity, outcome and input hash. [Machine-readable leaderboard](docs/leaderboard.json) · [Round adapter](research/round.py) · [How to score the next round](research/PROTOCOL.md#replay-or-open-a-round)

[Full 355-drug study](docs/screen.html) · [Model card and weights](MODEL_CARD.md) · [Reproduce the underlying screens](REPRODUCE.md)
