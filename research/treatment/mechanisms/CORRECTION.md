# Correcting incomplete PRISM matches

**12 December 2026.** Five of eight drugs that passed the RNA threshold at two concentrations appeared to lack a growth test. All five had one. The source sometimes lists a structure several times in the same field. The original parser tried to read that field as one molecule. It missed those tests. [Original lung](https://github.com/difflabai/copd-perturb-gan/tree/7ea60d3/research/treatment/mechanisms) · [Bone](https://github.com/difflabai/osteoporosis-perturb-gan/tree/4091546/research/treatment/mechanisms) · [Neural](https://github.com/difflabai/alz-perturb-gan/tree/3f6c0db/research/treatment/mechanisms)

We [resolved every entry](viability.py) separately. A treatment column now counts once when all entries give the same full parent InChIKey. Of [4,686 columns](structure_fields.csv), 2,303 single structures, 2,215 exact repeats and two equivalent fields passed. We excluded 110 conflicts, 17 unreadable fields and five missing ones. We retained all prior matches. The ten barcode controls in the [manifest](REPLAY.md#prism-identifiers) are a different issue. They never entered the cell counts.

| RNA system | Held parents | Linked columns before → after | Linked parents before → after | Warnings before → after | Still unknown |
|---|---:|---:|---:|---:|---:|
| A549 | 256 | 89 → 177 | 89 → 174 | 13 → 33 | 82 |
| THP1 | 109 | 71 → 106 | 71 → 104 | 9 → 16 | 5 |
| NPC | 78 | 22 → 56 | 22 → 56 | 4 → 10 | 22 |

## All eight two-concentration RNA hits

The growth screen used approximately 2.5 µM. Negative log₂ fold change indicates lower relative signal. A value of −1 means half as much. The [original rule](SCORING.md) flags the cross-line median, and for A549 also the A549 measurement. The cross-line median concerns cancer cells. It is not a THP1 observation.

| RNA line | Parent | Median log₂ | A549 log₂ | Initial check → corrected check |
|---|---|---:|---:|---|
| A549 | Linsitinib | +0.15 | +0.47 | Missing → no warning |
| A549 | Dactolisib | −1.57 | −3.08 | Missing → warning |
| A549 | AZD8055 | −2.94 | −4.35 | Warning → warning |
| A549 | Luminespib | −2.59 | −2.32 | Missing → warning |
| A549 | Midostaurin | −1.35 | −2.08 | Warning → warning |
| A549 | TW-37 (CHEMBL217354) | −1.18 | −1.42 | Missing → warning |
| A549 | BIIB021 | −3.66 | −5.04 | Missing → warning |
| THP1 | Vistusertib | −1.91 | −1.91 | Warning → warning |

**Seven warnings, one without a warning, none missing** replace three warnings and five missing. No originally measured warning status changed. Replaying all three comparisons changed growth annotations and the order for manual review. It left the frozen choices, RNA thresholds, RNA hits and comparison decisions intact. The [source screen](https://pmc.ncbi.nlm.nih.gov/articles/PMC7328899/) can flag confounding by growth. Even intact growth in a cancer line cannot establish safety or clinical benefit.

See the [dose-specific follow-up](DOSE_PLAN.md).
