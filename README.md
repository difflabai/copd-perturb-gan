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

<!-- end overview -->

24 December 2026 · [Simulation and code](https://difflabai.github.io/copd-perturb-gan/simulation.html) · [All three studies](https://difflabai.github.io/copd-perturb-gan/findings.html) · [Full report](https://difflabai.github.io/copd-perturb-gan/) · [Look up a medicine](https://difflabai.github.io/copd-perturb-gan/#medicines) · [Research notes](research/treatment/SHARE.md) · [Study guide](STUDY_GUIDE.md)

<!-- treatment guide -->

## What else we checked

### A comparison with group averages

When we used group averages, eight medicines moved closer at both concentrations. They included the two we saw in our ParticleGAN simulations. Neither imatinib nor benzydamine met the separate gene pattern check in lung samples. [See both checks](https://difflabai.github.io/copd-perturb-gan/simulation.html#checks)

### A separate test of 304 medicines

ParticleGAN’s first five picks missed all five drugs that increased airway cell growth in both donors. Using measured gene responses in place of chemical predictions moved metolazone from 139th to 4th. Its growth result did not repeat. [See the first list](https://difflabai.github.io/copd-perturb-gan/simulation.html#shortlist) · [Follow metolazone](https://difflabai.github.io/copd-perturb-gan/simulation.html#misses)

### What’s still open?

Would airway cells clear mucus more effectively and stay alive? We would measure both in samples from new donors, then check which way of choosing medicines predicted those results. [What we would measure](research/treatment/simulation/README.md#next-test)

<!-- end treatment guide -->

<details>
<summary>Earlier drug comparisons and model results</summary>

[Previous comparison in patients](https://difflabai.github.io/copd-perturb-gan/flare-ups.html)

## Earlier clinical plan

### What we’d check next

The **RELIANCE** trial combines hospital stays and deaths. We’d check them separately so a change in one cannot hide a change in the other. [See the comparison](https://difflabai.github.io/copd-perturb-gan/flare-ups.html#what-should-we-compare-next)

### What could change the decision?

A drop in flare-ups can come with other harms. Check hearing and antibiotic resistance with azithromycin, and weight loss with roflumilast. [Check the safety evidence](https://github.com/difflabai/alz-perturb-gan/blob/main/research/treatment/available_medicines/extension/tolerability/README.md)

### Did the model help?

The flare-up counts came from a trial. In a separate test, airflow alone beat **ParticleGAN and Google’s CellGemma** for 8 of 14 medicines. [Check our predictions](research/treatment/current_v17/MOLECULE_FORECAST.md)

## We found a benefit our COPD ranking missed.

**Glycopyrronium helped some people feel better at six months.** We matched four trials of the same powder inhaler in current or former smokers. In three, 10 to 13 more people per 100 improved than with placebo. The fourth found 4 more, with room for no difference.

**Our 25-drug search left it off the shortlist.** ParticleGAN underestimated the benefit in both trials we scored. We saw no clear advantage over tiotropium. [Check the one-year result, harms and forecasts](research/treatment/current_v17/MATCHED_EVIDENCE.md)

![At 26 weeks, 10.5, 10.1, 13.2 and 3.9 more people per 100 improved with glycopyrronium powder than with placebo. The fourth result and the one-year estimate of 3.5 were uncertain.](docs/same-question.svg)

## Did we predict how much dupilumab helped?

**We expected about half the reported improvement.** Drug targets took us from 40 to 45 of 47 comparisons. Dupilumab reduced flare-ups in people with high blood eosinophils and frequent attacks despite inhalers. [Check who benefited and what we missed](research/treatment/current_v17/TARGET_FORECAST.md)

![Breathing scores. Predicted 1.78 and 1.30 points, revised to 1.60 and 1.18. Observed 3.36 and 3.37. Second result uncertain.](docs/target-forecast.svg)

## Could a blood pressure drug prevent COPD hospital stays?

**We still can’t tell.** ParticleGAN and CellGemma picked lisinopril over losartan. Matching people on their other blood pressure medicines gave us 643 people to compare, up from 451. Too few had a lung-related hospital stay to tell which drug helped more. We recovered a comparison of amlodipine and hydrochlorothiazide. The difference was small and uncertain. [Check the results, including trouble climbing stairs](research/treatment/current_v17/BLOOD_PRESSURE.md)

![Of 15 drug pairs, comparable results rose from zero to one for lung-related hospital stays and from one to four for breathing tests. Neither survey supported a choice.](docs/blood-pressure.svg)

## We found more COPD reports. Did they change our pick?

**No.** Our model chose empagliflozin over sitagliptin. Their trial had just one serious COPD report. Across 30 diabetes trials we could compare nine drug pairs. Changing one person’s record could change the result for seven. Our model missed both of the others. [Check the 30 trials](research/treatment/current_v17/MATCHED_REPORTS.md)

![Of 18 drug pairs, nine had a lower rate of serious COPD reports on one drug. Only two kept the same lead when we changed one case. Every trial was consistent with chance.](docs/matched-reports.svg)

## Did the cell scores alone pick glycopyrronium?

The same ParticleGAN settings we used for Alzheimer’s added revefenacin to the list. Two of four picks had favorable results, matching a simple choice by trial size. Glycopyrronium still ranked 21st of 25. [See all five rankings](research/treatment/current_v17/FORMULATION_CHECK.md)

## Which inhalers did we pick first?

**Our search picked three established COPD drugs.** **We found no new treatment.** Of six drugs, our model picked three that improved a score for breathing and daily life. Choosing the three largest trials gave the same drugs in the same order.

**Budesonide** was the only pick to clear our target of five extra people per 100 feeling better. The trial compared adding it to two other inhaled drugs with taking those two alone. [Compare all three picks](research/treatment/current_v17/COMPARATORS.md)

![Our top three were umeclidinium, budesonide and indacaterol. All had a possible benefit. Ranking by trial size found the same three. Measured tissue put budesonide fifth.](docs/comparators.svg)

## What changed when the trial added budesonide?

**At a year, about 8 more people per 100 felt better and 2 more had confirmed pneumonia.** Both groups took the same two other inhaled drugs. We matched the follow-up periods. The reports grouped people differently, so we still can’t tell how many improved without a pneumonia record. [Which two counts do we need?](research/treatment/current_v17/ETHOS_YEAR.md)

![At one year, 44.2% with budesonide and 36.5% without reported better breathing and daily life. Confirmed pneumonia affected 4.2% versus 2.3%. Serious cases affected 3.0% versus 1.3%.](docs/ethos-year.svg)

**What about the first 24 weeks?** With budesonide, **0.7 to 15.1 more per 100** improved without a confirmed pneumonia record. The reports count people differently. Chance could explain the difference, and it could disappear when we include responses after people stopped treatment. [See how we matched the reports](research/treatment/current_v17/INHALER_BENEFIT.md)

## Did more people leave the inhaler trials?

**We saw no clear increase for any of the three picks.** In the budesonide trial, 118 of 2,157 left because of an adverse event, compared with 147 of 2,143 on the same two drugs without budesonide. **Why did we flag budesonide?** More people got pneumonia. [See what triggered each warning](research/treatment/current_v17/COMPLETION.md).

![People leaving after an adverse event per 100. We estimated 0.45 fewer with umeclidinium, 1.4 fewer with budesonide and 1.1 fewer with indacaterol. All three ranges include no difference.](docs/completion.svg)

## Did the new search find more drugs that make breathing easier?

**No. The search missed two of three promising results.** In this separate test of 25 drugs, ParticleGAN kept the same four picks. Of those four, only revefenacin passed our survey test. Picking the four largest trials found tiotropium and formoterol, the two we missed. Our second pick, tadalafil, raised a concern. Three of five deaths in its group happened before the first dose. [Check the trials and the timing](research/treatment/current_v17/RANK_TRANSFER.md). [A wider search](research/treatment/current_v17/PREFERENCES.md) found no extra winners. Looking beyond the largest study uncovered five drugs with at least two favorable survey results.

![ParticleGAN kept the starting order. Umeclidinium and aclidinium missed, tadalafil was unclear, and revefenacin was the one favorable pick. Tiotropium ranked fifth and formoterol last.](docs/rank-transfer.svg)

## How many more people felt better?

**With dupilumab, about 8 and 5 more people per 100 felt better after a year.** These trials enrolled people with frequent flare-ups and high blood eosinophils. The second result was uncertain. Both trials showed fewer flare-ups. We also checked twice the usual survey target. About eight extra people per 100 reached it in each trial. [See our calculation, ensifentrine and side effects](research/treatment/current_v17/RESPONDERS.md).

![Extra people per 100 with better lung health on a survey. Dupilumab had 8.4 and 4.9 more. Ensifentrine had 12.3 more and 4.9 fewer. Each comparison uses its own placebo group.](docs/response.svg)

## Did better airflow mean easier daily life?

**We got the direction right in 18 of 21 trials.** So did always picking the first treatment in our table. ParticleGAN missed all three gaps of four points or more on a 100-point lung health survey. [One inhaler comparison](research/treatment/current_v17/OUTSIDE.md) gave a more useful answer. In people with a recent flare-up, about **49 in 100** improved by at least four points on indacaterol with glycopyrronium versus **44 in 100** on salmeterol with fluticasone. **Did the cell model help?** We hid whole drug families from training. Across 14 drugs, the combined forecast missed the survey benefit by 1.75 points on average. [Airflow alone missed by 1.43](research/treatment/current_v17/MOLECULE_FORECAST.md).

![Indacaterol with glycopyrronium had a small average advantage. ParticleGAN predicted 0.83 and 0.73 points in two trials. People reported 0.80 and 1.20. An extra check gave 1.21 versus 1.23.](docs/outside.svg)

## Could we pick the best steroid for COPD flare-ups?

**No.** ParticleGAN and CellGemma picked budesonide. [Rewriting the same number](research/treatment/current_v17/INHALER_PLASMA.md) could change our pick. In two trials, people with more eosinophils, a type of white blood cell, saw a larger drop in flare-ups. [Compare the groups, pneumonia and fractures](research/treatment/current_v17/INHALER_BONE.md)

![Budesonide came first 170 times, fluticasone furoate 155 and fluticasone propionate 18. Rewriting the same three molecules changed the choice.](docs/inhaler-bone.svg)

## Can diabetes medicines prevent COPD attacks?

Our model chose **empagliflozin** over sitagliptin. Only one person had a serious COPD report in their direct trial. [See the 11 trials](research/treatment/current_v17/DIABETES_CHOICE.md) · [Check the earlier placebo comparison and harms](research/treatment/current_v17/METABOLIC.md)

![Three trials listed serious COPD reports. There were none with empagliflozin and one with sitagliptin in their direct trial.](docs/diabetes-choice.svg)

## Did our revefenacin pick hold up?

**More people reported better breathing-related health on revefenacin.** At the strength sold in the US, about **11 more per 100 assessed** improved compared with placebo after 12 weeks. Missing results for 284 of 1,070 people could change that conclusion. Our first ParticleGAN ranking put this existing COPD drug second of 25. A later version put it 13th. [Compare three trials](research/treatment/current_v17/REVEFENACIN.md) · [Why the rank changed](research/treatment/current_v17/SECOND_GENE.md)

![All three trials favored revefenacin at 175 micrograms. About 15, 6 and 13 more people per 100 assessed improved. Two individual uncertainty intervals include zero. The average was 11 more.](docs/revefenacin.svg)

## Could we predict who benefits from budesonide?

**We can’t predict who benefits from budesonide.** With ParticleGAN, Google’s CellGemma matched its own earlier answers for seven of seven repeated drugs. It missed the inhaler people took in all four 29-drug comparisons. In airway samples from 36 people with COPD, budesonide ranked 25th. [See the four comparisons](research/treatment/current_v17/INHALER_DECODER.md) [Original nine-drug test](research/treatment/current_v17/INHALER.md)

## Could acetylcysteine prevent repeat flare-ups?

**Worth testing in another trial.** We counted moderate attacks after a first treated flare-up. With matching dates, the study records allow **3.9 to 16.6 fewer attacks per 100 people** on acetylcysteine. The trial found no clear benefit for total attacks or lung function. [Check the conflicting totals and the timing assumption](research/treatment/acetylcysteine/TIMING.md)

[Open the report](https://difflabai.github.io/copd-perturb-gan/) · [Look up 529 medicines](https://difflabai.github.io/copd-perturb-gan/#medicines) · [Compare the three searches](https://difflabai.github.io/copd-perturb-gan/searches/)

</details>

## Did the lab screen find a lead?

**No drug passed both lab checks.** Of **529 medicines**, 170 fell short and 359 lacked enough data.

<details>
<summary>How we checked the lab results</summary>

![COPD. Of 529 medicines, 0 passed both checks, 170 fell short and 359 had too little data.](docs/decision.svg)

We also found enough repeat tests for 161 drugs, up from 124. Only gemcitabine changed gene activity consistently at both levels. Other tests showed poor cell growth. [Which airway tests repeated?](research/treatment/current_v17/PLATES.md) [Trials of losartan](research/treatment/trial_events/README.md)

<details>
<summary>What did the two lab checks measure?</summary>

1. **Gene activity.** Did the drug move gene activity away from the pattern we saw in damaged airways? We required a clear change at two drug levels within the estimated range in blood.
2. **Cell growth.** At similar levels, did cells grow at least 80% as much as cells without the drug?

We checked medicines listed in the US or Canada. We needed two reliable lab readings within the estimated blood range. The lower level had to be at most half the higher one. These lab tests can’t tell us whether a drug would make breathing easier. Drug levels in blood can differ from those in the lungs. [How we compared medicines](research/treatment/exposure_gaps/PLAN.md)


[Find missing tests](https://difflabai.github.io/copd-perturb-gan/comparisons/#find?show=all&disease=copd) · [Compare all three diseases](https://difflabai.github.io/copd-perturb-gan/searches/) · [See the 11 COPD plans for missing tests](https://difflabai.github.io/copd-perturb-gan/searches/#find?show=fits&disease=copd)

</details>

</details>

## What did ParticleGAN add?

**ParticleGAN 0.19.1 reproduced all 18 current fits.** For donors left out of training, the default model had 1.9% more error than a simple average when predicting the difference between lung cell groups. Even the measured difference reversed in a second study. [What we fixed](research/treatment/current_v17/LABELS.md) · [See the errors and repeat the training](research/treatment/current_v17/RELEASE.md#run-the-current-training-comparison) The tissue profiles from ParticleGAN 0.19.0 matched exactly.

<details>
<summary>Compare the model tests and all earlier rankings</summary>

**The latest release fixed the crash and kept all 20 picks.** With every training family available, 13 passed the two airway lab tests. A simpler rule found 16. [Check the ParticleGAN 0.19.1 replay](research/treatment/current_v17/RIDGE.md)

**We cut the error in our first flare-up forecast by 17%.** That fixed a problem in how we trained ParticleGAN. We were still within 0.1% of using one curve for everyone. Treatment group alone could never give the 5% gain we were looking for in these records. [See the limit](research/treatment/acetylcysteine/CONDITIONAL.md)

**We got three of three on the extra list, and zero of four on the earlier one.** The extra list was easier. Four of six drugs showed a possible benefit and a fifth lacked a usable comparison. Choosing by trial size tied the model. Of two direct comparisons with a clear winner, we picked one. [How we scored them](research/treatment/current_v17/COMPARATORS.md)

**The lab could tell the drugs apart much better than our model.** Repeat airway measurements got 91% of pairs right. With examples from the other series, ParticleGAN, CellGemma and chemistry got 47%. Chemistry alone got 54% and found five RNA signals in ten picks. Our model found four. Belinostat still needs a second level and a test of airway function. [What we learned from the repeats](research/treatment/current_v17/CALIBRATION.md)

**We moved a growth signal from 41st to 10th, but it failed a repeat.** We added a network that starts with the RNA change we want and looks for drugs that might produce it. None of our first five choices increased growth in both donors. Metolazone was the first to pass, then missed with fresh material. [Which drugs dropped out?](research/treatment/current_v17/INVERSE.md)

**We let CellGemma write eight times as much. It still missed revefenacin.** Our four COPD picks included three unclear comparisons and one miss. Revefenacin rose from 22nd to 13th of 25. The first prediction alone ranked it second. Running the long version again changed almost every pick. [What changed for each drug?](research/treatment/current_v17/FULL_DECODER.md)

**Our only hit failed when the lab tried a fresh supply.** We can now rank all 691 drugs, up from 438. Matching RNA through a third model moved metolazone from 54th to fourth. All five picks already had measurements. Filling gaps found no new lead. [Which comparisons did we recover?](research/treatment/current_v17/EXPANDED.md)

**Thirteen of 20 still passed both airway tests.** ParticleGAN proposed 17 extra compounds. Five passed. None survived selection. Letting the proposals vote on one pick per group kept one of those five and cost another pass. A random forest found 16. [See the new choices](research/treatment/current_v17/SIGNED.md)

**Only one of three familiar hits could reach our top five.** We missed vorinostat even though it could reach fourth. No mix of the 16 scores could get quinestrol or semaxanib in. These tests don’t establish a benefit for breathing. [What our search could reach](research/treatment/current_v17/ATTAINABLE.md)

**Giving these compounds their own five places changed the pick.** ParticleGAN found semaxanib and dropped vorinostat. Both passed two cell tests. The original lab score found one pass too. Semaxanib caused lung damage in rats, so we set it aside. [See the five choices](research/treatment/current_v17/PRIOR_USE.md)

**Tiotropium fell from first to last among 25 COPD drugs** when we rewrote the same structures. Only umeclidinium stayed in the top four. All three lists missed revefenacin. [What we fixed before inference](research/treatment/current_v17/NOTATION.md) · [Our rounding check](research/treatment/current_v17/PRECISION.md)

**A better breathing test didn’t always mean better daily life.** We matched both results in 47 COPD trials. Aclidinium improved airflow in three studies, but in one, the placebo group reported just as much relief. We got ParticleGAN working better on repeated data. A simple comparison still predicted daily life more accurately. [See the three trials](research/treatment/current_v17/LINKED.md)

**In ten more trials, we underestimated the relief from umeclidinium.** When it was added to two inhaled medicines, we predicted a 0.71-point gain in breathing-related health. People reported a 1.80-point gain on average. Removing one unreliable study from training made more difference than switching models. [See how we checked](research/treatment/current_v17/OTHER_TRIALS.md)

[Did feedback help?](research/treatment/current_v17/ITERATION.md) · [What happened in a second lab?](research/treatment/current_v17/SPIN.md) · [More model tests](research/treatment/current_v17/README.md) · [Earlier results](HISTORY.md)

<details>
<summary>See the earlier lab and ranking charts</summary>

![At 10 µM the growth signal was 1.0% of control for mirdametinib, 0.6% for binimetinib, 21.8% for trametinib and 11.0% for midostaurin. All were below our 80% minimum.](docs/search.svg)

![Among ten picks each, ParticleGAN found zero repeat signals and then one. A model using two other cell types found one. Both found crizotinib, which had a growth warning.](docs/methods.svg)

![At the high level the first and later plates agreed 64% of the time. At lower levels they agreed 57%. Both ParticleGAN retries matched 57% of the high-level comparisons.](docs/order.svg)

[Measurements and rankings](research/treatment/repurpose/README.md) · [Scoring protocol](research/PROTOCOL.md)

</details>

</details>

<details>
<summary>Explore the evidence and earlier studies</summary>

[Serious flare-ups and losartan](research/treatment/trial_events/README.md) · [Lung function after quitting](research/treatment/current_v17/FORMER.md) · [Breathing training](research/treatment/activity/README.md)

[All comparisons](RESEARCH.md) · [Treatment studies](research/treatment/README.md) · [Study guide](STUDY_GUIDE.md) · [Questions for trial teams](research/treatment/SHARE.md)

</details>
