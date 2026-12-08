# Goal for smoking-related COPD research

Find treatments that help people with lasting damage from smoking preserve lung function, breathe with less difficulty and maintain everyday activity with tolerable harms. Slowing further loss matters. A claim of repair requires a documented deficit before treatment and functional or structural recovery relative to the untreated course.

Choose work by the treatment decision it could change. Distinguish drug-specific RNA predictions, measured expression, cell survival, epithelial function, lung structure and outcomes in people. Keep track of smoking exposure and cessation, disease severity, donor identity and sample source. Cells, model seeds and synthetic samples do not increase the biological donor count.

Use a baseline that could plausibly win. Fit preprocessing within training donors, hold out whole donors or compounds according to the claim, and freeze the decision rule before inspecting the reserved outcomes. Check learning curves and retain negative results. Record active drug exposure, toxicity and the functional observation that would justify further study.

The COPD ParticleGAN training entry point is `scripts/train.py`. Its default fits the shared ALZ Unified v17 formulation to training-donor AT2 cells with equal donor weight. The [donor transfer study](research/alveolar_donor_transfer/README.md) records the current settings and external comparisons. For the historical EMPF release, use `--arm native_all` with the reproduction requirements. The [conditioning audit](protocols/conditional.md) and `scripts/conditional_checks.py` document that release's diagnosis conditioning.

Follow Mikkel's authenticated Ember/Ada worker instructions and use the current session's private Babel mailbox. Start with the [project report](README.md) and the [frozen study design and amendments](protocols/pilot.md).

Use [RESEARCH.md](RESEARCH.md) for the cross-project treatment report. Follow the [shared research format](research/PROTOCOL.md) when adding candidates or comparing a new ranking rule.
