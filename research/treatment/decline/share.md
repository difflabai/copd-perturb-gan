# Private question for the longitudinal COPD investigators

**Could a locked bronchial score predict FEV1 decline in a second cohort?**

Your [longitudinal study](https://thorax.bmj.com/content/77/1/31) made a useful check possible. We reanalyzed the 134 baseline bronchial brushings in GSE37147. We selected genes and tuned shrinkage within training participants. We did not use the published 171 genes as a fixed feature list.

The full RNA model reduced held-out mean squared error by 5.6% over clinical linear regression and only 0.05% over a clinical forest. A secondary model using 100 genes per training set improved on the forest by 4.0%. Prediction was worse than the clinical forest when we trained on current smokers and held out former smokers. Both RNA scores moved in the same direction on fluticasone in paired GLUCOLD biopsies at six months, with intervals including zero.

Would it be possible to evaluate these frozen scores against the individual follow-up slopes in GLUCOLD, or another cohort, on your side? An aggregate comparison of prediction error with and without RNA would be helpful, with treatment assignment and smoking history accounted for where available. No individual records would need to leave your team. We would keep that prognostic question separate from any effect of treatment.

[Design](PROTOCOL.md) · [Full RNA weights](mean_weights.csv) · [Mean weights from training-specific selections](selection.csv) · [Analysis and limitations](FOLLOWUP.md)
