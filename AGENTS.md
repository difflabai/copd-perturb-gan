# Goal for smoking-related COPD research

Find treatments that help people with lasting damage from smoking preserve lung function, breathe with less difficulty and maintain everyday activity with tolerable harms. Slowing further loss matters. A claim of repair requires a documented deficit before treatment and functional or structural recovery relative to the untreated course.

Choose work by the treatment decision it could change. Distinguish drug-specific RNA predictions, measured expression, cell survival, epithelial function, lung structure and outcomes in people. Keep track of smoking exposure and cessation, disease severity, donor identity and sample source. Cells, model seeds and synthetic samples do not increase the biological donor count.

Use a baseline that could plausibly win. Fit preprocessing within training donors, hold out whole donors or compounds according to the claim, and freeze the decision rule before inspecting the reserved outcomes. Check learning curves and retain negative results. Record active drug exposure, toxicity and the functional observation that would justify further study.

The COPD ParticleGAN training entry point is `scripts/train.py`. It supplies categorical diagnosis labels to the released EMPF penalty and draws from all eligible training cells with equal donor weight. The [conditioning audit](protocols/conditional.md) and `scripts/conditional_checks.py` document the original integration error and its regression checks.

Follow Mikkel's authenticated Ember/Ada worker instructions and use the current session's private Babel mailbox. Start with the [project report](README.md) and the [frozen study design and amendments](protocols/pilot.md).

Use [RESEARCH.md](RESEARCH.md) for the cross-project treatment report. Follow the [shared research format](research/PROTOCOL.md) when adding candidates or comparing a new ranking rule.

For new patient-outcome attempts, use `research/patient_outcomes/reproduce.py` and its [pinned ALZ Unified v17 configuration](research/patient_outcomes/formulation.json). The [clinical report](research/patient_outcomes/README.md) documents the fitting, scoring and replay paths.

Register new treatment fit groups in `research/fit_groups.txt` and run `python -B research/verify_formulation.py --check-pypi` to verify the current release, installed sources and saved fits against the ALZ formulation.
