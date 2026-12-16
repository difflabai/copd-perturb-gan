# Can we reuse lab results filed under a different name?

**We kept five comparisons and withdrew one.** Ranitidine moves from “fell short” to “too little data.” Of 529 medicines, 168 fell short and 361 still need data. No medicine passed both checks.

The files we downloaded lost some marks that describe a molecule’s shape. We recovered the original notation for **32 medicines** in older records. That let us keep 251 lab profiles, including the evidence for 5 complete comparisons above.

[Look up a medicine](https://difflabai.github.io/copd-perturb-gan/#medicines) · [Decisions now](current.csv) · [Before and after](adjustments.csv) · [Reproduce](REPLAY.md)

## What changed for COPD?

Of the two ranitidine records, only the one labelled E contributed the seven eligible concentrations. The blood reference leaves the form unspecified. We no longer count this as a completed comparison. We also set aside the only published test for each of nizatidine and alfacalcidol. Both already lacked a comparison. For alfacalcidol the posted key has supporting evidence in a different library, but we couldn’t verify the exact sample or recover the original structure from the older releases.

[The E form](https://pubchem.ncbi.nlm.nih.gov/compound/3001055) and [the Z form](https://pubchem.ncbi.nlm.nih.gov/compound/657345) of ranitidine have distinct structure codes. [Measurements in solution](https://doi.org/10.1002/mrc.1260250305) show that they can interconvert. The mismatch is in the records. It cannot establish that different chemicals reached cells. We have no direct measurement tying the exact preparation in those experiments to the blood reference. The [earlier decisions](../exposure_gaps/current.csv) show what happens if we accept the old match.

## What would a shortcut add?

| How we match records | Extra levels | Within the lower blood estimate | New pairs in range |
| --- | ---: | ---: | ---: |
| Same name | 225 | 46 | 7 |
| Any name, synonym or similar structure | 331 | 84 | 10 |
| Verified new matches | 0 | 0 | 0 |

The name alone would add capecitabine, clindamycin, etomidate, griseofulvin, ketoconazole, pravastatin and sirolimus. The wider match would also add chenodiol, escitalopram and modafinil. A pair means two measurements at least twofold apart for the same medicine in the same test. A pair can still miss the gene target. [Every apparent gain](false_coverage.csv) · [Which IDs conflicted](identity_checks.csv)

## Why check the clinical trials too?

A catalogue listed bicalutamide as another name for talazoparib. [They are distinct drugs](https://www.cancer.gov/about-cancer/treatment/drugs/prostate). We blocked aliases that also name another parent drug in the catalogue. That affected 85 search matches in this project. Searching again removed 49 links and found a separate name for the other 36. **The same 739 study–medicine links reached review.** No outcome or safety comparison changed. [Names we held out](collisions.csv) · [Search before and after](after_names.csv)

The models still have the same frozen scores. This audit changes which observations we can count as comparable. It adds no new participants and shows no treatment benefit.
