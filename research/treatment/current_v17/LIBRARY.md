# Can we pick compounds for airway research without testing them first?

**Three of five picks from a simple chemistry model increased a growth signal. All three repeated with fresh material.** None met the original cutoff at one tenth the concentration. We would keep these as laboratory comparisons while we check active exposure, mucus transport and barrier function. They give us no reason to expect better breathing in people with COPD.

![Five picks per rule in a separate library. Keeping related drugs out of training left ParticleGAN with zero and chemistry with three.](../../../docs/library-growth.svg)

## Which signals were real enough to check again?

We trained on one compound collection and predicted readings in a [different one](../airway/README.md). We had seen examples in earlier work. We withheld the entire second collection and all its chemical relatives from this fit. Both collections used the **same airway donor**. A higher growth signal means more light in the reporter assay. It cannot establish repair of smoking damage.

| Picked by the chemistry model | 5 µM | 0.5 µM | Fresh material, dose series |
|---|---:|---:|---|
| 5-Nitroisatin | −0.27 | +0.11 | Unknown |
| **Apigenin** | **+3.23** | +0.31 | Higher growth |
| **Genistein** | **+2.14** | +0.67 | Higher growth |
| **Resveratrol** | **+3.39** | +1.08 | Higher growth |
| Daidzein | +1.72 | +0.21 | Unknown |

The cutoff was above +1.96 in the four-day screen. A separate dose series with repurchased material and three donors supported all three positive results. A second readout using ATP in unmodified cells also rose. See [the growth plots](https://pmc-oa-opendata.s3.amazonaws.com/PMC12045047.1/joces-138-263487-g2.jpg), [the extra readout on page 2](https://pmc-oa-opendata.s3.amazonaws.com/PMC12045047.1/joces-138-263487-s1.pdf) and our [identity notes](library/later.csv). A higher response somewhere in the series does not mean the original threshold repeated at every amount. Follow-up was selective.

**Exposure is the next problem.** These studies measure different forms in blood. None establishes the sustained active concentration in airway tissue.

* **Apigenin.** The mean peak after parsley was about 0.127 µM in [11 healthy participants](https://pubmed.ncbi.nlm.nih.gov/16407641/). That food study cannot establish what a different formulation could deliver.
* **Genistein.** The [unconjugated peaks](https://pubmed.ncbi.nlm.nih.gov/14652284/) were 0.066 to 0.17 µM. Total genistein included conjugated material. Neither measure gives us the unbound level in the airway.
* **Resveratrol.** Even the highest group in a [single oral dose study](https://pubmed.ncbi.nlm.nih.gov/17548692/) had a mean peak of 2.4 µM. A separate four-week [randomized trial in 21 people with COPD](https://pubmed.ncbi.nlm.nih.gov/31996311/) reported a loss of lean mass in the resveratrol group (−1.79 kg versus +0.37 with placebo). This small study raises a concern about pursuing that route.

## What a growth screen can miss

Only **three of 113** compounds cleared the growth cutoff at both levels. They were AG-1296, tyrphostin AG 1295 and PD-98059. All repeated in the fresh series. The first two belong to the same family. We have no corresponding clinical or airway function result for these three here.

**Quercetin missed at both levels** (+0.27 and +0.35), yet a [separate six-donor COPD study](../basal/function/README.md) reported better barrier resistance at 1 µM. We’d include it as a functional comparison when testing [luteolin](AREA.md). Kenpaullone also missed at 5 µM and passed at 0.5 µM. The [source study](https://doi.org/10.1242/jcs.263487) reported colony and cluster changes at different levels. We would keep function, cell counts and tissue structure separate.

## What did ParticleGAN contribute?

**It kept the best starting rule in both main comparisons.** All 80 fits completed with [ParticleGAN 0.19.0](https://github.com/HyperGAN/ParticleGAN/releases/tag/v0.19.0), Unified v21. In the two main runs neither seed produced a better rule on the training data. Changing the examples mattered more than generating new mixtures.

| Five picks per rule | Without relatives | With relatives |
|---|---:|---:|
| ParticleGAN with all inputs | 0 | 2 |
| Same search without CellGemma | 0 | 2 |
| Same search without chemical features | 0 | 0 |
| Same search without generated cell states | 0 | 2 |
| Starting rule, fresh proposals or local proposals | 0 | 2 |
| CellGemma with measured cells and ridge regression | 1 | 1 |
| Chemical structure, Morgan ridge | 3 | 2 |
| Chemical structure, MACCS ridge | 2 | 2 |

* **Remove relatives.** This left 699 training compounds and six positive examples. The best starting rule used the three closest structures. ParticleGAN picked apicidin, CTPB, ZM 336372, CI-994 and daidzein. None passed. A single rule using a weighted comparison with the training set (Morgan ridge) picked the three above from two chemical families. It ordered 83% of positive versus negative pairs correctly across families, versus 53% for the selected model. The 95% range for the difference in hits, model minus Morgan ridge, was −5 to 0. This is a comparison among many rules after seeing the results.
* **Allow relatives.** With 913 examples, nine were positive. Both seeds kept MACCS ridge. The two hits, apigenin and genistein, are in one family. The other picks were quercetin, LY 294002 and daidzein. The gain versus excluding relatives was two in five, with a range of 0 to 3 in 10,000 paired family resamples. Replacing the training donor with the other donor or averaging them gave the same hit counts in each setting.
* **More data.** With a quarter, half and all training families, ParticleGAN found 0, 0 and 0 without relatives and 0, 1 and 2 with them. Removing the four previously noted compounds from the test leaves the main counts unchanged. The shuffled-label check even found one of five without relatives. We do not have a reliable edge.
* **Denominator.** Nine of 113 drugs in 72 families passed at 5 µM. Random choices would average 0.40 passes in five. No compound crossed the low-growth threshold at 5 µM. Two did at 0.5 µM. We audited [159 original entries](library/registry.csv) and removed two additional overlaps with training, DL-Thiorphan and gabexate. Missing follow-up stays unknown.

<details><summary>Verify the comparison</summary>

[Plan](LIBRARY_PLAN.md) · [Frozen choices](https://github.com/difflabai/copd-perturb-gan/blob/916e697c1f1c313dae238caa885794ce3151bd67/research/treatment/current_v17/library/lock.json) · [All observations](library/observations.csv) · [Five picks per comparison](library/graded.csv.gz) · [Training](library/training.csv) · [Score table](library/results.csv.gz) · [Effect of relatives](library/relatives.csv)

The model combined 16 predictions from two chemical representations and four CellGemma contexts. We reused 3,388 exact inputs and ran 720 new ones for 4,108 in total. We checked blanks, examples and the common prefixes before using saved vectors. From this directory, set LUNG, BONE and NEURON to the three absolute checkout paths as in [the common comparison](THREE.md). Set GEMMA to the local snapshot in [the context check](CONTEXT.md).

```sh
export PYTHONPATH=..:../trial_effects
python library_base.py --check
python library_net.py "$GEMMA" --check
python library_fit.py --check
python library_eval.py --check
python library_chart.py --check
python -m unittest test_library_fit test_library_chart
```

Use --cache with a private working directory for CellGemma inference. Use --refit for retraining in library_fit.py. The standard checks use the locked choices and vectors.

</details>
