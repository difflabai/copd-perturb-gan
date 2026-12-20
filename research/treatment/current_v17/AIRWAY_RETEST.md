# Did we miss an airway lead because a measurement was missing?

**Yes. Luteolin was outside the first study. We recovered the match.** It made our list of 20 out of 774 compounds even when we hid the first airway reading. In that harder test it was our only pick with high growth in the second donor. The starting rule found it too. **We would check whether luteolin helps damaged airways clear mucus. We have no evidence here that taking it helps COPD.**

![The first donor and ParticleGAN picked the same 20. Ten had higher growth in donor two, four repeated on fresh material and two produced larger clusters.](../../../docs/airway-retest.svg)

**Where the evidence gets thin.** The screen used a light signal to measure growth. Two compounds, luteolin and leflunomide, also gave larger cell clusters. Luteolin increased colony formation in a separate test at a different level. We found no colony result for leflunomide. Only two of the four fresh growth signals had a colony measurement. [Read the plots and exposure checks](AREA.md). The 10 second-donor hits here all had a fresh result. Another 10 of our 20 choices had no fresh result.

## What we could compare

We matched compounds across three studies by chemical structure. We used only the airway endpoint to choose these drugs. Of the earlier [691](FIRST.md), **422** stayed, 269 fell out and 352 entered. Among 15 with a fresh result we kept six, dropped three and added four. Two had no usable match in either list. We kept the [disagreements](../second_donor/identity.csv) explicit. This is a new comparison on known experiments. The drug list changed. No new donors were added.

* We checked [higher growth](https://doi.org/10.1242/jcs.263487) at four days at 5 µM, using a Z score above 1.96. Nine were high in both donors and **oxfendazol** only in donor two. It missed the fresh check. Of the ten, four fresh results were positive. They were luteolin, leflunomide, nabumetone and rabeprazole.
* **Exposure remains open.** Of the top 20 with the first reading, five had levels above the earlier free blood estimates and 14 lacked an estimate, a matching product or an earlier entry. The one within the lower estimate, procainamide, missed the growth target. We still do not have a matched free airway exposure for luteolin. Its cluster result at the higher level returned to about control. Check mucus transport, wound closure, barrier and viable cell counts together across independent samples from people with smoking-related injury. Include [quercetin as a barrier comparison](../basal/function/README.md).
* **Another 503 entries remain outside this test.** [All 1,277 measured entries](../second_donor/README.md) include names we cannot link with confidence. That larger list had 13 entries high in both donors. Abacavir sulfate, one of the three larger-cluster signals, was excluded from this ranking because of a structure disagreement. Its laboratory result remains visible in the [six-compound comparison](AREA.md).

## Did the network help?

We held out four groups comprising 345 chemical families. Each rule got the same five places per group. Every choice had a measured result in donor 2a. Choosing randomly within those groups would give about 0.27 hits in 20 on average.

| Method | High in donor 2a | High in both | Hits with fresh material / measured |
|---|---:|---:|---:|
| First reading alone | 10 / 20 | 9 | 4 / 10 |
| Regression on all inputs | 9 / 20 | 9 | 4 / 9 |
| ParticleGAN with first reading | 10 / 20 | 9 | 4 / 10 |
| Starting rule with first reading | 10 / 20 | 9 | 4 / 10 |
| ParticleGAN without first reading | 1 / 20 | 1 | 1 / 1 |
| Starting rule without first reading | 1 / 20 | 1 | 1 / 1 |
| Regression without first reading | 0 / 20 | 0 | — |

The last column only covers the compounds the original study selected to retest. For example, **1 / 1 leaves 19 unknown**, and a dash means nothing was retested. We cannot infer how often a fresh test would work in the other 764 compounds.

**ParticleGAN made real proposals.** We changed the reward to prioritize finding hits in the first five positions. In the full fit with donor 1, one of eight searches improved on its starting rule during training. It kept exactly the same 20 choices after averaging over seeds. Both seeds, the old pair reward, fresh random proposals, local changes, and removing generated cell profiles or all CellGemma inputs also found ten. With a quarter, half and all training families the new method found 10, 9 and 10. It did not beat the simple first reading.

**What happened to luteolin?** With donor 1 hidden, both seeds kept the starting rule in luteolin's group. The rule put it third of 179, combining chemistry, images, RNA and model predictions. Luteolin ranked 26th there with RNA alone, 15th by chemical neighbors and 40th with the generated cell input alone. The model version optimized for ordering pairs put it 13th and missed all ten hits. A random list had a 24% chance of finding at least one. Across 1,452 hit versus miss comparisons from different families, the mixture without donor 1 ordered 50.6% correctly (95% family interval 27.3–74.6%). With the first reading it ordered 99.9% correctly. The raw first reading did too. Paired resampling put the difference in hit count between those two lists at zero throughout the middle 95% of draws.

**Did ranking ties matter?** Turning first readings into training percentiles reversed 1,434 pairs across groups, none within. The 20 first-reading choices survived. With the model one group had a tie spanning fifth place. Breaking ties by the original donor value left the 20 unchanged. On the smaller set of ten with fresh results, the top three by the raw first reading had zero repeats. The model with that reading had one, leflunomide. On converting the model scores to within-group percentiles that also fell to zero. This is why a pooled ranking across fitted groups can give a misleading impression.

[All 70 full models and comparisons](three/growth/summary.csv) · [All drug measurements](three/growth/observations.csv) · [Training runs](three/growth/training.csv) · [Weights](three/growth/weights.csv) · [Selection by group](three/growth/by_group.csv) · [Order changes](three/growth/ordering.csv) · [Later checks](three/growth/later.csv) · [Ranks and exclusions](three/growth/fresh_ranks.csv.gz)

## Replay the comparison

20 December 2026 · [Plan](https://github.com/difflabai/copd-perturb-gan/commit/ce1ace71bd25cb5fd69a71e0be37a55a706326a0) · [Rankings before scoring](https://github.com/difflabai/copd-perturb-gan/commit/784ef733eca690bc79ae4163b95888f5655ace2a) · [Family definitions](THREE_PLAN.md) · [How we fit the 16 inputs](THREE_FIT_PLAN.md)

We used [ParticleGAN 0.19.0](https://github.com/HyperGAN/ParticleGAN/releases/tag/v0.19.0) with the ALZ network dimensions, Unified v21 and linear proposal output. All 64 fits completed. Each learned from 24 examples for 1,200 updates. [CellGemma](CONTEXT.md) provided 3,100 airway responses including blanks, 1,692 reused and 1,408 new. We checked the archived controls against the actual model before scoring. We used 10,000 paired draws of whole chemical families within groups, with model scores fixed.

Use the [treatment requirements](../requirements.txt) and [environment](WARNINGS.md). Set LUNG to this checkout, BONE to [osteoporosis](https://github.com/difflabai/osteoporosis-perturb-gan/tree/8a66f071fe042416f300465888a179a0f3e4ebbd) and NEURON to [Alzheimer’s](https://github.com/difflabai/alz-perturb-gan/tree/378e680e00e070d930c42a389b22d1cbf8ebb477). From this folder the checks below use the saved neural outputs. Add `--refit` to the fitting check to redo all 64 searches. For fresh CellGemma inference set GEMMA to the [same snapshot](context/inference.json) and CACHE to a directory outside the checkout. Run `python -B three_net.py "$GEMMA" --cache "$CACHE" --check --fresh` on the matching GPU.

```sh
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH=..:../trial_effects
python -B three_base.py --check
python -B three_read.py --check
python -B three_growth_fit.py --check
python -B three_growth_eval.py --check
python -B three_growth_chart.py --check
python -B -m unittest test_three_fit test_three_growth
```
