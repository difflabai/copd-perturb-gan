# Reproduce the case checks

The goals and the rationale for choosing these examples are in [the scope](SCOPE.md). Manually transcribed figures in `measurements.csv` include the study source. Check the populations, time point and units there before reusing them. The script subtracts the published rounded arms, preserving the sign as active minus comparator, with no new significance test. Multiply rates by 100 for clarity. Risks remain in percentage points and Kaplan–Meier estimates stay distinct from raw proportions. No small trial or proxy endpoint is being used to replace an unknown patient outcome.

Use the three PR worktrees with environment variables as in [the transfer analysis](../trial_effects/REPLAY.md). Use the same pinned Open Targets source, `TARGETS`, the same ParticleGAN environment and all the registered mechanism panels. A chemical encoding is possible only for a single parent with a confirmed full InChIKey. Aggregate parent and salt mappings, preserving the Open Targets action code. Blank target fields are unresolved in that release. Values in `targets.csv` come from averaging the signed RNA contrasts across the original folds. An expression contrast does not imply target inhibition or activation will be useful.

```sh
cd "$LUNG/research/treatment/human_use"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B case_panel.py
python -B -m unittest test_cases
```

The case script imports its shared [enrollment code](../mechanisms/enrol.py). Use the same `LINCS` and `BRIDGE` environment variables for the locations of the RNA release and the working cache. This arithmetic and coverage step does not need any reserved expression values. It checks all three panels. [The bone check](https://github.com/difflabai/osteoporosis-perturb-gan/tree/research/treatment-focus/research/treatment/human_use) also replays calibrated held predictions of measured resorption. [The Alzheimer’s comparison](https://github.com/difflabai/alz-perturb-gan/tree/research/treatment-focus/research/treatment/human_use) includes a ClinicalTrials.gov status check. Run `python -B international.py` there for a live comparison. Registry data can change.
