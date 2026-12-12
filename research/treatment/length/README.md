# Does truncation explain the airway result?

**A larger token budget changed the rank of budesonide, but the [biopsy test](../bronchial/README.md) still failed.** Comparing the same measured budesonide change in eleven people, budesonide went from last to first. The lead over the strongest decoy was just 0.0034 (95% interval −0.0142 to 0.0146). A measured bronchial-cell direction matched the human change more closely than every prediction at both budgets.

The nine repeated batches used three emphysema profiles and three sampling seeds. All 72 texts kept their original 320-token prefixes. Of these, 68 still hit 8,192 tokens. The longer sequences contained a median of 2,907 recognized distinct genes. Of 278,214 recognized mentions, 153,938 were positive and 124,276 negative. Correct drug identification across seeds improved from 49/54 to 51/54. The profiles and seeds are shared. [Plan](PROTOCOL.md) · [Coverage](scores.csv) · [Retrieval](matches.csv)

## Paired disagreement persists

The table counts how often luteolin scored above daptomycin in the same batch. Higher scores align more closely with a shift toward the control state. The final two columns compare the 54 drug scores across budgets, with ranks calculated separately within each batch.

| Direction | Luteolin above daptomycin, 320 | At 8,192 | Signs preserved | Median Spearman |
| --- | ---: | ---: | ---: | ---: |
| GSE173896 | 0/9 | 0/9 | 35/54 | 0.77 |
| Adams | 9/9 | 9/9 | 36/54 | 0.83 |
| Saved Unified v17 | 6/9 | 8/9 | 47/54 | 0.77 |

The actual cohorts were unanimous in opposite directions at both budgets. None of the 54 longer responses had the desired sign on all three directions. This test used the six earlier compounds. The [separate growth study](../airway/README.md) used its original choices and evaluation rule. [Short predictions](../paired.csv) · [Long predictions](paired.csv) · [Rank checks](stability.csv) · [All six](summary.csv)

From this directory use the [research environment](../requirements.txt) and local access to the pinned model. Run `python -B length.py` to check the saved outputs. For a fresh run use `python -B length.py --generate --device cuda:0 --write` with an empty draws directory. For the paired human checks see [the replay instructions](../bronchial/README.md#audit-and-replay).
