# Did a reverse drug search improve the shortlist?

**We moved a growth signal from 41st to 10th, but it failed a repeat.** We added a network that starts with the RNA change we want and looks for drugs that might produce it. None of our first five choices increased growth in both donors. Metolazone was the first to pass, then missed with fresh material.

![We could rank four of eight signals. The first came tenth using all three networks, 41st using the forward model and 50th using the reverse model.](../../../docs/inverse.svg)

## Which drugs did we miss?

**Metolazone** came tenth with all three networks, ahead of 41st with the original forward score and 58th in the reverse list. The first reverse hit was leflunomide in 50th. The model that was given a blank input ranked it third. That makes its rank a poor case for the added value of the lung pattern. Growth scores of 2.12 and 3.73 were encouraging at 5 µM, but the [fresh supply failed](../second_donor/all_signals.csv). The nominal level also exceeded the recorded free blood estimate. **Leflunomide, nabumetone and ezetimibe** were the other three growth signals in reach. None made our first five.

Our first five were **pramoxine, mitotane, dapsone, benoxinate and prilocaine**. None passed both readings. No growth warnings appeared in those five either. We would still need a second supply, measured cell health and improved mucus transport or airway barrier function at a tolerable airway exposure.

**Four signals had no match.** Dyclonine, chlorothiazide and rabeprazole have RNA measurements and a structure in the catalogue. The network has no output for those records. Abacavir has the same connectivity as a model record but a different full structure key. We kept it separate.

**Patient outcomes.** Only 11 of 25 trial drugs matched. None of those 11 had a confirmed benefit by the [fixed questionnaire rule](EVERYDAY.md). Our four choices were tadalafil and metoprolol with unclear results, and umeclidinium and losmapimod with misses. Seven of the 11 comparisons were unclear. This subset cannot answer whether an inhaler helps in other trials.

## How did the three networks work together?

[ParticleGAN 0.19.0](LABELS.md) learned the tissue patterns. We used those twice. The [forward search](CONTEXT.md) combines chemical structure with Google’s [CellGemma](https://huggingface.co/google/cellgemma-e4b/tree/6212145e0131d3744171739ea5232afc6aaa7c76) estimates for each drug. It learns to predict the lab outcome from other chemical families. The new [reverse search](https://github.com/Cellarity/drugreflector/tree/27119b7ac963b142b59894c835223c726afc5fa4) takes an RNA change and asks which drugs might produce it. We averaged the two ranks, giving them equal weight. We asked for movement away from the pattern seen in the disease.

**Only 438 of 691 drugs had an exact parent match to a model answer.** DrugReflector has no concentration input here. Its scores rank possible matches to an RNA direction, without indicating how much drug is needed. We kept the same matched pool for every rule.

| Rule | Lab passes in five | Unclear | Cell warnings | First pass | RNA passes in ten |
| --- | ---: | ---: | ---: | ---: | ---: |
| Combined | 0 | 0 | 0 | 10 | 2 |
| Forward | 0 | 0 | 0 | 41 | 4 |
| Reverse | 0 | 0 | 0 | 50 | 3 |
| Chemistry | 0 | 0 | 0 | 37 | 5 |
| Three neighbors | 0 | 0 | 0 | 68 | 4 |
| Combined with measured tissue | 0 | 0 | 0 | 26 | 2 |
| Combined with compressed tissue | 0 | 0 | 1 | 15 | 3 |
| Blank | 1 | 0 | 0 | 3 | 3 |
| Opposite | 0 | 0 | 0 | 80 | 1 |

The last column asks a separate question about measured RNA in 51 matched airway conditions. Five slots per block. The two screens have different drug panels and different endpoints. Blank uses a zero RNA vector. Opposite asks for the reverse of the requested change.

With a quarter, half and all available training families, the combined list found 0, 0, 0 passes in five. The first signal ranked 129, 36, 10, respectively. Expanding to ten choices at full training gave 1 confirmed and 0 unclear. No method change earned a new test by the [predeclared rule](INVERSE_PLAN.md). The earlier results were known. These are retrospective comparisons.

## Where does the model lose the drug information?

Give the model two unlabeled responses and two drug names. Does it assign them correctly? We used the same 146 pairs from different chemical families at the same concentration in the same block. Guessing averages 50%. Matching a drug does not imply a useful treatment effect.

| Source of the RNA change | Correct matches | 95% interval |
| --- | ---: | ---: |
| DrugReflector on measured changes | 64.1% | 48.7% to 78.2% |
| CellGemma on generated tissue alone | 46.7% | 31.9% to 61.3% |
| Generated tissue and assay controls | 63.5% | 48.3% to 76.5% |
| Measured tissue and assay controls | 54.9% | 40.2% to 68.8% |
| Compressed tissue and assay controls | 63.5% | 48.8% to 76.3% |
| Calibrated RNA predictions | 40.2% | 26.2% to 53.9% |
| Original forward comparison | 47.3% | 32.4% to 63.2% |
| Lab repeats | 89.7% | 79.6% to 96.3% |

With measured airway RNA, the reverse model classified 64.1% correctly. CellGemma on the generated lung profile with control cells gave 63.5%, tied with compressed tissue. Both intervals include 50%. Serdemetan and wortmannin were the combined list’s two RNA passes.

Rows one to six use DrugReflector to assign names. The last two use the direct [RNA comparison](CALIBRATION.md) on exactly these pairs. Intervals keep predictions fixed, reweight whole chemical families 10,000 times and account for both members of each pair. They cannot capture new donors or changed laboratory methods.

**Pipeline check.** DrugReflector correctly matched 98.3% of different-family pairs across 438 LINCS profiles, falling to 5.5% after sign reversal. These profiles may overlap its training data. We use this only to check the direction and identifier mapping. The tissue query covered 804 of 978 input genes, the assay covered 666 and the LINCS table covered 976. Missing inputs were filled with zero. The blank control cannot be scaled to unit variance.

## What about other existing drugs?

In a separate [library](../repurpose/PROTOCOL.md), the first five by the reverse score alone were **donepezil, indoprofen, theobromine, albendazole, benperidol**. The direct and compressed patterns put the same drug first. All five missed the earlier target RNA check. Albendazole also carried a growth warning. See the [complete ranking with exposure and listing checks](inverse/review.csv). A previous listing, product match or approval in any country cannot establish current local availability or a benefit in this disease. A missing exposure limit is an open question.

## How to reproduce it

21 December 2026 · [Plan](https://github.com/difflabai/copd-perturb-gan/commit/b5a2591caab41ce6bfaaf591739d390544752033) · [Frozen rankings](https://github.com/difflabai/copd-perturb-gan/commit/7191178ec0906c56833a33a13e92b58b1c161ed8) · [Missing scores](inverse/coverage.csv) · [Selections and grades](inverse/graded.csv.gz) · [All comparisons](inverse/results.csv) · [Paired differences](inverse/paired.csv) · [RNA matching](inverse/recognition.csv) · [LINCS check](inverse/check.csv)

Use the [research environment](../requirements.txt) on CPU. Set LUNG, BONE and NEURON to the three project roots. Set LINCS to the [frozen public metadata](https://github.com/difflabai/copd-perturb-gan/blob/b9e6574a072ba5916f9ee1dea31da56c6ad2c517/research/treatment/lincs/REPLAY.md) directory. Use the [lung study](CONTEXT.md) CACHE for SOURCE and CACHE. Use the [assay inputs](CALIBRATION.md) for the matching command.

Set DR to the local directory containing the three [research checkpoints](https://doi.org/10.5281/zenodo.17437512) under the [publisher’s terms](https://github.com/Cellarity/drugreflector/blob/27119b7ac963b142b59894c835223c726afc5fa4/LICENSE.txt). This is a noncommercial comparison with an independent CPU reader. It verifies all three file hashes. Against the publisher’s implementation the top answer matched on 16 of 16 numerical tests, including eight with 167 landmarks missing. The maximum absolute difference in any raw output was below 0.000013.

```sh
export PYTHONPATH=..:../trial_effects
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
python -B inverse_rank.py "$DR" "$SOURCE" "$CACHE" --check
python -B inverse_match.py "$DR" "$H" --check
python -B inverse_eval.py --check
python -B inverse_coverage.py "$DR" --check
python -B -m unittest test_inverse
```
