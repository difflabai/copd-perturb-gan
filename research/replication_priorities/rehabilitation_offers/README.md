# Can baseline walking distance select who benefits from added respiratory training?

The primary ParticleGAN predicted less than one additional 30 m walking response per 100 offers in either baseline group. At a ten-point minimum it **would offer extra inspiratory training to nobody**. In the independent trial, **15/17** men assigned inspiratory plus endurance training versus **10/18** assigned endurance alone had a documented gain of at least 30 m after eight weeks. Offering the add-on to everyone therefore had an estimated 22.7 more net success equivalents per 100 than the model policy (95% interval −7.4 to +46.1). Across all possible outcomes for the three absent participants, its sample advantage ranged from 11.6 to 28.6 per 100. Sampling uncertainty is wider. [Target trial](https://doi.org/10.1371/journal.pone.0257595) · [Arm counts](target_cells.csv) · [Paired policy contrasts](policy_values.csv)

In the 51-person source trial, 24/25 receiving additional active-cycle breathing and 16/26 on whole-body breathing alone gained 30 m. The groups started with a pooled walking median of 310.5 m, compared with 453 m among 32 recorded target participants. The enrichment-corrected model put target-transfer probabilities near 97% for both arms in both groups, largely erasing the observed source contrast. Simple source group rates would have offered the add-on to all 32 with a recorded baseline. Two target participants withdrew with exacerbations and one for personal reasons. The source and target used different breathing interventions. Neither supports a decision by smoking exposure or cessation history. [Source trial](https://doi.org/10.1371/journal.pone.0349597) · [Source counts](source_cells.csv) · [Forecasts](forecasts.csv)

The small pilot's responder result merits a comparison with the larger blinded trial. Among 219 randomized COPD patients with inspiratory weakness, adjunctive inspiratory training versus sham during rehabilitation produced a **0.3 m difference** in mean walking improvement (95% CI −13 to +14). Inspiratory strength and cycle endurance improved more with training. These outcomes and the pilot's thresholded walking response answer different questions. Neither trial supports assigning the add-on by baseline walking rank. [Charususin randomized trial](https://pubmed.ncbi.nlm.nih.gov/29914940/)

## What happened when the frozen rules selected treatment?

| Offer rule | Offers | Added documented successes per 100 | Net difference per 100 (95% interval) |
| --- | ---: | ---: | ---: |
| standard for all | 0/35 | +0.0 | +0.0 (+0.0 to +0.0) |
| add-on for all | 35/35 | +32.7 | +22.7 (-7.4 to +46.1) |
| lower group only | 16/35 | +19.3 | +14.7 (-16.4 to +41.5) |
| source group rates | 32/35 | +32.7 | +23.5 (-6.5 to +47.0) |
| ParticleGAN primary | 0/35 | +0.0 | +0.0 (+0.0 to +0.0) |
| ParticleGAN challenger | 0/35 | +0.0 | +0.0 (+0.0 to +0.0) |

The table compares each proposed offer with standard rehabilitation for everyone. We subtract one success equivalent per ten offers as an illustrative burden. The estimate uses the original randomization and includes all target participants. We counted missing functional assessments as lacking documented success and also varied their possible clinical outcomes. The sensitivity table includes thresholds of 0, 5, 10 and 20 extra successes per 100 offers, uncertainty from sampling, and a separate check allowing missing outcomes and baseline groups to vary. Stratum-standardized estimates assess sensitivity to severity imbalance in the observed-marker population. The trials randomized programmes directly. Policy performance is an estimate from that randomization. [Original analysis plan](https://github.com/difflabai/copd-perturb-gan/blob/01ec8768aeeea11e4cd643ac48ba8f2b08b11548/research/replication_priorities/rehabilitation_offers/PROTOCOL.md) · [Frozen source predictions](https://github.com/difflabai/copd-perturb-gan/blob/8bc3ad49eb6506ede46a286da3830b4b40b92fc2/research/replication_priorities/rehabilitation_offers/forecasts.csv) · [Policy values](policy_values.csv) · [Sparse-cell interval method](PROTOCOL.md)

## Did people with poorer baseline function actually benefit more?

In an exploratory interaction check, the add-on changed documented success by +17.5 percentage points in the lower group and +44.4 in the higher group. The lower-minus-higher difference was **−27.0 points** (approximate 95% interval −74.9 to +30.1). The corresponding source-trial interaction was +33.3 points. The difference changed to +2.0 points using the original 310.5 m cutoff. Only five target participants fell at or below that cutoff, and three randomized participants lacked baseline walking data. Both directions of effect modification remain plausible in the external trial. These intervals combine independent severity-group risk-difference intervals and condition on the measured baseline classification. [Interaction and missing-outcome checks](interaction.csv) · [Interval method](https://www.sciencedirect.com/science/article/pii/S0167947308004623)

## What practical service did a separate randomized trial support?

When access to centre-based pulmonary rehabilitation is the obstacle, HomeBase tested an alternative in 166 people with stable COPD. One physiotherapist home visit and seven weekly calls met the short-term walking noninferiority criterion versus an eight-week centre programme. Mean improvement favoured home delivery by 18.6 m (95% CI −3.3 to +40.7). Programme completion was 91% versus 49%. Walking outcomes at 12 months could not exclude inferiority of home delivery. These were randomized delivery models for rehabilitation, whereas the smaller study tested an extra component during training. [HomeBase randomized trial](https://pubmed.ncbi.nlm.nih.gov/27672116/)

Over the 12 months after programme completion, home delivery averaged **A$4,497 less in health-system costs** (difference CI −A$12,250 to +A$3,257) with an estimated 0.025 more QALYs (−0.038 to +0.086). At these point estimates, up to A$4,497 in added local cost per participant would remove the expected budget saving. At an illustrative A$50,000 per QALY, the combined cost and health margin is A$5,747. The authors reported 78% probability of cost-effectiveness at zero willingness to pay and 63% of estimates both cheaper and more effective. The trial supports a home option when centre attendance is difficult. Local savings and durable walking gains remain uncertain. [Prospective economic evaluation](https://pubmed.ncbi.nlm.nih.gov/31418515/)

The budget calculation uses the reported incremental QALYs multiplied by a stated value, less the incremental service costs. It uses the study currency and horizon. The monetary estimates apply to the service that measured costs. The ten-point offer threshold in the functional-outcome analysis is hypothetical. [Published costing inputs](service_inputs.csv) · [Cost scenarios](service_budget.csv)

## Reproduction

Use the shared ParticleGAN environment plus pandas, openpyxl and SciPy. The source command fetches the original file if the supplied path is absent. The target reader can download its workbook or accept a local file with `--source`. Both check file digests. Output comparisons run without replacing committed results. [Training environment](../risk_readout/README.md) · [ALZ formulation](../inputs/formulation.json)

```sh
root=research/replication_priorities
study="$root/rehabilitation_offers"
python3 -B "$study/development.py" "/tmp/acbt-walking.xlsx"
for setting in primary challenger; do
  for seed in 22 251; do
    python3 -B "$root/participant_decisions/train_profiles.py" "$setting" "$seed" --data-dir "$study" --check-pypi || exit 1
  done
done
python3 -B "$study/forecast.py"
python3 -B "$study/target.py"
python3 -B "$study/evaluate.py"
python3 -B "$study/interaction.py"
python3 -B "$study/budget.py"
```
