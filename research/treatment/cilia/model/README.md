# Can a cell-state score distinguish two exposures of the same drug?

**[The fixed model recognized maturing cells in 12 of 12 people, up from 4.](../../current_v17/CILIA.md)** With the same CellGemma forecasts, it chose the higher percentage of ciliated cells 3 times out of 4. A simple average tied it. The lower concentration had the higher percentage every time.

## Earlier concentration choices

**No reliable concentration choice.** The primary model chose the higher reported multiciliated-cell fraction once in four pairs. Using measured differentiation with the same CellGemma responses chose it three times. The simple rule of choosing each lower exposure chose it four times. Each high exposure carried a structural warning. The [registered round](../../../rounds/2026-12-12-cilia/round.json) excludes damaged pairs, so all eight registered outcomes remain [unknown](../../../rounds/2026-12-12-cilia/outcomes.csv).

[Choices before reading the figure](https://github.com/difflabai/copd-perturb-gan/commit/f344f73) · [Paired readings](paired.csv) · [Every method](numerical.csv) · [Original design](../PROTOCOL.md) · [Tie and damage rules](ALLOCATION.md)

## What was measured

[Vladar and colleagues](https://pmc.ncbi.nlm.nih.gov/articles/PMC10202488/) treated healthy human nasal cultures during 21 days of differentiation. The [S1B panel](https://doi.org/10.6084/m9.figshare.22304557) shows the multiciliated fraction of luminal cells. Its caption reports that high concentrations disrupted the epithelium. The qualitative pattern was known. We fixed choices before extracting heights. Vehicle averaged about 45.7% and untreated 46.0%.

| Compound | Lower / higher µM | Fraction at lower level | Fraction at higher level | Lower minus vehicle, points | Model chose |
|---|---:|---:|---:|---:|---|
| Semagacestat | 0.125 / 1 | 68.5% | 40.0% | +22.8 | Higher |
| Nirogacestat | 0.125 / 1 | 60.0% | 26.5% | +14.4 | Lower |
| RO-4929097 | 0.125 / 1 | 62.0% | 24.6% | +16.3 | Higher |
| MK-0752 | 0.625 / 5 | 60.0% | 47.9% | +14.4 | Higher |

All four lower exposures gave larger fractions by 12.1–37.5 percentage points. Each margin exceeds the combined digitization tolerance of 1.5 points. These are graphical readings, with no estimate of sampling uncertainty. S1B does not establish how many distinct donors contribute to each point. Fields and technical repeats cannot substitute for independent people.

**Why keep the two interpretations separate?** The original plan asks about the reported number wherever readable. All eight values can be read. The registered endpoint also rules out damaged pairs. Injury could change the denominator and a favorable fraction could coexist with impaired function. We give both answers. Neither supports selecting a dose. The model chose a high exposure associated with structural disruption in three of four decisions.

## How stable were the model choices?

All 120 [sequences](diagnostics.csv) reached 8,192 tokens, including 24 blank controls. In 64 of 96 compound draws the response exceeded the distance between the two blanks. Removing one model seed or one input profile at a time changed **every primary choice** in at least one check. The primary tally ranged from zero to three. Direct, projected mean, ridge and separate ParticleGAN fits each held at three across the seven checks, all missing MK-0752. The [shared conditional model](../README.md) had already shown little separation of the two cell states. Its earlier checkpoints recovered zero and three pairs respectively. The measured COPD reference and separate disease models missed all four. [Scores](scores.csv) · [Omissions](choices.csv)

A clinical comparison would need tolerable exposure in viable COPD tissue, intact junctions and improved mucus clearance. The study does not establish that these four agents improve clearance, repair smoking damage or help people breathe. Systemic [semagacestat](https://www.nejm.org/doi/full/10.1056/NEJMoa1210951) worsened everyday function at the higher exposure in Alzheimer’s disease. [Nirogacestat](https://pmc.ncbi.nlm.nih.gov/articles/PMC11225596/) had frequent gastrointestinal effects and ovarian dysfunction in a desmoid tumor trial. Do not treat these culture concentrations as clinical doses.

## What the model sees

The [eight exposures](panel.csv) enter the original COPD basal prompts in batches with two identical blank prompts. All four source gene lists include KRT5, TP63 and NCSTN, and three include NOTCH1. None includes FOXJ1, PSEN1 or PSEN2. The decoder has these three genes in the matched feature set. This permits a numerical comparison without establishing that the model sees enzyme expression. NOTCH2 is absent here. In [coverage.csv](coverage.csv), `in_v17` refers to the **earlier diagnosis** feature panel. The new paired directions are reconstructed over 23,623 symbols, including the FOXJ1 marker. The old and new directions are evaluated on the overlap with the decoder.

[Original input digests](inputs.csv) · [Prompt digests](prompts.csv) · [Concentration choices](ALLOCATION.md). Materially overlapping inputs include common participants and prior fits. The four profiles, three seeds and ten prompts per batch cannot substitute for the four drug comparisons.

## Replay

Use the [treatment packages](../../requirements.txt), the frozen Google snapshot specified by [the original generator](../../generate.py), and `NEURON` and `BONE` set to the roots of [the Alzheimer’s PR](https://github.com/difflabai/alz-perturb-gan/pull/166) and [the osteoporosis PR](https://github.com/difflabai/osteoporosis-perturb-gan/pull/120). The latter supplies the [shared decoding and direction checks](https://github.com/difflabai/osteoporosis-perturb-gan/blob/9ecd2ee/research/treatment/ffar4/model/run_probes.py). Use a local folder called `CACHE` outside the repository. From this directory run

```sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
for name in Semagacestat Nirogacestat RO-4929097 MK-0752
do
    curl -fsSL "https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/$name/property/Title,SMILES,InChIKey/JSON" -o "$CACHE/$name.json"
done
python -B cilia_inference.py "$NEURON" "$BONE" "$CACHE" --plan
python -B -m unittest test_choice
```

PubChem identifiers and full InChIKeys, including stereochemistry where specified, must agree with the SMILES parsed by RDKit. The plan verifies the four profile and three seed combinations before generation.

For the full CPU replay use the same commands without `--plan`. For fresh generation use `--generate --write --device cuda:0` in a clean checkout with the specified model and dependencies. Preserve the earlier choices. Verify the PDF measurement separately with PyMuPDF 2.2 and NumPy. For this step use a separate environment if the PyMuPDF dependency resolver would replace the project's NumPy.

```sh
curl -fsSL https://ndownloader.figshare.com/files/39676660 -o "$CACHE/supplement.pdf"
python -B measure.py "$CACHE/supplement.pdf"
python -B -m unittest test_measure
```

[The reader](measure.py) checks the PDF, panel, choices and picks hashes. S1B is a 578 × 391 raster placed upside down in the PDF coordinate transform. Its native rows increase from 0 at the bottom of the image. We read the transparency mask, fit the endpoints of the six y-axis ticks, locate each x tick and choose the row with greatest horizontal coverage in the 39-pixel slot. A separate estimate using the two outer strips agrees within one native pixel. One PDF point is about 2.67 native pixels, equivalent to 0.75 percentage points per reading. We apply the same ±1 point tolerance specified for vector graphics. The [table](fractions.csv) includes both pixel readings and the controls. The numerical precision in the files is for reproducibility only. Add `--write` to the measurement script to rebuild tables and round labels.
