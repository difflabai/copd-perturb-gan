# Can we compare COPD drugs tested separately?

**Keep the side-by-side tests.** Separate readings got the order right 59% of the time when both drugs fit our blood estimates and growth checks. With just 39 drugs, that could be luck.

![Separate readings got 57% right at the high level, 58% at lower levels and 59% within blood estimates and growth checks. Chance averages 50%.](../../../docs/plate-references.svg)

Keep the missing lung cell readings on the list. The order of two gene scores can’t tell us whether either drug helps people breathe or stay active.

## How do we know?

We hid a test where two drugs were measured together on a lab plate. Using a separate plate for each medicine, we guessed which drug moved gene activity further in the desired direction in lung cancer cells. Then we checked the hidden result. Even the higher score can miss both treatment requirements.

| Separate readings | Drugs | Distinct pairs | Hidden plates | Correct | 95% range |
|---|---:|---:|---:|---:|---:|
| High level | 425 | 13,280 | 98 | 57.4% | 54–61% |
| Lower levels | 218 | 2,732 | 61 | 58.2% | 55–62% |
| Within blood estimates | 111 | 454 | 46 | 57.4% | 48–66% |
| Blood and growth checks | 39 | 107 | 19 | 58.9% | 42–77% |

Each drug gets the same weight. Ranges show how the result varies when we give different amounts of weight to whole chemical families. The high level was 10 µM. A pair can appear at several levels and in several rows. The last two rows require that both lab concentrations fit our estimates of the available drug in blood. The last row also requires [growth of at least 80%](../individual_wells/tables.py) in nearby tests. The groups differ, so a lower percentage cannot tell us what changing the dose alone would do.

**How many gaps could this cover?** We found 382 pairs we could try to compare this way, involving just 47 medicines. Counting every pair as fresh evidence would make us look much more certain than we are. We left these pairs unscored. Even a correct order can’t supply a missing concentration, prove safety or tell us whether either treatment works.

## Did the extra information help?

At the high level the two ParticleGAN runs got 56% and 57% right. A simpler model got 58%. When the drugs changed positions on the plates, the simpler model gained about two percentage points. The gain was uncertain when we allowed every plate to influence the result.

| Method | High | Lower | In range | Also growth |
|---|---:|---:|---:|---:|
| Separate readings | 57.4% | 58.2% | 57.4% | 58.9% |
| Adjust for drug-free samples | 57.2% | 58.0% | 55.8% | 55.3% |
| Adjust for common drugs | 56.8% | 57.5% | 54.9% | 53.0% |
| Both adjustments | 56.9% | 57.4% | 55.3% | 53.2% |
| Regression with all signals | 58.4% | 58.2% | 51.4% | 51.1% |
| Regression without generated patterns | 58.4% | 57.4% | 52.5% | 49.0% |
| CellGemma with measured pattern | 52.9% | 49.5% | 40.2% | 42.3% |
| CellGemma with generated pattern | 53.1% | 50.2% | 40.8% | 43.5% |
| Other cell types | 56.6% | 51.7% | 48.2% | 50.9% |
| ParticleGAN 1 | 56.4% | 57.3% | 54.6% | 55.4% |
| ParticleGAN 2 | 57.4% | 58.2% | 56.0% | 56.2% |

A drug that appears on both plates can reveal how far one plate tends to read above the other. We tried this with many common drugs at once. We also trained ParticleGAN to combine those corrections with other data, including CellGemma predictions. Neither run consistently beat simply comparing the two readings or correcting them using drug-free samples.

Only four comparisons at a level within both blood estimates with good growth had just one shared plate. Their seven drugs are the closest check on the 382 pairs. The full regression gained 2.4 percentage points among 249 high-level drugs that changed positions. Its paired ranges were +0.3 to +4.5 points over families, +0.5 to +3.8 over hidden plates and −1.0 to +5.2 over all plates. We would want a fresh test.

[See the 12 main methods](comparison.csv) · [All 46 methods and checks](agreement.csv) · [Uncertainty](ranges.csv) · [Coverage](reach.csv) · [Plan](PLAN.md) · [Reproduce](REPLAY.md)
