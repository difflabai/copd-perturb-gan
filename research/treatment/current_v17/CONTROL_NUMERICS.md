# Measurement amendment before the first response

20 December 2026, before scoring or saving a single airway prediction. No changes to the [design](CONTROL_PLAN.md), drugs, ordering or prompts.

The initial model import picked up an older local chemistry helper with the same module name as an installed dependency. Preload the Transformers integration as in the earlier airway study. The first run that reached inference stopped on the **first blank** (the reference lung input). Cached and full-prompt vectors pointed in almost the same direction, cosine 0.9992885. Covered probability was 0.314556 versus 0.325490, just over the existing 0.01 difference limit. No vector was saved. Shrinking the shared vocabulary can make small changes in covered mass more apparent.

Use a full uncached evaluation after each sign for **every** input as the reference going forward. Also record the cached predictions and all disagreements on every input, even beyond the earlier check. Use exactly the same initial logits for both, computed once on the prompt alone. Retain both sets of results, using the full computation for decisions. Do not lower the 0.01 tolerance or hide failures. Where the two paths change a conclusion, treat the result as unreliable. No sample selection by agreement or response.
