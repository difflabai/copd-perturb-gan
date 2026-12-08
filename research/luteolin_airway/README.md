# Does luteolin help a wounded bronchial cell sheet close?

**Drop 50 µM luteolin as a candidate exposure for speeding airway wound closure.** In a human bronchial cell line, about 92% of the original scratch remained open at six hours with 50 µM luteolin, versus 62% in control. At 24 hours the respective figures were 63% and 0%. ParticleGAN detected the slower closure in the released micrographs, but the simple texture threshold measured the treated fields more accurately. The earlier colony and bronchosphere findings at 1 and 5 µM remain open questions for functional testing. [Study and full figures](https://doi.org/10.3390/ijms252211999) · [Earlier growth screen](../basal_growth/README.md)

![Comparison of ParticleGAN contours with manual wound edges on luteolin-treated fields, and the published and image-derived trajectories.](closure.png)

## How much of the wound remained?

Each series is normalized to its own initial wound area. The published figures are approximate means read from the plotted markers in Figure 2B. Figure 2D shows one example per condition and time. One reader placed the two edges at eight equally spaced heights on each displayed image. Values above 100% mean that the open area measured on the follow-up image exceeded its initial estimate. The paper describes the control as medium without flavonoids. Solvent matching for the scratch assay is unspecified. The archived code labels this control `vehicle`. [Source methods and Figure 2](https://www.mdpi.com/1422-0067/25/22/11999) · [Marker coordinates](published_markers.csv) · [Traced edges](manual_edges.csv)

| Source and condition | 3 hours | 6 hours | 24 hours |
| --- | ---: | ---: | ---: |
| Published control, three replicates | 81% | 62% | 0% |
| Published 10 µM | 91% | 78% | 9% |
| Published 30 µM | 95% | 87% | 59% |
| Published 50 µM | 101% | 92% | 63% |
| Manual trace, displayed control | 77% | 64% | 0% |
| Manual trace, displayed 50 µM | 108% | 105% | 93% |
| ParticleGAN, displayed control | 95% | 64% | 0% |
| ParticleGAN, displayed 50 µM | 153% | 142% | 137% |
| Texture threshold, displayed 50 µM | 131% | 124% | 118% |

At six hours the frozen treatment criterion required at least ten percentage points less area remaining with luteolin. Instead, 50 µM left about **30 points more** in the group data and **41 points more** by manual tracing. The 24-hour treated example also retained more open area than the study mean. Example images may contribute to the group results. The figure does not supply the individual replicate areas, and all assays used the same cell line. [Decision rule](PROTOCOL.md) · [Manual measurements](manual_areas.csv)

## What did inference add?

We fit new ParticleGAN models of open and covered texture on two control images, using 144 nonoverlapping sample locations per class. Each model received four texture features. Training and scaling excluded all luteolin pixels. We inferred wound edges on the treated images, then froze the masks and weights before tracing the images or digitizing the group means. The published conclusion and part of the plotted ordering were already visible during setup. This was a retrospective, treatment-held-out image test with an unblinded manual reader. [Frozen protocol](https://github.com/difflabai/copd-perturb-gan/commit/31ce8fb) · [Frozen predictions and weights](https://github.com/difflabai/copd-perturb-gan/commit/ddb07d78799d92dd5f6e44da95149fa6be12f66f)

| Mean absolute error on the three treated follow-ups | Against manual trace on the same images | Against published group means |
| --- | ---: | ---: |
| Simple texture threshold | 22.5 percentage points | 39.2 points |
| ParticleGAN at 3,000 updates | 42.2 points | 58.9 points |
| Logistic regression | 50.7 points | 67.4 points |

Part of the error came from the initial treated image. ParticleGAN measured a mean opening **237 pixels** wide, the threshold measured **274**, and the manual trace measured **375**. At six hours these widths were 337, 340 and 393 pixels. Dividing by the underestimated starting width amplified the follow-up errors. Removing the bottom 20 pixels, where a fragment of the printed annotation was visible, changed the model's treated follow-up estimates by at most 2.7 percentage points. The model missed the required two-point improvement over the better baseline. Retain manual edge measurements for this assay. [Full areas](areas.csv) · [Model edges](boundaries.csv) · [Scores and crop sensitivity](scores.csv)

We used ParticleGAN 0.16.2 and the shared ALZ Unified v17 specification. The two ALZ settings, two seeds (22 and 251) and two texture classes gave eight fits. At each seed the two settings produced identical archived arrays. Mean absolute errors against the manual traces were 44.3, 45.9 and 42.2 points at 750, 1,500 and 3,000 updates. New draws from the final fitted generators reproduced all final area estimates. The image rows, samples and fits add no biological replicates. [ALZ formulation used here](../replication_priorities/inputs/formulation.json) · [Release](https://pypi.org/project/particlegan/0.16.2/)

## What would change the treatment decision?

In intact monolayers from the same cell line, electrical resistance at 72 hours reached about 2.0 times baseline at 50 µM, versus 1.1 in control. Basal chloride current was about 15 versus 8 µA/cm². Trypan-blue viability at 24 hours was about 95% of control. These measurements address different functions from movement into an open wound. In a separate Calu-3 bronchial-cell experiment, luteolin acutely inhibited calcium-activated chloride current with an IC₅₀ of 27.9 µM. Neither experiment measured mucus movement or repair in a person with COPD. [Hoser et al., Figures 1–4](https://doi.org/10.3390/ijms252211999) · [Kim et al., Figure 5](https://doi.org/10.4196/kjpp.2020.24.4.329)

The original primary-cell study observed increased colony formation at 1 µM and bronchosphere size at 5 µM. The scratch study's lowest tested concentration was 10 µM. The decision-changing measurement would be whether 1 or 5 µM improves closure in smoking-related COPD donor cells while preserving viability and mucus transport, at a measured parent-drug exposure attainable in the airway. Two human oral studies measured metabolites in blood. One found only conjugated luteolin after artichoke extract, and one detected unconjugated luteolin and a monoglucuronide three hours after 50 mg of pure luteolin. These studies leave active human airway exposure unresolved. The available evidence supports a low-concentration laboratory question. It provides no patient-level evidence of improved breathing, activity or lung function. [Primary basal-cell study](https://pmc.ncbi.nlm.nih.gov/articles/PMC12045047/) · [Wittemer et al.](https://pubmed.ncbi.nlm.nih.gov/15693705/) · [Shimoi et al.](https://doi.org/10.1016/S0014-5793(98)01304-0)

## Reproduce the fits and scores

From the repository root in a Python 3.11 environment, run the commands below. The fitter checks the PyPI release and compares every refitted array to the archives. Prediction regenerates archived and fresh draws and compares all resulting edges and areas. Scoring checks the frozen areas against summed row widths and replays the manual and published comparisons. The source loader verifies the decoded publisher pixels to accommodate lossless PNG re-encoding.

```sh
python -m pip install -r research/luteolin_airway/requirements.txt
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B research/luteolin_airway/fit_images.py /tmp/luteolin-airway --jobs 4
python -B research/luteolin_airway/predict.py /tmp/luteolin-airway
python -B research/luteolin_airway/score.py /tmp/luteolin-airway --plot /tmp/closure.png
```

Micrograph crops are adapted from Hoser, Weglinska, Samsel, Maliszewska-Olejniczak, Bednarczyk and Zajac (2024), Figure 2D. We cropped the fields and added model edges and manual points. [Original](https://doi.org/10.3390/ijms252211999) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
