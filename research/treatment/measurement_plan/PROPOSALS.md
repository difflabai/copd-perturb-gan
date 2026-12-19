# Did ParticleGAN learn to propose useful drug rankings?

**We fixed the repeated lists. We still couldn’t pick the stronger drug response reliably.** The original model proposed almost the same top ten drugs 24 times. The new model gave us about 20 different lists per 24 tries. That didn’t translate to more accurate predictions than a simple regression on the same inputs.

[Interactive comparison](https://difflabai.github.io/copd-perturb-gan/comparisons/#proposals) · [Plan before training](https://github.com/difflabai/copd-perturb-gan/blob/96658db8c4e2b79b00f4a7c0ccfdfb4f80795fcf/research/treatment/measurement_plan/PROPOSAL_PLAN.md) · [Predictions before scoring](https://github.com/difflabai/copd-perturb-gan/tree/3b4c3031ccd72db609c497eac931a6750bd34105/research/treatment/measurement_plan/proposals)

## Did the extra choices help?

We asked which of two medicines had the stronger repeat gene response at the **same two amounts**. We hid results from the target cell line when selecting weights. We used 13 summaries from other cells, including readings scored with our trained models, and three predictions from [Google’s CellGemma representations](GEMMA.md). We reused the same frozen network outputs. All new ParticleGAN training used the [0.19.0 wheel](../current_v17/RELEASE.md).

| Study | Drug pairs | Families | Previous v17 | New v21, linear output | Regression | CellGemma alone |
|---|---:|---:|---:|---:|---:|---:|
| COPD | 2,503 | 101 | 49.4% / 52.7% | 50.9% / 47.4% | 53.3% | 56.1% |
| Osteoporosis | 2,633 | 112 | 54.0% / 53.8% | 53.7% / 54.8% | 55.9% | 53.9% |
| Alzheimer’s | 20 | 6 | 55% / 35% | 40% / 35% | 60% | 60% |

Both runs are shown in seed order, 22 then 251. A coin flip averages 50%. We show the new default with the [recommended linear output](https://github.com/HyperGAN/ParticleGAN/blob/v0.19.0/docs/discrete-and-continuous-outputs.md). The plan compared several options without naming one winner. See [all scores](proposals/scores.csv) for every option and [paired differences](proposals/contrasts.csv) for uncertainty.

For COPD the changes versus regression were **−2.3** and **−5.8 percentage points**. The paired 95% intervals ran from −5.8 to +0.9 and from −10.5 to −1.3 points. For bone they were −2.2 and −1.1 points, with both intervals including zero. The neural study had just seven medicines. On the 1,841 newly comparable COPD pairs the new recipe got 49.8% and 46.2% right versus 52.5% for regression. For the 2,032 added bone pairs it got 53.7% and 54.8% versus 55.4%. For the 13 added neural pairs it got 46.2% twice versus 53.8%.

Only **27 of 5,156** pairs had exactly one medicine pass the repeat gene test. All involved the same medicine, pralatrexate, in the bone study. The new linear runs both picked it every time. So did a simple average. Each apparent hit had a growth warning. The other 5,129 pairs compare two misses. Getting their order right cannot show that a medicine helps people.

In a second check, we hid whole chemical families from training and predicted measurements matching open questions. In the exact COPD comparison the new scores were 56.5% and 56.4%, compared with 57.9% for regression on measured inputs alone. None of those drugs passed. The bone comparisons matched earlier misses and the neural comparisons used nearby concentrations. Neither supplied the planned exact open test. We report them separately. [What the matching means](FAMILIES.md) · [Results by fold](proposals/by_fold.csv)

## What changed inside the search?

Each proposal sets 16 weights. We trained on the best 24 of 64 examples and gave each search the same number of attempts. The figures below average 30 searches on a development fold, before choosing a single proposal. Distinct lists count sets of ten drugs. Reordering the same ten counts once.

| Approach | Runs finished | Different lists out of 24 | Spread relative to examples |
|---|---:|---:|---:|
| Original examples | 30/30 | 23.23 | 100% |
| Untrained network | 30/30 | 21.53 | 39% |
| Gaussian draws | 30/30 | 22.83 | 92% |
| v17, original output | 30/30 | 1.17 | 0.5% |
| v17, linear | 27/30 | 1.11 | 0.4% |
| v21, original output | 30/30 | 19.67 | 89% |
| v21, linear | 30/30 | 20.17 | 87% |
| v21, linear with smaller steps | 30/30 | 19.97 | 77% |

**The recipe mattered more than changing the output layer.** The original output used tanh. The linear version clipped values to [−1, 1] only when evaluating proposals. At the final step 2.7% of v21 linear coordinates needed clipping. The example spread was about 0.54. The v21 linear model generated 0.47 compared with 0.003 for the original setup. Uniform random proposals gave 23.73 different lists. Diversity alone is easy to achieve.

On artificial data with a known preference, v21 linear reduced the distance between the generated weights and the examples from 1.37 to 0.14. The best of the smaller rates on that control was 0.003, with distance 0.25. We set that rate before looking at disease scores. [Known-answer check](proposals/positive.csv) · [All checkpoints](proposals/diagnostics.csv) · [Final averages](proposals/diversity.csv)

Five of 180 fits failed during matrix calculations, all with v17 linear. Two were the full COPD searches. The others were one COPD and two bone folds. The records show the exact stopping update. We never filled in a missing prediction. The 36 original v17 searches matched their saved proposals at all three checkpoints. Those earlier runs used numerical retries. We reused their successful presentation order in every arm, with no new retries. [Completion log](proposals/completion.csv) · [Chosen weights](proposals/selected.csv) · [Archived draws](proposals/draws.json.gz)

## What would justify switching?

We required each seed to beat all five simple comparisons by at least five points, with positive lower paired 95% bounds against them and chance and at least 30 families. To credit the generator we also checked for an advantage over the original method, no training, examples, their mean, Gaussian and uniform draws. We used 2,000 draws of whole families and kept both members of a pair linked by the same draw across methods. These intervals condition on fitted models. The earlier observations were known. These are retrospective checks.

**No arm met the rule.** We did not promote a ranking or assign any new result to the 162 open two-amount questions. The two v21 linear runs shared seven of ten picks in COPD, eight in osteoporosis and three in Alzheimer’s. The older [test budget](BUDGET.md) still describes the earlier lists only.

[Decision table](proposals/decision.csv) · [Overlap and warnings](proposals/overlap.csv) · [Training](proposal_fit.py) · [Selection](proposal_freeze.py) · [Scoring](proposal_score.py) · [Reproduction](REPLAY.md#repeat-the-0190-proposal-test)
