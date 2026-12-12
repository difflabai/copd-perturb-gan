# Which drug leads survive a check of the disease label?

12 December 2026. This is a retrospective sensitivity analysis of [the same target screen](PROTOCOL.md). We have seen the September results, including the narrower label analysis and the [cardiac finding](MAPPING.md), and the December COPD counts. We have not checked all eligible targets against December in this comparison. The two releases share studies. Agreement is a data check, not an independent replication.

**Decision.** Does a precise disease label leave any marketed mechanism from the original research pool worth tracing for repurposing? Keep the original target universe, ParticleGAN 0.18.0 estimates, Google residuals, 20 selections per method, clinical records and single-protein mechanisms fixed. Count coverage and track attrition. No new ranking or efficacy score. Clinical activity and the approval field remain as recorded in 26.09. Any proposed lead still needs an active treatment check on current records.

1. Verify all September target scores using the existing source table. Repeat the genetics join in 26.12 on the same Ensembl IDs and exact disease, with no automatic descendant mapping. Audit symbol changes. Show all targets qualifying at 0.5 in either release, including losses and additions. Separately remove just `FINNGEN_R12_CARDIAC_ARRHYTM` from COPD in both releases. Keep its cardiac assignment.
2. Repeat the existing [narrow label test](provenance.py) in each release. Require a plain disease name, single exact disease assignment, cases and controls both reported above zero and a GWAS credible-set score of at least 0.5, then 0.8. Show study IDs, lead variants and the numbers with shared study support. The filter can miss true signals from subtypes or diagnosis codes. A nominally direct phenotype can still involve proxies or multiple cohorts.
3. Check what remains of every original gene list, every drug lead in `investigate.csv`, and named comparators. In the full model universe trace all genes meeting the narrow 0.5 test in **both** releases, retaining the same symbol, with a single-protein drug record flagged approved and no exact disease clinical record of any stage. Do not backfill to a quota. Record model directions without using them to infer benefit. Keep salt forms together when interpreting a mechanism.
4. For each surviving gene check what the signal measures, direction in people, actual drug action, plausible exposure and relevant risks. Do not infer a desired action from an absolute expression contrast, a locus score, marker change or agreement between databases. A healthy and disease contrast is a prediction of a group difference. It does not show what would happen under treatment. A verified disease association without interpretable drug direction is insufficient to recommend testing a treatment in people.

## What survived in both releases?

We fixed the rules in commit `db510b8`. All 776 names in the [original model universe](two_releases.csv.gz) still match. Under the [narrow definition](scope.csv), 5 genes qualified in September, 4 in December and 4 in both at 0.5. At 0.8, 2 survived in both. **Every shared 0.5 hit reused at least one study.** The [December sources](december_sources.csv.gz) provide a check on the database join. They do not supply independent replication.

Among the [original 20 selections per rule](fixed_lists.csv), 0 of the first ParticleGAN selections passed the narrow 0.5 threshold twice. In the second round, ParticleGAN plus genetics retained 2, measured RNA plus genetics 2 and genetics alone 4. The second round used September scores in selection. These are descriptive counts. The [drug trace](trace.csv) checks the full eligible universe without requiring a top-20 slot. Drugs, indications and approval flags refer to September throughout.

### ALDH2 and disulfiram

[What happened in a second lung cohort and in participants with later spirometry](cells/README.md)

RARB, MAPKAPK5, TGFB2 and ALDH2 survived both times. Only MAPKAPK5 and ALDH2 survived at 0.8. KCND3 and ERBB3 fell out. ALDH2 was outside the first 20 separate ParticleGAN predictions.

The ALDH2 records [GCST90399697](https://www.ebi.ac.uk/gwas/studies/GCST90399697) and [GCST90399693](https://www.ebi.ac.uk/gwas/studies/GCST90399693) are analyses from the [same biobank initiative](https://pmc.ncbi.nlm.nih.gov/articles/PMC9903716/). One is a male analysis across ancestries and the other concerns East Asian ancestry. Do not sum participants. These labels do not isolate injury persisting after smoking cessation.

The first study includes rs671 (12:111803962 G to A). In September the catalogued effect was positive (β 0.145). In a [separate human lung study](https://pmc.ncbi.nlm.nih.gov/articles/PMC5399815/) the allele associated with impaired enzyme function tracked a lower FEV1/FVC ratio in the general population. The study found no clear association with developing COPD. The [basal cell comparison](../current_v17/FULL_RNA.md) estimates **less** ALDH2 RNA in cases (measured −0.074, separate ParticleGAN −0.085, shared fit about zero in its expression units). Neither quantity measures enzymatic activity. Genotype, ancestry, alcohol use and smoking can change the interpretation.

The [drug record](trace.csv) points to an inhibitor. [Disulfiram labeling](https://dailymed.nlm.nih.gov/dailymed/fda/fdaDrugXsl.cfm?setid=07abe950-3565-418c-8086-b804406a8c87) warns about severe reactions with alcohol and potentially fatal hepatitis. We have no active airway exposure linked to functional benefit. **Do not promote disulfiram.** A finding of lower RNA does not establish that increasing enzyme activity would restore airway function either.

[Replay](REPLAY.md) · [Study records, flags and effects in September](source_traits.csv.gz) · [All model predictions](combined.csv.gz)
