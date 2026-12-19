# Goal for smoking-related COPD research

Find treatments that help people with lasting damage from smoking preserve lung function, breathe with less difficulty and maintain everyday activity with tolerable harms. Slowing further loss matters. A claim of repair requires a documented deficit before treatment and functional or structural recovery relative to the untreated course.

Choose work by the treatment decision it could change. Distinguish drug-specific RNA predictions, measured expression, cell survival, epithelial function, lung structure and outcomes in people. Keep track of smoking exposure and cessation, disease severity, donor identity and sample source. Cells, model seeds and synthetic samples do not increase the biological donor count.

Use a baseline that could plausibly win. Fit preprocessing within training donors, hold out whole donors or compounds according to the claim, and freeze the decision rule before inspecting the reserved outcomes. Check learning curves and retain negative results. Record active drug exposure, toxicity and the functional observation that would justify further study.

Use `scripts/train.py` for the [current training comparison](research/treatment/current_v17/RELEASE.md#run-the-current-training-comparison). It gives both groups equal space in each update and passes labels on every draw. The historical EMPF runs use explicit `--arm` or `--pilot` options. See the [conditioning audit](protocols/conditional.md) and `scripts/conditional_checks.py` for that earlier study.

Follow Mikkel's authenticated Ember/Ada worker instructions and use the current session's private Babel mailbox. Start with the [project report](README.md) and the [frozen study design and amendments](protocols/pilot.md).

Use [RESEARCH.md](RESEARCH.md) for the cross-project treatment report. Follow the [shared research format](research/PROTOCOL.md) when adding candidates or comparing a new ranking rule.

## Treatment work

Start with [the current treatment decisions](research/treatment/README.md). Keep each iteration tied to a named intervention, a relevant exposure and the functional observation that would change the decision. Use the saved disease models and CellGemma where their endpoints apply. Compare with a measured baseline and report control failures alongside apparent hits. Keep clinical forecasting and literature review secondary to the actual treatment question.

For new ParticleGAN inference, check the latest stable release (0.19.0 on 19 December 2026) and select the ALZ `unified_v17` formulation explicitly when using its checkpoints. Preserve the training version for historical reproduction. The [earlier PR index](research/treatment/previous.csv) preserves the experimental history. Start new independent reviews from `main`.
