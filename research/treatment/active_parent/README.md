# Which COPD tests can use the growth data?

**Five of eight two-lab plans still fit the blood evidence.** Riluzole is one of the five. It still needs both gene readings. For fenofibrate, the blood study could only detect what the body turns it into.

**Riluzole is still worth measuring to compare the models.** It divides 90 of the 528 pairs of lists. Both proposed gene levels and both labs’ growth checks fit the [two blood estimates](https://www.accessdata.fda.gov/drugsatfda_docs/nda/2019/212640Orig1s000ClinPharmR.pdf#page=13). No one in that study had a lung measurement here. We still need two gene readings and evidence of improved airway function.

![25 proposals. Keep 11, move 0 lower, set aside 8 and check blood data for 6.](../../../docs/blood-fit.svg)

[Look up the medicines](https://difflabai.github.io/copd-perturb-gan/#blood-fit) · [Every proposed pair](plans.csv) · [Human studies](studies.csv) · [How to reproduce](REPLAY.md)

## What changed?

**Set aside fenofibrate.** The lab used the original molecule. After oral use the [product study](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=37b25526-0bd0-4459-a4be-f3a6893506f9) reported no detectable unchanged drug in plasma. Substituting fenofibric acid would change the question. Domperidone and mebendazole fit only some groups. A separate neural cell test raised a concern for methotrexate.

We checked **25 plans** where at least one lab had useful growth measurements. 11 still fit after we checked the amount of the original drug in blood, all at their original levels. The 5 with the strongest records from two labs are **capecitabine, exemestane, methotrexate, nilutamide, riluzole**. We kept 3 [earlier exclusions](excluded.csv) separate.

## Did a medicine pass?

**No new medicine passed.** We applied the blood evidence to 46 medicines in this search, including the proposals. We found a usable estimate for 36. For [albendazole](https://pmc.ncbi.nlm.nih.gov/articles/PMC8082448/), none of four estimates for unchanged drug covered two gene readings. The original result was a miss at a higher estimate. We would leave it open under these studies.

Of 11 earlier misses, seven still fell short in all the groups we could check. Tretinoin depends on binding. For bicalutamide and temozolomide we lack a suitable estimate. Triclabendazole was incomplete in the original search. With the new estimate we can compare two levels, and they fall short. [Check the original and alternative results](decisions.csv). The main search keeps its original estimate so the comparison can be repeated.

## What can we learn about the models?

Of the 4 proposed medicines on at least one top-ten list, **2 still fit**. A gene test for each would tell us something about 146 of the 528 comparisons, down from 199 before this check. **None would be fully covered.** The remaining gaps include medicines with no suitable growth test. We counted a difference only if the lists disagree about including that medicine. [All 33 lists](lists.csv) · [Why identical picks cannot show an advantage](../what_changes/MODELS.md)

These are plans for missing measurements. The free drug estimate usually comes from a peak in blood and an estimate of protein binding. It cannot tell us how long a level lasts or how much reaches damaged airways. Growth in a cell line cannot establish benefit or acceptable harms in people.
