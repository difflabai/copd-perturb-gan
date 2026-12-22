# Did comparing inhalers help?

**We found a benefit our COPD ranking missed.** Glycopyrronium helped some people feel better at six months. We matched four trials of the same powder inhaler in current or former smokers. In three, 10 to 13 more people per 100 improved than with placebo. The fourth found 4 more, with room for no difference. Our 25-drug search left it off the shortlist. ParticleGAN underestimated the benefit in both trials we scored. We saw no clear advantage over tiotropium. [Check the one-year result, harms and forecasts](MATCHED_EVIDENCE.md)

[What changed when we used drug targets?](TARGET_FORECAST.md) We underestimated the change in breathing scores in both trials.

[What changed when we compared 30 diabetes trials?](MATCHED_REPORTS.md) We still can’t tell which drug prevents more flare-ups.

[See the current candidates](https://difflabai.github.io/copd-perturb-gan/#treatment-guide) · [Compare predictions with patient outcomes](MOLECULE_FORECAST.md) · [Repeat the eight-run test](FORECAST_STABILITY.md) · [Compare diabetes treatments](DIABETES_CHOICE.md) · [Compare the two settings](FORMULATION_CHECK.md) · [Check the latest release used](RELEASE.md)

**All three picks had a signal.** Among six drugs, ParticleGAN and a simple ranking by trial size both found umeclidinium, budesonide and indacaterol. Only budesonide met our larger benefit threshold. Pneumonia was more frequent. These are established treatments. [Compare the trials and harms](COMPARATORS.md)

**What changed when the trial added budesonide?** **At a year, about 8 more people per 100 felt better and 2 more had confirmed pneumonia.** Both groups took the same two other inhaled drugs. We matched the follow-up periods. The reports grouped people differently, so we still can’t tell how many improved without a pneumonia record. [Which two counts do we need?](ETHOS_YEAR.md)

**How many improved without a pneumonia record?** At 24 weeks we found **0.7 to 15.1 more per 100** with budesonide across the possible ways to match the trial records. The reports count people differently. Chance could explain the difference, and it could disappear when we include responses after people stopped treatment. [See how we matched the reports](INHALER_BENEFIT.md)

**We saw no clear increase for any of the three picks.** In the budesonide trial, 118 of 2,157 left because of an adverse event, compared with 147 of 2,143 on the same two drugs without budesonide. **Why did we flag budesonide?** More people got pneumonia. [See what triggered each warning](COMPLETION.md).

**No. The search missed two of three promising results.** In this separate test of 25 drugs, ParticleGAN kept the same four picks. Of those four, only revefenacin passed our survey test. Picking the four largest trials found tiotropium and formoterol, the two we missed. Our second pick, tadalafil, raised a concern. Three of five deaths in its group happened before the first dose. [Check the trials and the timing](RANK_TRANSFER.md). [A wider search](PREFERENCES.md) found no extra winners. Looking beyond the largest study uncovered five drugs with at least two favorable survey results.

**With dupilumab, about 8 and 5 more people per 100 felt better after a year.** These trials enrolled people with frequent flare-ups and high blood eosinophils. The second result was uncertain. Both trials showed fewer flare-ups. We also checked twice the usual survey target. About eight extra people per 100 reached it in each trial. [See our calculation, ensifentrine and side effects](RESPONDERS.md).

**We got the direction right in 18 of 21 trials.** So did always picking the first treatment in our table. ParticleGAN missed all three gaps of four points or more on a 100-point lung health survey. [One inhaler comparison](OUTSIDE.md) gave a more useful answer. In people with a recent flare-up, about **49 in 100** improved by at least four points on indacaterol with glycopyrronium versus **44 in 100** on salmeterol with fluticasone.

**More people reported better breathing-related health on revefenacin.** At the strength sold in the US, about **11 more per 100 assessed** improved compared with placebo after 12 weeks. Missing results for 284 of 1,070 people could change that conclusion. Our first ParticleGAN ranking put this existing COPD drug second of 25. A later version put it 13th. [Compare three trials](REVEFENACIN.md) · [Why the rank changed](SECOND_GENE.md)

**We can’t predict who benefits from budesonide.** With ParticleGAN, Google’s CellGemma matched its own earlier answers for seven of seven repeated drugs. It missed the inhaler people took in all four 29-drug comparisons. In airway samples from 36 people with COPD, budesonide ranked 25th. [See the four comparisons](INHALER_DECODER.md) [Original nine-drug test](INHALER.md)

**No.** ParticleGAN and CellGemma picked budesonide. [Rewriting the same number](INHALER_PLASMA.md) could change our pick. In two trials, people with more eosinophils, a type of white blood cell, saw a larger drop in flare-ups. [Compare the groups, pneumonia and fractures](INHALER_BONE.md)

**Worth a direct test.** Serious reports labeled COPD were less common on SGLT drugs in 16 of 24 follow-up trials that recorded any. Chance could explain the difference. We also saw more reports of a dangerous acid buildup in the blood. Our model’s top pick, **empagliflozin**, needs a trial measuring flare-ups. [Compare the evidence](METABOLIC.md)

**ParticleGAN 0.19.1 reproduced all 18 current fits.** Measured cells still gave the more accurate prediction for new donors. [See the errors and run the comparison](RELEASE.md) The tissue profiles from ParticleGAN 0.19.0 matched exactly.

**The latest release fixed the crash and kept all 20 picks.** With every training family available, 13 passed the two airway lab tests. A simpler rule found 16. [Check the ParticleGAN 0.19.1 replay](RIDGE.md)

**We cut the error in our first flare-up forecast by 17%.** That fixed a problem in how we trained ParticleGAN. We were still within 0.1% of using one curve for everyone. Treatment group alone could never give the 5% gain we were looking for in these records. [See the limit](../acetylcysteine/CONDITIONAL.md)

## Did real measurements help the model?

**The lab could tell the drugs apart much better than our model.** Repeat airway measurements got 91% of pairs right. With examples from the other series, ParticleGAN, CellGemma and chemistry got 47%. Chemistry alone got 54% and found five RNA signals in ten picks. Our model found four. Belinostat still needs a second level and a test of airway function. [What we learned from the repeats](CALIBRATION.md)

**We moved a growth signal from 41st to 10th, but it failed a repeat.** We added a network that starts with the RNA change we want and looks for drugs that might produce it. None of our first five choices increased growth in both donors. Metolazone was the first to pass, then missed with fresh material. [Which drugs dropped out?](INVERSE.md)

**We let CellGemma write eight times as much. It still missed revefenacin.** Our four COPD picks included three unclear comparisons and one miss. Revefenacin rose from 22nd to 13th of 25. The first prediction alone ranked it second. Running the long version again changed almost every pick. [What changed for each drug?](FULL_DECODER.md)

**Our only hit failed when the lab tried a fresh supply.** We can now rank all 691 drugs, up from 438. Matching RNA through a third model moved metolazone from 54th to fourth. All five picks already had measurements. Filling gaps found no new lead. [Which comparisons did we recover?](EXPANDED.md)

## Did more measurements give us a COPD lead?

**No. We found enough repeat measurements for 161 drugs, up from 124.** Only gemcitabine showed the gene change on every plate at two plausible concentrations. Growth fell sharply in other tests at nearby levels. We’d set it aside. [See every comparison](PLATES.md)

## Did a wider search find a COPD candidate?

**Thirteen of 20 still passed both airway tests.** ParticleGAN proposed 17 extra compounds. Five passed. None survived selection. Letting the proposals vote on one pick per group kept one of those five and cost another pass. A random forest found 16. [See the new choices](SIGNED.md)

**Only one of three familiar hits could reach our top five.** We missed vorinostat even though it could reach fourth. No mix of the 16 scores could get quinestrol or semaxanib in. These tests don’t establish a benefit for breathing. [What our search could reach](ATTAINABLE.md)

**Giving these compounds their own five places changed the pick.** ParticleGAN found semaxanib and dropped vorinostat. Both passed two cell tests. The original lab score found one pass too. Semaxanib caused lung damage in rats, so we set it aside. [See the five choices](PRIOR_USE.md)

**Tiotropium fell from first to last among 25 COPD drugs** when we rewrote the same structures. Only umeclidinium stayed in the top four. All three lists missed revefenacin. [What we fixed before inference](NOTATION.md) · [Our rounding check](PRECISION.md)

**A better breathing test didn’t always mean better daily life.** We matched both results in 47 COPD trials. Aclidinium improved airflow in three studies, but in one, the placebo group reported just as much relief. We got ParticleGAN working better on repeated data. A simple comparison still predicted daily life more accurately. [See the three trials](LINKED.md)

**In ten more trials, we underestimated the relief from umeclidinium.** When it was added to two inhaled medicines, we predicted a 0.71-point gain in breathing-related health. People reported a 1.80-point gain on average. Removing one unreliable study from training made more difference than switching models. [See how we checked](OTHER_TRIALS.md)

## Did repeating the search help?

**Extra training rounds added no airway passes.** ParticleGAN kept 18 of its first 20 choices. Thirteen passed both tests each time. A random forest got 16. No medicine on our lists made the final 20. [See which two choices changed](ITERATION.md) [What limited the search?](CHOICE.md)

## Can we recognize a drug in a second lab?

**The COPD model performed close to chance in a second blood study.** In a test on 128 drugs, ParticleGAN’s search matched the right drug over a rival 51.6% of the time. A simpler rule got 54.3%. Real blood data from another lab helped on a smaller set. No drug passed the blood screen. [Compare the labs](SPIN.md)

## Did the picks make breathing less of a burden?

**The models found no new drug for easier breathing.** We compared 25 drugs using a questionnaire about daily life. With and without ParticleGAN, revefenacin was the only one of four picks to stand out. Its first result didn’t survive a check for testing several outcomes. A second trial was inconclusive. [Compare the picks and missing results](EVERYDAY.md)

## Did any pick help people breathe easier in two trials?

**None of our picks passed twice.** Only one of 18 drugs with a second trial passed both tests. That result depended on which analysis we used. [Compare the 18 pairs](RECOVERY.md)

**No. Revefenacin fell from second to fifth of 25.** The new list missed the one favorable breathing result. Two other picks lacked a usable statistical comparison. [Compare both directions](SECOND_GENE.md)

## Can RNA help predict loss of lung function?

**An airway score may help predict decline.** For 33 former smokers, adding ParticleGAN to clinical information cut average prediction error from 36.7 to 29.5 mL per year. Simple RNA reached 30.2. The gain shrank after we accounted for when people quit. We can’t choose a drug from this. [Check the prediction errors and 199 label shuffles](FORMER.md)

## Did a drug pass the blood test in all three people?

**No drug cleared the blood test in all three people.** Only nine of 121 cleared the RNA bar even once. In a separate check, another lab’s data helped us tell drugs apart. [Compare the 121 drugs](BLOOD_DRUGS.md)

## Can a blood test tell us who struggles to walk?

**The blood score tracked reduced airflow. It didn’t help predict walking distance.** We tested it in 67 former smokers with COPD from another study. Using their clinical measurements alone gave slightly smaller errors. We wouldn’t choose a steroid on this evidence. [Check what the blood model learned](BLOOD.md)

## Can we connect lung cells with breathing?

**The air-sac score tracked worse breathing in ten groups of former smokers.** A simple average tied ParticleGAN. The airway score picked up both inhalers. We still need evidence that the score can help us choose a medicine. [See how breathing and inhaler results compare](BREATHING.md)

## Did predicting the two checks separately help?

**Predicting each test separately cost us two complete passes.** The new ParticleGAN ranking found 12 in 20, versus 14 before. A random forest found 16. None of the 12 was on our medicine lists. [See what we changed and what it cost](COMPONENT.md)

## Can a smoke response tell us which drug to test?

**The model learned the effect of smoke. That alone can’t tell us which drug helps COPD.** It recognized the direction of change in all three donors. A simple average did slightly better. The result for one inhaler depended on which genes we measured. [Compare smoke and COPD in the same samples](SMOKE.md)

## What did we find in a different drug library?

**A second library gave us three growth signals worth explaining.** Apigenin, genistein and resveratrol repeated with fresh material. None cleared the cutoff at one tenth the concentration. A simple chemistry model picked all three. ParticleGAN found two only when it had examples from related drugs. [Check the doses and the candidate list](LIBRARY.md)

## Can another tissue warn us about slow airway growth?

**Other tissues missed most airway warnings.** Of 30 compounds that slowed airway growth, 24 raised no warning in bone cells or neurons. ParticleGAN caught 0 in 20 picks. We still need growth and function measured in the airways. [Compare the same 774 compounds](THREE.md)

## Can we predict which airway readings will repeat?

**ParticleGAN found 14 passes in 20 airway retests. A random forest found 16.** No medicine we recognized made ParticleGAN’s list. Vorinostat came closest. These tests used an inherited channel defect, so they can’t show better breathing after smoking damage. [Check what repeated](RECHECK.md)

## Which of 774 drugs held up with a fresh supply?

**Ten high readings became four with fresh material.** ParticleGAN and the first donor’s result chose the same 20 of 774 compounds. Without that first reading, the model found one of the ten, luteolin. The starting rule found it too. [See what helped and which drugs repeated](AIRWAY_RETEST.md)

## Which airway signals merit a function test?

**What did we learn from the growth tests?** We could read approximate sizes for six compounds. Luteolin’s cell clusters measured about 1.09 times control at one level and returned to about control at twice that level. [See the six compounds and the exposure check](AREA.md)

## Do airway signals survive buying fresh material?

**Earlier comparison of 691 compounds.** With the first reading, both methods found all eight high readings in the second donor. This list left out luteolin. [See the first study](FIRST.md)

## Would we spend twenty retests differently for COPD?

**ParticleGAN found 11 repeat gene signals in 20 picks. Random mixtures found 12.** Acyclovir passed twice at one concentration. The other six levels missed. We found no new treatment lead. [Check acyclovir and all 3,310 compounds](RETEST.md)

## Can we skip a second airway measurement?

**A second airway measurement told us which drug was which in 91% of pairs.** CellGemma got 49% with a ParticleGAN lung profile and 49% with untreated airway cells. We wouldn’t use these predictions to replace a lab reading. [Check the 241 pairs](CONTROLS.md)

## Would a model that predicts both donors have picked a better drug?

**The paired model missed all eight drugs that raised growth in both airway donors.** It also missed all 35 low-growth warnings on a separate list. Each list had 20 places. [Compare the model with simpler options](PAIRED.md)

## Can we recognize a drug in airway cells?

Full RNA identified the right drug in 85% of matched pairs. A single ParticleGAN score got 57%. No medicine passed our full check at two plausible amounts. [Compare the results](BRONCHIAL.md)

## Which COPD results held up in more trials?

ParticleGAN and CellGemma picked four drugs that beat placebo on airflow. A simpler method tied. On seven drugs outside the earlier panel, the models found just one confirmed hit in four. We’d test whether a new pick improves how people feel or function. [Read the trial comparison](TRIALS.md)

## Did learning from the whole growth reading help?

**We’re still missing low airway growth.** We used the size of every change and kept a better starting rule when ParticleGAN offered a weaker one. The new list missed all 35 warnings in 20 checks. Cell images caught two. [Compare all the rules](CONTROLLERS.md)

## Did the same drug leave a similar signal in people?

**[Yes for budesonide in airway brushes. We couldn’t tell for azithromycin in sputum.](MATCHED.md)** The model recognized both lab responses in cells from new donors. That alone was too weak a test to use for choosing medicines.

**[Changing the cells did not resolve the azithromycin result.](IMMUNE.md)** The model and a direct average both recognized the lab response in all six donors. The comparison in people stayed uncertain.

## What did the training fix change?

**[The fixed model recognized maturing cells in 12 of 12 people, up from 4.](CILIA.md)** With the same CellGemma forecasts, it chose the higher percentage of ciliated cells 3 times out of 4. A simple average tied it. The lower concentration had the higher percentage every time. The [airway study](AIRWAY.md) and [second lung study](LABELS.md) test the disease signal separately.

## Earlier v17 comparison in lung cells

[Run the current model](RELEASE.md#run-the-current-training-comparison) · [What fixed the shared model?](LABELS.md) · [What changed with the release defaults?](DEFAULTS.md) · [ParticleGAN 0.19.0 refit](RELEASE.md) · [Did the new recipe help?](UPGRADE.md) · [Full RNA reconstruction](FULL_RNA.md) · [Held-donor errors outside the fitted genes](recon_summary.csv)

**No reliable recovery.** Correcting the label passed to the penalty did not make the conditional generator a useful stand-alone disease reference. Retain its prespecified [airway test](../airway/PROTOCOL.md) as a separate comparison against measured growth. Do not prioritize an exposure because it points against this generator.

[Training one network per class](SEPARATE.md) recovered the training contrast, but average performance on the independent cohort deteriorated. The basal-cell model improved distributional fit in all four splits and missed the held-out contrast criterion.

## What the held-out donors showed

We refit all six primary models on ParticleGAN 0.19.0 with the [ALZ Unified v17 configuration](../formulation.json), including the two original seeds and 3,000 updates. The original training hashes matched. The training contrast had mean length 1.457 in the eight standardized coordinates. The new models gave 0.033. Each of the six retained only 1.2% to 4.0% of its training contrast. Repeating with jittered particles gave 1.1% to 3.6%. The archived models retained 1.1% to 4.8%. Normalizing these small differences to length one can produce a complete ranking from a weak signal. Cosines between the two seeds in the three new fits were 0.38, −0.02 and 0.22. [Before normalization](separation.csv) · [Archived](archived_separation.csv) · [Between seeds](agreement.csv)

| Reference | Held-out energy score | External energy score | Cosine with held-out difference | Cosine with external difference |
| --- | ---: | ---: | ---: | ---: |
| Pool the two groups with equal weights | 1.616 | 2.406 | Undefined | Undefined |
| Use measured training cells by diagnosis | 1.627 | 2.536 | 0.467 | −0.254 |
| Unified v17, 750 updates | 1.682 | 2.573 | 0.120 | −0.044 |
| Unified v17, 1,500 updates | 1.712 | 2.611 | 0.142 | −0.002 |
| Unified v17, 3,000 updates | 1.682 | 2.606 | 0.086 | −0.224 |

Energy score averages distance to an observation minus half the expected distance between two independent draws from the same prediction. Lower is better. Weight diagnosis groups equally, donors equally within diagnosis and cells equally within donor. Average folds equally and, for v17, average both seeds. A direction with a cosine near zero tells us little about the direction of a measured difference. The empirical direction transferred poorly too.

The three held-out folds reuse 12 people in GSE173896, eight with COPD and four smoking controls, as training or test donors according to the split. The four independent smoking-exposed people in GSE171541, two per group, are evaluated with each projection. Repeated evaluations yield no extra people. The small cohorts and possible effects of sampling and disease severity limit interpretation. This is a diagnostic on previously examined cohorts. [Coverage](coverage.csv) · [Learning curves](learning.csv) · [All fold results](diagnostics.csv) · [Design](PROTOCOL.md)

## Replay

Use the [pinned environment](../requirements-0.19.0.txt) with the [project's processed AT2 files](../../../protocols/pilot.md). From this directory, the saved fits suffice to verify every table. The tests observe the label inside the penalty during training, check paired inference and verify donor weighting on unbalanced synthetic data.

```sh
python -B -m unittest test_condition
python -B diagnose.py /path/to/data/processed
python -B separation.py /path/to/data/processed
```

To refit, run `python -B v17.py /path/to/data/processed` in a clean copy with the [fit directory](fit/) moved aside, then repeat the checks. The comparison [weights](../weights/) stay separate. The [training input check](inputs.py) compares the source hash for each fold and seed. The [training code](v17.py) retains the ALZ formulation, feeds one group per update, and routes the label to the critic and the penalty. This does not turn the released scalar trainer into a disease-specific loss. The [gene directions](directions.csv) average within model over common latent particles, then normalize the projected contrast separately for each model. The airway analysis averages the six resulting directions.

We also rebuilt the [six no-label controls](../weights/) from the source training matrices under **ParticleGAN 0.19.0**. The [independent refit](refit.py) bypasses the saved weights while it trains. After training it checks every generator parameter, particle center, training hash, donor ID and original formulation digest against the [older 0.16.2 comparison](https://github.com/difflabai/copd-perturb-gan/tree/895ff4ac83d053ccffdc77631636ea4b33a08daf/research/treatment/weights). All six matched exactly. The missing penalty label is intentional for this check. The generator receives the group. The comparison tells us the software upgrade alone leaves this result unchanged.

To check the archived controls from scratch, run the following in this directory. The historical comparison requires that Git commit locally. Omit the flag to verify the new fits alone. To stage new fits outside the checkout add `--output /path/to/new-directory`.

```sh
python -B refit.py /path/to/data/processed --compare-original
python -B -m unittest test_control
```
