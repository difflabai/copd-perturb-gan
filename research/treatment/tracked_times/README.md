# What did an early reading miss in the COPD search?

**7 of 211 medicines showed a warning at two drug levels that the early test missed.** We used two concentrations within our earlier estimate of what could reach blood. The warning had to appear in the same sample and test at 32 and 40 hours after being absent at eight and 16 hours.

![Docetaxel, change in membrane damage signal in liver cells at five time points. The final two readings crossed the warning line.](../../../docs/later-check.svg)

**Docetaxel raised the same warning at four concentrations. Three fit the updated blood estimate. Even the lowest was over 300 times the level proposed for our next gene test.** Docetaxel is an example of a delayed warning. Its proposed gene test remains unchecked at the much lower levels. The chart shows one sample with one observation per time and concentration. Its quality check came from a related sample. These readings can be affected by the test itself. They cannot tell us that someone taking the drug would be harmed.

[See the 7 medicines with delayed warnings](https://difflabai.github.io/copd-perturb-gan/#clocknew) · [View all 211 comparisons](https://difflabai.github.io/copd-perturb-gan/#clockpair) · [Chart values](examples.csv)

## Did we close any gaps?

We recovered a time series at two levels for **282 medicines**. After the blood check, 211 still had two usable levels. **109 of those lacked enough results to decide in our original screen.** We can now check for a late problem with their cells. We still need the missing treatment evidence. The one-hour test had no repeated warning within the earlier blood estimate. These longer measurements covered different tests, so we cannot infer that time was the only difference.

**Riluzole had readings near both planned levels without a later warning. We still need both gene tests to compare the models. That makes it a useful research question. It doesn’t establish benefit for COPD.**

Four of 11 plans had both time series within a factor of 1.25 of the proposed levels. None of the four triggered a later warning nearby. Expanding the tolerance to twofold added two plans and one isolated warning for nilutamide.

## How much do we gain by waiting?

We tested predictions on 282 held medicines across all three searches. Combining the eight- and 16-hour readings lowered average squared error by 13–22% against using the 16-hour reading alone. Using the actual 24-hour measurement lowered it by 53–70%. Within our blood estimates the reductions were 6–8% and 46–61%. Neither final ParticleGAN model improved on the early readings.

[Medicine by medicine](medicines.csv) · [Remaining proposals](plans.csv) · [What repeated across samples?](RESULTS.md) · [Check the model comparison](MODELS.md) · [Data and methods](REPLAY.md) · [Return to the decision](../../../README.md)
