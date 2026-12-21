# When deleting a gene removes the prediction

21 December 2026 · [Plan](INHALER_DECODER_PLAN.md) · [Saved responses and evaluation code](https://github.com/difflabai/copd-perturb-gan/commit/97fd271ae17f6ef955db479172ca64568b89a1be)

The first evaluation stopped without writing a result when a control had no variation after dropping a gene. We have seen the seven repeat-drug matches and checked the prediction vectors, including shortened and alternate readings. We have no new treatment ranks yet.

The 727-gene panel leaves **one** nonzero entry, STAP2, for aclidinium under the compressed-input control without blank subtraction. This affects both versions of the 29-drug list. Without that entry aclidinium’s direction is undefined. This does not affect a full-panel score or any of the primary comparisons.

Keep the same drugs, people, panels and thresholds. For that single deletion, mark the entire comparison unavailable. Do not assign a zero cosine or rank the remaining drugs alone. Keep the full denominator when checking that every omission preserved first place. A missing omission cannot qualify. Save the count, gene and affected drug in the summary. Stop if this occurs for any other comparison. Test the other deletions by direct calculation.
