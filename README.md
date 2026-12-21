# Did we find a new way to make breathing easier in COPD?

**We found no new treatment for COPD.** We ranked **25 drugs**. None of ParticleGAN’s four picks had a clear win on a breathing questionnaire. Two fell short and two lacked a usable test. The list based on measured tissue picked up one possible benefit with **revefenacin**. It didn’t hold up after accounting for other tests.

We asked Google’s **CellGemma** which drugs might shift gene activity toward a healthier pattern. We now read both increases and decreases. One list uses tissue patterns learned by **ParticleGAN 0.19.0**, the other uses measurements. **Revefenacin dropped from second to fifth.** [Compare all 25 drugs](research/treatment/current_v17/SECOND_GENE.md) · [First test](research/treatment/current_v17/EVERYDAY.md) · [Repeat trials](research/treatment/current_v17/RECOVERY.md)

![Revefenacin fell from second to fifth of 25 on the ParticleGAN list. Measured tissue ranked it third. No other drug in the chart passed the trial test.](docs/second-gene.svg)

## Could acetylcysteine prevent repeat flare-ups?

We counted moderate or severe attacks in a two-year trial. Of the **15 fewer attacks per 100 people** on acetylcysteine, about 11 were repeat attacks. One person can have several attacks.

The trial found no clear benefit on total attacks or lung function, its two main measures. We’d check repeat attacks in people with a recent flare-up who have quit smoking and use maintenance inhalers. [How we counted](research/treatment/acetylcysteine/README.md)

[Open the report](https://difflabai.github.io/copd-perturb-gan/) · [Look up 529 medicines](https://difflabai.github.io/copd-perturb-gan/#medicines) · [Compare the three searches](https://difflabai.github.io/copd-perturb-gan/searches/)

## Did the lab screen find a lead?

**No drug passed both lab checks.** Of **529 medicines**, 170 fell short and 359 lacked enough data.

![COPD. Of 529 medicines, 0 passed both checks, 170 fell short and 359 had too little data.](docs/decision.svg)

We also found enough repeat tests for 161 drugs, up from 124. Only gemcitabine changed gene activity consistently at both levels. Other tests showed poor cell growth. [Which airway tests repeated?](research/treatment/current_v17/PLATES.md) [Trials of losartan](research/treatment/trial_events/README.md)

<details>
<summary>What did the two lab checks measure?</summary>

1. **Gene activity.** Did the drug move gene activity away from the pattern we saw in damaged airways? We required a clear change at two drug levels within the estimated range in blood.
2. **Cell growth.** At similar levels, did cells grow at least 80% as much as cells without the drug?

We checked medicines listed in the US or Canada. We needed two reliable lab readings within the estimated blood range. The lower level had to be at most half the higher one. These lab tests can’t tell us whether a drug would make breathing easier. Drug levels in blood can differ from those in the lungs. [How we compared medicines](research/treatment/exposure_gaps/PLAN.md)


[Find missing tests](https://difflabai.github.io/copd-perturb-gan/comparisons/#find?show=all&disease=copd) · [Compare all three diseases](https://difflabai.github.io/copd-perturb-gan/searches/) · [See the 11 COPD plans for missing tests](https://difflabai.github.io/copd-perturb-gan/searches/#find?show=fits&disease=copd)

</details>

## What did ParticleGAN add?

After we fixed training, the model learned how lung cells differed in the first study. The average difference went the other way in a second study, even in the measured cells. [What we fixed in ParticleGAN](research/treatment/current_v17/LABELS.md) · [Repeat the training](research/treatment/current_v17/RELEASE.md#run-the-current-training-comparison)

**Thirteen of 20 still passed both airway tests.** ParticleGAN proposed 17 extra compounds. Five passed. None survived selection. Letting the proposals vote on one pick per group kept one of those five and cost another pass. A random forest found 16. [See the new choices](research/treatment/current_v17/SIGNED.md)

[Did feedback help?](research/treatment/current_v17/ITERATION.md) · [What happened in a second lab?](research/treatment/current_v17/SPIN.md) · [More model tests](research/treatment/current_v17/README.md) · [Earlier results](HISTORY.md)

<details>
<summary>See the earlier lab and ranking charts</summary>

![At 10 µM the growth signal was 1.0% of control for mirdametinib, 0.6% for binimetinib, 21.8% for trametinib and 11.0% for midostaurin. All were below our 80% minimum.](docs/search.svg)

![Among ten picks each, ParticleGAN found zero repeat signals and then one. A model using two other cell types found one. Both found crizotinib, which had a growth warning.](docs/methods.svg)

![At the high level the first and later plates agreed 64% of the time. At lower levels they agreed 57%. Both ParticleGAN retries matched 57% of the high-level comparisons.](docs/order.svg)

[Measurements and rankings](research/treatment/repurpose/README.md) · [Scoring protocol](research/PROTOCOL.md)

</details>

## Explore the evidence

[Serious flare-ups and losartan](research/treatment/trial_events/README.md) · [Lung function after quitting](research/treatment/current_v17/FORMER.md) · [Breathing training](research/treatment/activity/README.md)

[All comparisons](RESEARCH.md) · [Treatment studies](research/treatment/README.md) · [Study guide](STUDY_GUIDE.md) · [Questions for trial teams](research/treatment/SHARE.md)
