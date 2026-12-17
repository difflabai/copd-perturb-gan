# Did the extra lab help the model?

**No extra lead for COPD.** Both models shared all ten picks. Changes further down the list made little difference. Average precision moved from 0.132 to 0.131 and rank correlation from 0.213 to 0.201.

[All comparisons](methods.csv) · [Paired differences](differences.csv) · [Other families](history_methods.csv) · [Which drugs?](outcomes.csv) · [Design](PLAN.md)

## Same ten places per method

We used a simple regression to combine predictions from chemical structure, assay models, CellGemma and responses in two other cell lines. We added three inputs from a different lab. Two measure how a drug changed gene activity relative to our measured and ParticleGAN patterns. The third uses similarity to the responses of other drugs. We also asked ParticleGAN to choose how much weight to give each input.

Every number below is a count in ten. **First** is the original 10 µM gene test (440 drugs). **Repeat** requires the first plate and the rest combined to clear a stricter check (428). **Lower** tests the same requirement near 1 µM and **Both** requires it at both levels (229). **Other** uses the original cutoff on 231 different drugs. We selected ten separately for each column. [Follow the original picks without changing them](follow.csv).

| Model | First | Repeat | Lower | Both | Other |
| --- | ---: | ---: | ---: | ---: | ---: |
| Regression without new data | 1 | 1 | 0 | 0 | 3 |
| Regression with new data | 1 | 1 | 0 | 0 | 3 |
| Only add a flag for data coverage | 1 | 1 | 0 | 0 | 3 |
| Scramble the added data | 1 | 1 | 0 | 0 | 3 |
| Chemical neighbors | 4 | 0 | 0 | 0 | 2 |
| Two other cell lines | 2 | 1 | 0 | 0 | 2 |
| CellGemma with measurements | 2 | 0 | 0 | 0 | 0 |
| CellGemma with generated data | 2 | 0 | 0 | 0 | 1 |
| ParticleGAN with new data, 22 | 1 | 1 | 0 | 0 | 3 |
| ParticleGAN with new data, 251 | 1 | 1 | 0 | 0 | 3 |
| ParticleGAN without new data, 22 | 0 | 0 | 0 | 0 | 3 |
| ParticleGAN without new data, 251 | 1 | 1 | 0 | 0 | 3 |
| Measured swap, 22 | 1 | 1 | 0 | 0 | 3 |
| Measured swap, 251 | 1 | 1 | 0 | 0 | 3 |
| Example mean, 22 | 1 | 1 | 0 | 0 | 3 |
| Example mean, 251 | 1 | 1 | 0 | 0 | 3 |
| Gaussian search, 22 | 2 | 1 | 0 | 0 | 1 |
| Gaussian search, 251 | 1 | 1 | 0 | 0 | 3 |
| Random search, 22 | 1 | 1 | 0 | 0 | 1 |
| Random search, 251 | 1 | 1 | 0 | 0 | 2 |
| Centered, 22 | 1 | 1 | 0 | 0 | 3 |
| Centered, 251 | 1 | 0 | 0 | 0 | 2 |
| Unchanged, 22 | 1 | 1 | 0 | 0 | 3 |
| Unchanged, 251 | 1 | 0 | 0 | 0 | 2 |

All 85 drugs with repeat measurements at two levels inside the earlier blood estimate missed at least one repeat. The methods cannot be distinguished on that test.

## Could missing data be driving the result?

Of 440 drugs, 395 matched the extra lab by full chemical structure and 290 met the gene coverage requirement. On just those 290, regression moved from 1 to 1 matches. Ordering the raw measured scores directly gave 1. This smaller group excludes 9 of the 30 original signals. Missing values could change what happens on a fresh screen. [Counts](coverage.csv)

The extra inputs found no additional hits in either set. Every one of 1,000 shuffles did at least as well in each set. The table’s single scramble retrains the combining rule. The [1,000 shuffles](scramble.csv) instead keep its weights fixed and exchange the extra inputs among test drugs with data. Reordering related predictors tests reliance on those inputs. It does not establish efficacy.

With 25%, 50%, 75% and 100% of development families, the original matches in ten went **2, 1, 2, 1** without the extra inputs and **2, 1, 1, 1** with them. These are overlapping samples. The three primary two-sided family tests gave p = 1, 0.375 and 1 in COPD, bone and Alzheimer’s disease, respectively. Each adjusted p was 1 after Holm correction. A zero interval on tied lists means there are no observed net family differences to resample. It does not establish equivalence on new drugs.

## Did ParticleGAN add anything?

No consistent gain. We compared the same weights after replacing each generated input with its measured counterpart. Both runs kept the same ten drugs and the same number of hits. Both runs produced just one distinct top ten each from 24 proposals in the fourth development fold. Adding their centered differences to the starting examples gave 24 each but found one hit either way.

Both orders ran with the original example sequence for each seed. These were runs of [ParticleGAN 0.18.1](https://pypi.org/project/particlegan/0.18.1/) with the Alzheimer’s Unified v17 settings. We kept both seeds, 22 and 251. The saved representations may have seen these compounds in pretraining. The split keeps families out of the new supervised fit. [Reproduce the weights and the failure logs](REPLAY.md).

## Second set of drugs

We kept the same models and checked 231 compounds in 221 other chemical families. 170 had a usable extra profile. Of the ten chosen with the new inputs, three lacked a lower reading and five lacked a growth result at the higher level.

As a further descriptive check, we found repeat data at the high level for 226 of 231. **1 passed.** Rociletinib passed both high-level plates, accompanied by a growth warning. None of the six lower readings at or below the newly found free plasma peak did. [Rociletinib and entinostat](ENTINOSTAT.md)

[All additional drugs](history_drugs.csv) · [Plate results](history_repeats.csv) · [Missing slots](history_follow.csv) · [What this changes](README.md)
