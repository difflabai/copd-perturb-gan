# How much did ParticleGAN add to the inhaler comparison?

With the original names and chemical strings, **ParticleGAN plus CellGemma identified the right drug in both COPD airway studies** out of three possibilities. But in one study even the best prediction pointed slightly away from the observed response. Removing one gene was enough to reverse each result. Across 343 equivalent descriptions only **29** ranked the actual drugs first with positive matches in both studies. The published clinical comparisons are more informative for choosing the next study.

**Writing the same amount two ways changed our choice.** Our earlier switch between 1 µM and 1 nM cannot establish that the model learned a dose response. [See both entries side by side](INHALER_PLASMA.md)

**Follow-up.** The reference lung passed with the original descriptions. Changing the chemical writing left just 66 of 343 combinations with two positive first places, compared with 29 for ParticleGAN. [Compare all four profiles](INHALER_REFERENCE.md)

| Prediction input | Budesonide, 12 weeks | Fluticasone propionate, 6 months | Passed the original test? |
| --- | --- | --- | --- |
| ParticleGAN | First, +0.072 | First, −0.025 | No |
| Measured COPD lung | Second, +0.045 | First, +0.028 | No |
| Compressed COPD lung | First, +0.077 | First, −0.006 | No |
| Reference lung | First, +0.002 | First, +0.027 | Yes, on original strings |
| ParticleGAN, average of seven descriptions | Second, +0.038 | First, −0.030 | No |

Each number measures alignment of predicted and measured RNA changes. Zero means no alignment. The [two-study check](INHALER_IDENTITY_PLAN.md) required first place and positive alignment in each study, at least 80% first places under repeat sampling of people and no reversal on removing any one person or gene. The reference lung barely cleared the resampling condition for budesonide at 80.2%. Even a pass here means little with just two known trials. The [reference follow-up](INHALER_REFERENCE_PLAN.md) asks whether its result survives the same spelling changes.

**Who was measured?** We reused 9,912 shared genes in paired airway brushes in [DISARM](../tissue_check/DISARM.md) (16 people on budesonide plus formoterol, 20 on formoterol, balancing current and former smokers) and bronchial biopsies in [GLUCOLD](../tissue_check/README.md) (37 on fluticasone propionate and 16 on placebo). The latter includes everyone on the same drug through month six with paired biopsies. There were 5,000 resamples per study. VIM and ZBTB16 were the influential genes. The 727-gene panel, month 30 and a healthy crossover are [extra checks](inhaler_identity/match.csv). [Clinical and biopsy records](../decline/glucold/PROTOCOL.md) lack matching study identifiers. We cannot test whether RNA adds value for an individual beyond a blood count, prior flare-ups and smoking history.

[Airway rankings](inhaler_identity/similarity.csv) · [Different spellings](inhaler_identity/joint.csv) · [Both studies together](inhaler_identity/paired.csv) · [All subgroup inputs](INHALER_GROUPS_PLAN.md)

[Back to our result](INHALER_BONE.md) · [Compare clinical trials](INHALER_TRIALS.md)

## Where did the ranking come from?

We asked ParticleGAN to represent the difference between COPD and reference lungs and [CellGemma](https://huggingface.co/google/cellgemma-e4b) to predict a drug response. We subtracted the answer for a blank and compared the two signed gene predictions with the tissue pattern. These [scores](inhaler_bone/scores.csv) have no clinical units. The models never saw a person’s outcome here. The researchers knew the published reports. The primary pick came from the usual ChEMBL structure and name at 1 µM.

| Drug | ParticleGAN | Measured tissue | Compressed tissue |
| --- | ---: | ---: | ---: |
| Budesonide | **+0.001792** | −0.000510 | **+0.002914** |
| Fluticasone furoate | −0.000458 | +0.004468 | −0.001403 |
| Fluticasone propionate | −0.000592 | **+0.014172** | −0.001325 |

Larger scores came first. With ParticleGAN, lowering the prompt from 1 µM to 1 nM changed every choice from budesonide to fluticasone propionate. This held across names, anonymous inputs and the two specified forms of budesonide. Averaging the seven descriptions at 1 µM put fluticasone furoate ahead by just 0.000037. All three passed the [recorded flare-up screen](../../rounds/2026-12-21-inhaler-bone/round.json), so every rule scored one out of one. The [bone project](https://github.com/difflabai/osteoporosis-perturb-gan/blob/main/research/treatment/current_v17/INHALER_BONE.md) asked a separate question about hip loss.

For the [spelling test](INHALER_TEXT_PLAN.md), each string had to encode the same structure and stereochemistry and have the same token count as its original. We also checked two distinct [forms of budesonide](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=715433dc-cb2b-43ea-b6df-c5b4177adc6c). We kept each separate from the original partly specified molecule. The frequency of a choice in these [fixed comparisons](inhaler_text/frequency.csv) describes the model’s sensitivity. It tells us nothing about how often patients benefit or experience a fracture.

### Are these realistic amounts?

A 1 µM input is roughly **680 to 41,000 times** the reported or modeled total plasma peaks. The [exposure table](inhaler_bone/exposure.csv) converts [budesonide](https://www.fda.gov/media/197260/download#page=32) 631 pg/mL to 1.47 nM, [furoate](https://pdf.hres.ca/dpd_pm/00047899.PDF#page=29) 13.2 pg/mL to 0.0245 nM and [propionate](https://www.accessdata.fda.gov/drugsatfda_docs/nda/2014/021077Orig1s051.pdf#page=39) 53 or 84 pg/mL to 0.106 or 0.168 nM. These come from different COPD studies. The budesonide value was measured on triple therapy, the furoate one estimated on triple therapy and the propionate values measured with the steroid alone. The two principal [budesonide metabolites](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=715433dc-cb2b-43ea-b6df-c5b4177adc6c) have much lower corticosteroid activity. The furoate and propionate reports above also describe less active metabolites. We used the parent drugs. Plasma peaks are not free drug levels in bone or airways. A [follow-up test](INHALER_PLASMA_PLAN.md) checks how the model reads these numbers.

## Check the work

[Plan](https://github.com/difflabai/copd-perturb-gan/commit/f078b5e5730e7ec261dfcaadae2fb8ded4a0a057) · [Ranking code](https://github.com/difflabai/copd-perturb-gan/commit/9b7e0d03d36e1263befaa8a75dce4cc56cb6f269) · [Frozen choices](https://github.com/difflabai/copd-perturb-gan/commit/3f1ca4131fc757d02a2c6a92732388636ba79612) · [Clinical comparison](https://github.com/difflabai/copd-perturb-gan/commit/f8014aca977f155277d0c17efc70b9bf83dfeda6) · [Spelling results](https://github.com/difflabai/copd-perturb-gan/commit/805402bf13693eaf1fca651294c6c4937a276e02) · [Airway test](https://github.com/difflabai/copd-perturb-gan/commit/615c5c7d5bbbd6e684336cdc4a7dfb582015cf30) · [Patient groups](https://github.com/difflabai/copd-perturb-gan/commit/b25ec78092d7736bd94d931dfe578978db9d05f1)

* We used the [ParticleGAN 0.19.1 replay](RELEASE.md) of the original profiles. For each of the lung profiles we evaluated 20 drug prompts and a blank in four contexts. The spelling check added 35 drug prompts and a blank per generated profile, including the original descriptions. Each prompt ran twice. [Study inputs](inhaler_bone/panel.csv) · [Model results](inhaler_bone/ranking.csv) · [Controls](inhaler_bone/sensitivity.csv) · [Changes one at a time](inhaler_text/changing_one.csv).
* [Trial flow and incomplete follow-up](inhaler_bone/safety.csv) · [Patient counts](inhaler_bone/people.csv) · [Differences per 100](inhaler_bone/risks.csv). We calculated descriptive 95% intervals for raw proportions with the Newcombe method using two Wilson intervals. These ignore differences in follow-up and multiple testing. Use the published analyses for rates and time to death. A risk difference can change with missing outcomes.
* Use the [project environment](RELEASE.md) in this directory. Keep `LUNG` pointing to the COPD checkout. These checks use saved data without loading model weights.

```sh
export PYTHONPATH=..:../trial_effects
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
for stage in bone_panel bone_infer bone_rank bone_trial bone_eval text_infer text_eval groups identity
do
    python -B "inhaler_$stage.py" --check || exit 1
done
python -B -m unittest test_inhaler_bone test_inhaler_identity
```

For a full replay, save the [19 public records](inhaler_sources.json) and [six subgroup sources](inhaler_groups_sources.json) under the specified names in `DATA`. We pin the retrieved bytes and use Poppler to read PDFs. Newer registry snapshots can differ. Use the pinned CellGemma snapshot in `GEMMA` and ParticleGAN wheel in `W`. The last line also uses the [DISARM data](../tissue_check/DISARM.md) and [biopsy matrices](../tissue_check/REPLAY.md). Training donors, paired patients, rewrites and trial arms are counted separately.

```sh
python -B inhaler_bone_trial.py "$DATA" --check
python -B inhaler_bone_infer.py "$GEMMA" --wheel "$W" --check
python -B inhaler_text_infer.py "$GEMMA" --wheel "$W" --check
python -B inhaler_groups.py "$DATA" --check
python -B inhaler_identity.py "$DISARM" "$BIOPSIES" --check
```
