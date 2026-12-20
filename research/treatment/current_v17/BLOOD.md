# Can a blood test tell us who struggles to walk?

**We could pick up reduced airflow. We couldn’t predict walking distance more accurately.** For the 67 former smokers with COPD in a different study, the usual clinical information did slightly better alone. This score gives us no basis to choose prednisolone, mometasone furoate or GSK256066.

![The mean error was 310 with clinical information and 312 with the added blood score.](../../../docs/blood-test.svg)

## What worked

We trained ParticleGAN on whole blood from 438 former smokers with COPD and 28 smoking controls in [ECLIPSE](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE324136). We then applied it to blood immune cells in [COPDGene](https://pmc.ncbi.nlm.nih.gov/articles/PMC3824029/). This changes both the participants and the mix of cells. We kept the 67 former smokers with COPD separate from the 28 controls.

* **Detecting COPD.** When comparing one case and one control, the score put the person with COPD higher 66% of the time (95% interval 54–76%). A simple average of the measured gene differences got 66%. The [older lung model](CONTEXT.md) got 44%.
* **Reduced airflow.** Among the 67 cases, the score tracked worse airflow after accounting for age, sex, smoking history and body mass index. The rank correlation with lower FEV1 was 0.48 (0.24 to 0.67). The simple RNA average also gave 0.48. FEV1 measures how much air someone can force out in the first second.
* **Walking, the main test.** The association with less distance walked in six minutes was 0.22 (−0.03 to 0.47). After adjustment for the same four factors and FEV1 it was 0.10 (−0.18 to 0.36). Both ranges include no relationship. Leaving out three recorded zeros gave 0.27 before adjustment. The 17 current smokers had a separate result of 0.18.

[Diagnosis](blood/severity.csv) · [Airflow and walking](blood/function.csv) · [All outside results](blood/outside.csv)

## Why more training examples didn’t solve it

Diagnosis was easier to predict within ECLIPSE as we used more data. We got 68% of pairs right at half size and 75% at full size, compared with 76% using a simple average at full size. But smoking controls appeared in just four of nine lab batches. Within cases, batch accounted for roughly half the variation in held-out scores. That pattern could reflect clinical differences, how the samples were handled or both.

We tried two changes to training. Keeping only the four batches with both groups (223 cases, 28 controls) raised outside diagnosis performance to 72%. Matching 28 pairs by batch, age and exposure gave 69%. Even within pairs, ages differed by up to 14 years. Neither change met the walking rule. With the four batches, the average walk error fell from 310 to 302 but the error measure that penalizes large misses rose from 403 to 405.

In the [follow-up](BLOOD_FOLLOWUP.md) we hid each participant’s walk in turn and fitted a regression on the others. Adding the main blood score increased average absolute error from 310 to 312. Excluding the zeros, it went from 270 to 274. We use the archive’s distance scale. Its field is unlabeled, though the [COPDGene form](https://copdgene.org/P2/COPDGene_V2_6_Min_Walk_July_2013.pdf) records feet.

**What would move a drug forward?** A score measured before treatment would need to predict an improvement relative to a comparison group, with symptoms and activity recorded. Here we have a cross-sectional blood measurement. We still need a separate test of drug responses in damaged airways, including mucus clearance and the protective barrier.

[Walking errors](blood/walk.csv) · [Lab batches and cell mixture](blood/mixture.csv) · [Training changes](BLOOD_SUBSETS.md) · [Study populations](blood/composition.csv)

## Did ParticleGAN learn the difference?

Yes, within the limits of the input we gave it. On 5,077 shared genes, we ranked RNA abundance within each sample. We fitted the 256 most variable genes, eight components and a mapping back to all genes on training samples alone. At full training size, average agreement with the direction in those eight components was **99%** by cosine similarity. Perfect alignment would be 100%. This measures agreement with training data. The [outside comparison](blood/transfer.csv) is what tests usefulness.

We used [ParticleGAN 0.19.0](https://github.com/HyperGAN/ParticleGAN/releases/tag/v0.19.0) with Unified v21 and [both labels in each update](LABELS.md). We kept three folds, two training sizes, two seeds, all 12 main fits and the 750, 1,500 and 3,000 update readings. Including sensitivity checks, we ran 24 fits. They add no people. We compare with the observed difference, the same eight components without the generator and the difference using every training sample. None of the paired 95% ranges on the main outside test ruled out a tie with any of the three.

The intervals use 5,000 resamples of the evaluation participants or arrays, preserving sex for walking and outcome group for diagnosis. The same draws compare the methods. They hold the trained models fixed and do not account for earlier searches. We use the archive’s preprocessing and cannot rule out effects shared across samples. The [follow-up questions](BLOOD_FOLLOWUP.md) came after we saw the main result. A separate [drug test](BLOOD_RULES.md) uses CellGemma. No drug responses entered these disease scores.

[Original plan](https://github.com/difflabai/copd-perturb-gan/commit/d3a47f90e0b0b93a349ac2298878dd20a09711e8) · [Saved models and directions](https://github.com/difflabai/copd-perturb-gan/commit/5fa09d0c594f9b98be5ccd84435b59838f6964ac) · [Checks fixed before evaluation](https://github.com/difflabai/copd-perturb-gan/commit/529064da83a09430d44ceeeeea17c4abd900d17a) · [First results](https://github.com/difflabai/copd-perturb-gan/commit/b8d29346a1251c7b5b9a625548d6951a5bc07d25) · [Learning curve](blood/validation.csv) · [Training agreement](blood/tracking.csv) · [Paired differences](blood/paired.csv)

<details>
<summary>Reproduce the comparison</summary>

From this directory use Python 3.11 with the [pinned packages](../requirements.txt). The first two commands check the published files without downloading any individual samples.

```sh
export PYTHONPATH=..:../trial_effects
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
python -B -m unittest test_blood
python -B blood_chart.py --check
```

Keep the archives and participant data outside the repository. Use a new private `CACHE` folder. Put [OP3](../donor_check/REPLAY.md) `GSE279945_sc_counts_processed.h5ad` in `OP3`. Only untreated control wells supply cell profiles here. Set `GEMMA` to the [frozen snapshot](https://huggingface.co/google/cellgemma-e4b/tree/6212145e0131d3744171739ea5232afc6aaa7c76) for its gene list. In `RAW`, use the [HGNC table](https://storage.googleapis.com/public-download-files/hgnc/tsv/tsv/hgnc_complete_set.txt) from 12 December 2026, [GEO series matrices](https://ftp.ncbi.nlm.nih.gov/geo/series/) and [platform annotations](https://ftp.ncbi.nlm.nih.gov/geo/platforms/) for GSE324136 and GSE42057, with GPL11532 and GPL570. Use the compressed matrix and annotation files unchanged. Check [file names and SHA-256](blood/data.json).

```sh
umask 077
python -B blood_vehicle.py "$OP3" "$CACHE"
python -B blood_data.py "$RAW" "$CACHE" "$GEMMA" --check
python -B blood_fit.py "$CACHE" --lock --check
python -B blood_axes.py "$CACHE" --check
python -B blood_subsets.py "$RAW" "$CACHE" --lock --check
python -B blood_validate.py "$RAW" "$CACHE" --check
python -B blood_distance.py "$RAW" "$CACHE" --check
```

These commands use the released model states. To retrain, also run the two commands with `--lock --check` a second time, removing just `--lock`. The CPU fits use deterministic settings. Reproducing every bit also depends on the numerical libraries and hardware.

</details>
