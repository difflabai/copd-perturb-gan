# Request a review of the FinnGen cardiac arrhythmia mapping

**Draft for the [Open Targets Community](https://community.opentargets.org/), per the [platform contact page](https://opentargets.org/contact).** The [FinnGen endpoint page](https://r12.risteys.finngen.fi/endpoints/CARDIAC_ARRHYTM) also has an endpoint feedback link. Send one report and cross-link any follow-up. No patient records are needed.

## Suggested title

FinnGen R12 cardiac arrhythmias also map to COPD in Open Targets 26.12 and 26.09

## Suggested post

Could you check the COPD mapping on `FINNGEN_R12_CARDIAC_ARRHYTM`? The [source case definition](https://r12.risteys.finngen.fi/endpoints/CARDIAC_ARRHYTM) combines three cardiac diagnoses. The study table lists COPD (`MONDO_0005002`) alongside the cardiac term. The Risteys EFO link also points to the legacy COPD code `EFO_0000341`. The separate [FinnGen COPD endpoint](https://r12.risteys.finngen.fi/endpoints/J10_COPD) looks appropriate.

This affected our selection of KCND3. In release 26.12, all 306 COPD evidence rows from the cardiac study have corresponding cardiac rows with identical study locus, target and score. Removing this one study from direct COPD GWAS credible-set evidence reduces distinct targets at our score cutoff of 0.5 from 213 to 156. We reproduced the mapping in 26.09.

Is there a reason for the dual assignment? If it is unintended, could you retain the cardiac term and remove the COPD mapping on that study? We would welcome guidance on whether this also needs a FinnGen annotation update.

[Counts, SQL, affected targets and source records](MAPPING.md)
