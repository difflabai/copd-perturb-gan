# Breathlessness and walking endurance after COPD rehabilitation

Three of 13 people whose treadmill endurance improved by at least 34% still fell short of a one-point reduction in breathlessness. Five of six who missed the endurance threshold nevertheless reported that much relief. Measuring both gives a different picture for eight of the 19 people with COPD who completed this exercise trial. The shorter studies below address a separate decision a patient faces during a difficult walk. [Participant-level plots in Supplementary Figure 3](https://lirias.kuleuven.be/retrieve/cfe43520-f604-4524-8a47-f4b2aae24c4b#page=66)

## What changed after training

Participants did five weeks of supervised treadmill training, three sessions per week. The intervention used a standing fan at a participant-selected speed, averaging 3.73 m/s. Everyone took the before and after tests without a fan. Endurance was time to symptom limitation at a fixed workload. Participants rated breathlessness at the same exercise time at both visits. The study randomized 30 people with chronic lung disease and analyzed 23 completers. The table covers the 19 with COPD (GOLD stages 1–4). Their mean smoking histories were 60 and 45.5 pack-years in the fan and training-alone groups. Outcomes by current smoking or cessation status were unavailable. The trial reports no adverse events during training and identifies exacerbation or withdrawal among reasons for incomplete follow-up. [Trial methods and supplement](https://lirias.kuleuven.be/retrieve/cfe43520-f604-4524-8a47-f4b2aae24c4b)

| Five-week training group | Both thresholds | Endurance alone | Breathlessness relief alone | Neither |
| --- | ---: | ---: | ---: | ---: |
| Fan to face (12) | 6 | 2 | 4 | 0 |
| Training alone (7) | 4 | 1 | 1 | 1 |

The difference in the proportion reaching both thresholds was −7.1 percentage points for adding the fan (95% score interval −43.7 to +33.3). The authors reported lower breathlessness during training sessions with airflow. The trial leaves the size and direction of any added benefit after training uncertain. Use of this exploratory completer subgroup, the small sample, different effort tolerance and the lack of participant blinding limit interpretation. [Trial](https://pubmed.ncbi.nlm.nih.gov/41232940/) · [Authors’ clarification](https://doi.org/10.1183/13993003.00206-2026)

Using the alternative 101-second endurance threshold, six fan participants and three controls met both criteria when bars contacting the plotted threshold counted. With contact excluded, five and three met both. The image resolution leaves two fan bars and one control bar at the edge of the dashed line. The 34% analysis uses printed percentage labels and pairs the separately sorted symptom bars by the published ID. Its fan-arm count of 8/12 over the relative endurance threshold differs from the 81% in the manuscript text for the same 12 participants. We retain the linked figure readings. [Figure with labels](https://lirias.kuleuven.be/retrieve/cfe43520-f604-4524-8a47-f4b2aae24c4b#page=66) · [Reconstructed rows](sources)

## What the model added

ParticleGAN learned symptom relief conditional on endurance response in one arm and predicted the other arm. The training and evaluation groups share a center and protocol. With only two or four training participants in the smaller endurance categories, estimates vary substantially. When trained on the seven controls the primary model predicted 67.2% relief in both endurance categories. Among the 12 fan participants, 4/4 below and 6/8 above the threshold reported relief. When trained on the fan group, the primary model predicted 100% and 90.8%, compared with 1/2 and 4/5 in the controls. An overall training-arm rate gave the lowest held-person error. These data support asking about symptoms directly after rehabilitation. A decision to provide additional support on this basis would need prospective testing. [Forecasts and scores](results.json)

| Prediction of breathlessness relief | Brier error across 19 held-out people (lower is better) |
| --- | ---: |
| Overall training-arm frequency | 0.177 |
| ParticleGAN primary | 0.202 |
| ParticleGAN challenger | 0.211 |
| Training-arm frequency by endurance response | 0.228 |
| Endurance response as a substitute for relief | 0.421 |

## Relief while using a fan

In Long and colleagues’ randomized crossover pilot, 14 people with COPD did six-minute walks with and without a handheld fan. Six were current smokers and eight were former smokers. With the fan, the median within-person difference in the increase in breathlessness was −1 point on a 0–10 scale (IQR −2 to −0.5) and the distance difference was +21.25 m. Among 13 who returned, the median symptom difference was again −1 (IQR −1 to 0) and the distance difference was +28 m. The published tables give group summaries for each visit. The proportion of the same people obtaining meaningful relief on both days remains unknown. [Long trial, tables 1–3](https://pmc.ncbi.nlm.nih.gov/articles/PMC8573226/)

In another randomized crossover study, 27 participants with COPD and five with interstitial lung disease each walked at the same workload with air directed to the face, air directed to the leg and no fan. Ten of 32 reported at least one Borg unit less breathlessness with facial airflow than with no fan. Five of 32 reached that threshold for face versus leg. In COPD alone, face versus no fan reduced average breathlessness by 0.6 units (95% CI 0.07 to 1.04), and the face versus leg comparison was inconclusive. [Aucoin acute exercise trial](https://doi.org/10.1183/23120541.01636-2025)

A six-week trial in severe COPD found lower self-rated breathlessness with daily handheld fan use plus standard care than with standard care alone (30 and 29 assessed). The published abstract omits the absolute difference, which limits interpretation of its clinical size. The article reports 15 minutes daily while the registry describes 10 minutes. Together, these studies support testing relief during a repeatable activity the person cares about and measuring it again on another day. They leave open whether facial airflow produces sustained gains in everyday activity or lung function. [Şimşekli and Öztürk trial](https://doi.org/10.1016/j.ijnurstu.2026.105546) · [Trial registration](https://clinicaltrials.gov/study/NCT06857422)

## Reproduction

Use the current ParticleGAN environment specified in the shared requirements, Pillow and Poppler’s `pdfimages`. From this directory, verify the archived outcomes with the commands below. Extraction checks the manuscript and JPEG hashes. Each fit checks the installed Python sources against the latest PyPI wheel and checks the shared ALZ formulation hash. Both settings use 3,000 updates, both seeds and 4,096 final draws per condition. Replay verifies final generator, critic and prior state. The protocol records that the figure was available during design. [Protocol](protocol.md) · [Formulation](../replication_priorities/inputs/formulation.json) · [Pinned model dependencies](../replication_priorities/risk_readout/requirements.txt)

```sh
curl -fL https://lirias.kuleuven.be/retrieve/cfe43520-f604-4524-8a47-f4b2aae24c4b -o /tmp/aucoin-training.pdf
python extract.py /tmp/aucoin-training.pdf
for arm in face no_fan; do
  for variant in primary challenger; do
    for seed in 22 251; do
      python fit.py "$arm" "$variant" "$seed" || exit 1
    done
  done
done
python evaluate.py
```
