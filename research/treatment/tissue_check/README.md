# Can we tell when an inhaler changes gene activity?

**Matching smoking history helped.** In a separate randomized study, our revised score detected a change toward the comparison group without COPD when people added budesonide to formoterol. The original score and the version built with ParticleGAN pointed the other way.

**This is a result about how to compare medicines.** It gives us a reason to test the revised score on other drugs. We cannot tell from gene activity whether someone breathes more easily or can do more in daily life.

![Among 36 people, the smoking-matched score aligned with the treatment response at +0.324. The original measured score was −0.066 and the ParticleGAN score −0.064. These scores measure gene activity.](../../../docs/tissue-check.svg)

[Compare the scores](trial.csv) · [Check every possible assignment](exact.csv) · [Who had both visits?](visits.csv) · [Back to the search](https://difflabai.github.io/copd-perturb-gan/#tissue-check)

## What did we change?

Our [original score](../repurpose/PROTOCOL.md) compared cells from eight people with severe COPD and a smoking history with cells from eight healthy nonsmokers. A difference might come from smoking, disease or the kinds of cells collected.

We already had [six other comparisons](../cessation/PATIENT_PLAN.md) using airway samples from people with and without COPD, matched by whether they were current or former smokers. We gave each comparison equal weight. They share source studies. They do not count as six independent trials.

## What happened in a different trial?

We [locked the rules](https://github.com/difflabai/copd-perturb-gan/commit/1e48567797c56a85c3fb334216e1da229b61e766) before scoring [DISARM](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE162120). This randomized study compared inhalers in people with mild to very severe COPD. We measured the change in bronchial brush samples over 12 weeks, then compared that change between groups. Within each treatment group we gave equal weight to people who currently smoked and people who had stopped.

Of 63 people randomized, 54 had both samples. Our main comparison was **16 who received budesonide plus formoterol against 20 who received formoterol alone**. The third arm changed two drugs and reused the same comparison group.

| Score on the same 861 genes | Alignment with the main treatment difference | 95% interval |
|---|---:|---:|
| Six smoking comparisons together | +0.324 | +0.072 to +0.412 |
| Original measured score | −0.066 | −0.094 to −0.005 |
| Original ParticleGAN score | −0.064 | −0.091 to −0.007 |

Alignment ranges from −1 to +1. Positive means gene activity moved toward the comparison group without COPD. The estimated gain over the measured score was +0.390 (paired interval +0.095 to +0.488). The gain over ParticleGAN was +0.388 (+0.098 to +0.484). The tissue source, gene coverage and clinical mix changed alongside smoking history. We cannot attribute the whole gain to smoking.

**The result was close.** The planned test of change along the smoking-matched direction gave p = 0.044. We then checked all 1,479,526,048 ways of exchanging the two treatment labels within smoking groups, keeping group sizes fixed. The two-sided result was p = 0.045. This checks sampling under those assumptions. It does not resolve missing visits.

* Both smoking groups pointed the same way. Neither subgroup alone gave a clear answer. When we kept only people whose recorded smoking status stayed the same, 34 remained. Alignment stayed close (+0.319), with more uncertainty (exact p = 0.068).
* The sign survived dropping any one person, the most influential gene and the patterns shared with two earlier steroid comparisons. After removing both earlier patterns, alignment was +0.350 on 859 genes.
* For salmeterol plus fluticasone versus formoterol, 18 versus 20, alignment was +0.325 (−0.082 to +0.450, exact p = 0.157). The interval includes no effect. This comparison cannot isolate fluticasone.

## What led us to try it?

In [GLUCOLD](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE36221), 37 people on fluticasone alone and 16 on placebo had biopsies before treatment and at month six. The original score gave +0.046 (−0.017 to +0.097, p = 0.192). ParticleGAN gave +0.052 (p = 0.128). All six smoking comparisons were positive (+0.190 to +0.340), which led to the separate DISARM test.

The original score also gave a strong positive reading at month 30 in the group that stopped fluticasone at month six, relative to placebo. That group had a history of treatment. It cannot serve as a known zero response. In [11 healthy volunteers](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE83233) receiving both budesonide and placebo at different visits, the original score was +0.004. We kept these studies separate. [All comparisons](results.csv) · [Groups and time points](design.csv) · [Common genes](prior.csv)

## What would change a drug decision?

Test whether the revised score puts drugs with better **airway function** ahead of drugs that simply slow growth. We need a repeat in viable airway tissue at credible active concentrations, with mucus movement and the airway barrier measured together. In people, we need results on breathing, flares, activity, loss of lung function and harms. No candidate advances on this control check.

[Would better lung concentration data help?](EXPOSURE.md) · [First plan](PLAN.md) · [Second plan](DISARM.md) · [Reproduce the tests](REPLAY.md)
