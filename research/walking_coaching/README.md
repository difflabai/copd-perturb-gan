# Can a six-month walking assessment guide follow-up in COPD?

In a year-long Belgian coaching trial, 42 people had gained at least 1,000 weekday steps/day at six months. Only 15 were documented to maintain a gain of that size at twelve months. Another 22 had a smaller gain, returned near baseline or declined. Five lacked a twelve-month measurement. These counts come from the linked bands in the authors’ Figure 3. [Blondeel et al., trial and figure](https://pmc.ncbi.nlm.nih.gov/articles/PMC12700254/#fig3)

## Starting coaching and increasing its intensity

| Randomized comparison | Daily activity and other outcomes |
| --- | --- |
| Step counter, app and weekly goals versus usual care for 12 weeks, 343 randomized | The estimated difference was +1,469 steps/day (abstract 95% CI +971 to +1,965). Among 140 people measured in each arm, 51 receiving coaching and 16 receiving usual care gained at least 1,000 steps/day. The researchers recorded 11 musculoskeletal events with coaching and two with usual care. [Demeyer et al.](https://pubmed.ncbi.nlm.nih.gov/28137918/) |
| Add coaching three months into pulmonary rehabilitation versus continue usual care, 73 participants | At nine months after randomization, the estimated difference was +1,431 steps/day (SE 555). The trial found no clear additional benefit in exercise tolerance, breathlessness or quality of life. [STEP trial](https://pubmed.ncbi.nlm.nih.gov/37814266/) |
| Dynamic goals, app feedback and coach contact versus a tracker, a fixed goal and limited contact, 150 randomized | Full minus light coaching averaged +172 steps/day at six months (SE 367) and −43 at twelve months (SE 372). Mean contact time was 79 versus 42 minutes over the year. At least one respiratory adverse event occurred in 61% versus 56%. [Blondeel et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC12700254/) |

These trials support testing access to walking coaching where usual care offers little activity feedback. The year-long comparison gives little reason to increase coaching intensity for everyone already receiving a tracker and a goal. The programs, settings and follow-up periods differed, and the trials share investigators. Renewed support triggered by observed decline still needs a randomized evaluation.

## Who subsequently lost daily steps?

The Belgian trial recruited patients over 40 with spirometry-confirmed COPD and at least ten pack-years of smoking. It excluded recent moderate or severe exacerbations, current multidisciplinary pulmonary rehabilitation and musculoskeletal limitations preventing more activity. The outcome came from a separate activity monitor. Each change was relative to the participant's own baseline. The figure does not identify individual cessation histories or outcomes in people unable to use the smartphone.

| Six-month status | People | Twelve-month decline ≥1,000 steps/day among measured | Unknown twelve-month status | Possible decline rate including unknowns |
| --- | ---: | ---: | ---: | ---: |
| Gained ≥1,000 steps/day | 42 | 4/37 (11%) | 5 | 10–21% |
| Changed by less than 1,000 steps/day in either direction | 62 | 16/57 (28%) | 5 | 26–34% |
| Lost ≥1,000 steps/day | 29 | 16/27 (59%) | 2 | 55–62% |
| Missing six-month change | 16 | 3/7 (43%) | 9 | 19–75% |

The final column assigns all unknown outcomes first to no decline, then to decline. It describes missing-data uncertainty, separate from sampling uncertainty. Of 36 documented twelve-month declines among people with both assessments, 20 arose in people who had been stable or improved at six months. A service that recontacts only people with an earlier decline would miss these 20. Direct follow-up could also recover missing activity measurements. Whether acting earlier changes the outcome remains open. [Transition counts](transitions.json)

## Forecast accuracy and follow-up workload

Each arm was forecast using only the other arm for training. The model knew the six-month category. Everyone with measurements at both visits appears in the test set once. Lower Brier error means more accurate probability forecasts.

| Forecast | Brier error | Flagged for review out of 121 | Twelve-month declines flagged out of 36 |
| --- | ---: | ---: | ---: |
| Overall training frequency | 0.209 | 58 | 17 |
| Training frequency by six-month category | 0.180 | 27 | 16 |
| Flag everyone with a six-month decline (probability 0 or 1) | 0.256 | 27 | 16 |
| Primary ALZ ParticleGAN | 0.188 | 27 | 16 |
| Challenger ALZ ParticleGAN | 0.190 | 27 | 16 |

The primary model flagged six of 17 observed declines in full coaching and ten of 19 in light coaching. The simple category frequencies gave the most accurate probabilities. Both models and the category-based rule selected exactly the people who had already declined. Including unknown twelve-month outcomes for people measured at six months puts the primary model's possible sensitivity between 35% and 47%. The result falls short of the prespecified threshold for advancing model-guided follow-up.

The two Belgian arms shared sites and eligibility. The 30% cutoff and the requirement to find 80% of declines in each arm were specified for this experiment. The small groups and shared study limit how confidently the forecasts can transfer to other services. [Protocol](PROTOCOL.md) · [Held-arm forecasts, selection counts and missing-outcome bounds](results.json)

## How the figure was read

Figure 1 reports 77 randomized to full coaching and 73 to light coaching. The authors excluded one full-coaching baseline outlier. Figure 3 has 76 and 73 people at the six-month columns. Ribbon widths in the publisher image correspond to about 19 vertical pixels per participant. The extraction measures separated ribbons at recorded coordinates and resolves four overlapping ribbons from their endpoint totals. Repeating the extraction at three pixel thresholds gives identical counts. Both arms reproduce the authors' twelve-month responder counts (12 and 14) and decline counts (18 and 21). [Original figure](https://pmc-oa-opendata.s3.amazonaws.com/PMC12700254.1/rccm.202501-0170OCf3.jpg) · [Extraction code](source.py)

Three discrepancies matter. The linked six-month categories imply 20/64 full-coaching and 22/69 light-coaching responders (31% and 32%), and the discussion gives 32% and 31%, respectively. Figure 1 reports 66 and 65 usable full-coaching activity measurements at six and twelve months, while Figure 3 shows 64 and 63 changes with a measured baseline. One light-coaching participant has a stable six-month node with no visible outgoing band. We retain that person's twelve-month outcome as unknown. Among the 149 pictured participants, 121 have both change categories. The margins and ribbon paths support an aggregate reconstruction, with no access to individual records for verification. [Trial figures and results](https://pmc.ncbi.nlm.nih.gov/articles/PMC12700254/)

## Reproduction

From this directory, install the shared ALZ training environment and Pillow. The source command downloads the publisher image and checks its digest. It also accepts a local image with `--figure`. The eight fits check the latest PyPI release, installed Python sources and ALZ formulation digest before training. Each uses 3,000 updates and 4,096 draws per six-month category. The two seeds are averaged within each model setting. Running without `--write` checks the stored outputs.

```sh
python -m pip install -r ../replication_priorities/risk_readout/requirements.txt Pillow==13.0.0
python -B source.py
for held in full light; do
  for variant in primary challenger; do
    for seed in 22 251; do
      python -B fit.py "$held" "$variant" "$seed"
    done
  done
done
python -B evaluate.py
```
