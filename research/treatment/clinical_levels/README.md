# What is still missing for COPD?

**Earlier report.** See the [comparison at the same drug levels](../common_levels/README.md).

**We could compare nine more drugs. None changed gene activity enough at both levels.** That brings us to 166 of 529 medicines, all of which fell short. We still lack enough evidence for 363.

[Look up a medicine](https://difflabai.github.io/copd-perturb-gan/#medicines) · [Every result](current.csv) · [New comparisons](updates.csv) · [Study sources](sources.csv)

**Mirdametinib** looked promising at two high levels in the early test. The lowest gene test was 0.04 µM, more than ten times the upper estimate of free drug in blood from [the clinical record](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=4c41bf90-5fa7-4935-a95c-e047ea6bbf8e). We cannot judge the lower range. That is a different question from the poor growth seen at the original level.

## What would help most?

| Why we can’t judge a medicine | Count |
| --- | ---: |
| The lowest gene test was above every blood estimate | 215 |
| Only one reading was in range | 50 |
| The two readings were too close together | 1 |
| The blood estimates leave us unsure which readings count | 3 |
| No usable blood estimate | 94 |
| **Still open** | **363** |

Each medicine appears once. Open the [lookup](https://difflabai.github.io/copd-perturb-gan/#medicines) and choose a reason under **What’s missing?** The separate **Growth data for follow-up** filter finds 41 medicines where a new gene comparison could use growth measurements already on file. This describes which experiments could answer a question, without predicting which would succeed.

Check whether the gene change is present at lower exposure and whether airway cells can clear mucus without losing function. Compare donors with similar smoking histories. A gene reading alone cannot tell us if breathing improves.

## What changed?

We matched human blood records to 12 medicines. The [study table](sources.csv) lists the active ingredient, route, population or product, units and binding source. We could place two gene readings in range for 9. Every one fell short under every included formulation and study estimate. Widening each range to half its low end and twice its high end left the nine failures unchanged. At the higher extreme, topotecan could be compared and still fell short. We kept it open. The frozen ParticleGAN 0.18.1 comparison gave the same answers. No model supplied a missing reading.

For the 94 medicines still missing a blood estimate, the [earlier review](../bounds/README.md) tested every possible peak. No available pair would pass both checks. More blood data can settle some comparisons, but a positive result would require other measurements.

## Reproduce the review

The [analysis plan](PLAN.md) and [pinned inputs](https://github.com/difflabai/copd-perturb-gan/commit/f777509978b3d17d664453449bc609d3e1114a90) come before the calculation. The underlying measurements were public and already inspected. This is a retrospective review. The estimates do not describe a treatment schedule or prove safety.

Run these checks from this folder with Python 3.11 and Pandoc for the last two commands.

```sh
python3 -B review.py --check
python3 -B test_review.py
python3 -B ../../build.py --check
python3 -B ../../test_charts.py
```

The optional `--chemistry` flag on `review.py` checks each full InChIKey and parent mass with RDKit. Add `--archive /path/to/growth.csv.gz` to check the exact extract from the [original growth data](../bounds/REPLAY.md). [Ranges](ranges.csv) lists each selected pair by source ID. Active rows are the published study intervals. Inactive rows widen them for sensitivity. [New growth checks](opportunities.csv) extend the [previous plans](../bounds/opportunities.csv) for newly fixed peaks only. A header alone means no additional fixed peak required a plan.

[Older report](../bounds/README.md) · [Other cell types](../paired_cells/README.md) · [Lower-level predictions](../levels/README.md)
