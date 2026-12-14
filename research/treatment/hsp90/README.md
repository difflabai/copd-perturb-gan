# Would BIIB021 help clear mucus or blunt the ciliary response?

**Keep BIIB021 as a laboratory comparator.** Two low concentrations in a lung cancer line gave an RNA signal worth checking. At much higher exposure, a separate human study found weaker stimulated beating of airway cilia. We need to know whether mucus moves better while those cells remain functional. There is no evidence here of easier breathing, fewer attacks or restored lung function on this treatment.

![Two A549 RNA profiles align with human responses to another HSP90 inhibitor. In separate human nasal cultures, BIIB021 at much higher exposure reduced the increase in ciliary movement.](airway.png)

[Short question for investigators](share.md) · [Model results](MODELS.md) · [Harmine follow-up](HARMINE.md) · [Smoking strata](BACKGROUND.md) · [Replay](REPLAY.md)

## Why this experiment?

The [2019 study](https://www.jci.org/articles/view/123524) already used L1000 to identify HSP90 inhibition and showed a reduction in goblet cell metaplasia with geldanamycin in human airway cultures. The mechanism is published. Our question was whether the same pattern might persist with another molecule at a concentration that better preserves growth.

In a first retrospective comparison, BIIB021 and luminespib led [155 measured responses](BACKGROUND.md) for agreement with four smoking-matched groups at two concentrations. We selected them after seeing those results. Both had growth warnings and neither consistently tracked [subsequent lung function within COPD](../cessation/PATIENTS.md). We then [excluded seven HSP90 drug families from learning](PROTOCOL.md) and [committed 31 rankings](https://github.com/difflabai/copd-perturb-gan/commit/176bab6) before comparing them with a different airway challenge.

**The main ParticleGAN rule chose BIIB021 second. It failed its RNA objective.** The mean of the 20 starting examples ranked it third. Removing the generated cell inputs also left it third. Another seed put it 246th. No method gets discovery credit for selecting a drug we had already noticed. The later screen asks a different question about concentration and cell function.

## What the human airway experiment measures

We compared **geldanamycin** plus IL-13 versus IL-13 alone after 48 hours in [eight paired primary airway cultures](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE116927). IL-13 increased a five-gene goblet score by 1.26 on the log₂(1 + TPM) scale. The simultaneous drug condition was 0.27 lower than IL-13 alone, still 1.00 above vehicle. A five-gene cilia score was 0.18 below vehicle with IL-13 and fell another 0.31 with the combination. The comparison concerns simultaneous exposure. It cannot demonstrate repair after damage.

| Change with geldanamycin during IL-13 | Mean | Donors above zero | 95% paired bootstrap interval |
|---|---:|---:|---:|
| Goblet markers | −0.27 | 0/8 | −0.36 to −0.16 |
| Cilia markers | −0.31 | 1/8 | −0.47 to −0.17 |
| Heat shock markers | +0.87 | 8/8 | +0.71 to +1.11 |
| Epithelial markers | −0.08 | 3/8 | −0.20 to +0.04 |

The signs persisted with a [different log offset](markers.csv). MUC5AC and CLCA1 were below 1 TPM in every paired sample at this time. [Check the low abundances](coverage_markers.csv) before interpreting the marker means. The change in a marker cannot tell us how much mucus moved, whether cilia beat normally or how many viable cells remained.

Opposition to IL-13 averaged [0.150 with seven of eight signs positive](opposition.csv) using a separate reference made from the other seven people for each comparison. Including each person's own IL-13 control increased the mean to 0.189. Both estimates use the same people. We used the [GEO concentration labels and audited the two transcript catalogues](MAPPING.md). The paper's general concentration statement differs from the deposited batch 2 RNA protocol. No comparison of doses or formal drug-by-challenge interaction is justified.

## What survived lower exposure?

These are **BIIB021** responses in A549 at 24 hours. Compare each to the eight paired **geldanamycin** responses above. The 971-gene cosine was positive in all eight at both concentrations. The mean stayed positive when we removed [each gene one at a time](influence.csv), then all ten HSP and DNAJ genes together. The weakest similarity to the four smoking-matched airway contrasts was also positive. The values are small.

| A549 concentration | Weakest smoking-stratum agreement | Human drug agreement | After removing ten stress genes | Positive donors after removal |
|---|---:|---:|---:|---:|
| 0.0412 µM | +0.036 | +0.102 | +0.093 | 7/8 |
| 0.1235 µM | +0.043 | +0.116 | +0.095 | 8/8 |

After excluding those genes, similarity to geldanamycin **alone** was +0.039 and +0.030. Leaving out the [atypically annotated pair](MAPPING.md) gave +0.040 and +0.032. Similarity to the HDAC6 comparator ISOX was −0.081 and −0.048. These control conditions came from a separate batch. [Full paired results](stress.csv)

At 0.039 and 0.156 µM in the preferred [PRISM cancer screen](https://doi.org/10.6084/m9.figshare.9393293.v4), A549 relative growth was 113% and 85% of control, with panel medians 101% and 99%. At 0.625 µM the median fell to 64%. Luminespib already had a strong warning at 0.156 µM. We used [actual flanking measurements](curve_growth.csv). No interpolation, matched duration, free concentration or normal airway safety result is available. The two favorable RNA points come from adjacent wells of **one** series. Each signature pools three component measurements. The same eight people underlie both comparisons.

The [first screen](LOWER_PLAN.md) had four compounds with enough nearby doses to check [adjacency](adjacent.csv). After seeing that result, we [specified a wider check](STRESS_PLAN.md). Among 260 parents, 128 had RNA at both low concentrations, 96 had both growth measurements and **73 had all four**. Three of those 73 passed the original check. Dacomitinib and rociletinib fell short after the stress and donor checks. Only BIIB021 met the stricter rule. Overall 152 failed at least one known requirement and 107 remained unresolved. None outside the first eight qualified. The thresholds were prompted by the original observation. **One of 73 is descriptive, not a probability of discovery.** [All parents](window_decisions.csv) · [Every ranking](window_results.csv) · [Every run](window_responses.csv)

## What would change the decision?

In [human sinonasal cultures, Figure 6B](https://pmc.ncbi.nlm.nih.gov/articles/PMC9101439/), apigenin raised peak ciliary beat frequency by about 15.8% above baseline. With BIIB021 at 10 µM, the increase was about 6.1%. That is about 62% less **increment**. These [approximate readings](cilia.csv) come from five experiments in four people. The figure does not establish a 62% reduction in resting movement. The concentration was about 81 to 243 times the two lower A549 exposures. It supplies a concrete reason to measure the stimulated response at lower exposure too.

[Oral oncology experience](https://pubmed.ncbi.nlm.nih.gov/24097863/) includes nausea, vomiting and dizziness. The [reported plasma half-life](https://aacrjournals.org/clincancerres/article/20/2/445/78531/A-Phase-1-Dose-Escalation-Pharmacokinetic-and) was about one to two hours. We have no evidence of sustained unbound exposure in diseased airways. Even a local route would require direct safety evidence. In a [48-person study of a different pathway](https://pubmed.ncbi.nlm.nih.gov/20007923/), inhaled EGFR inhibition produced target engagement without an overall mucin benefit, with adverse effects including lower FEV₁. That is a caution for the other two apparent matches.

We would prioritize a **functional comparison** with [an airway transport reference](../hdac6/share.md) over another RNA ranking. The decisive observation is improved transport in viable differentiated cells from people with smoking-related COPD and mucus retention, with preserved barrier, ciliated area and both resting and stimulated beating. Require measured free exposure. A fall in mucus markers with impaired clearance is a reason to stop. A claim of repair would also need recovery from a measured pre-existing deficit relative to its untreated course.
