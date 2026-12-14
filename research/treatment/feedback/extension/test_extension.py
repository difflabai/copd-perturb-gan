"""Guard the division between nominations, biological responses and growth."""

import hashlib
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np
import pandas as pd
from results import GROWTH, indicators, locked, validate


class TransferChecks(unittest.TestCase):
    def setUp(self):
        self.frame = pd.DataFrame(
            {
                "warning": [True, False, False],
                "outcome": ["fail", "unknown", "pass"],
                "alp": [1.3, float("nan"), 1.1],
                "mts14": [0.65, 0.70, 0.95],
                "mts14_high_both": [0.69, 0.74, 0.98],
                "alp_low_both": [1.15, float("nan"), 1.01],
                "bound_low_both": ["fail", "unknown", "pass"],
                **{key: [np.nan, 0.8, 0.79] for key in GROWTH},
            }
        )

    def test_unmeasured_is_separate(self):
        m = indicators(self.frame, "osteo")
        for k in GROWTH:
            self.assertEqual(m[k + "_usable"].tolist(), [0, 1, 1])
            self.assertEqual(m[k + "_low"].tolist(), [0, 0, 1])
        self.assertEqual(m.missing_alp.tolist(), [0, 1, 0])
        self.assertEqual(m.unknown.tolist(), [0, 1, 0])
        self.assertEqual(m.hits.tolist(), [0, 0, 1])

    def test_discordance_depends_on_both_bounds(self):
        for col, value in [("mts14_high_both", 0.70), ("alp_low_both", 1.0)]:
            with self.subTest(col=col):
                self.assertEqual(
                    indicators(self.frame, "osteo").stable_discordance.sum(), 1
                )
                x = self.frame.copy()
                x.loc[0, col] = value
                m = indicators(x, "osteo")
                self.assertEqual(m.high_alp_low_mts.tolist(), [1, 0, 0])
                self.assertEqual(m.stable_discordance.sum(), 0)

    def test_unrecognized_labels_raise(self):
        for col in ["outcome", "warning"]:
            with self.assertRaises(ValueError):
                indicators(self.frame.assign(**{col: "?"}), "alz")

    def test_slots(self):
        a = np.arange(5)[None, :]
        validate(a, 5)
        for z in [a - 1, a + 1, a[:, :4], a.astype(float), a * 0, a[0], a[:0]]:
            with self.assertRaises(ValueError):
                validate(z, 5)

    def test_lock_requires_the_original_inputs(self):
        with TemporaryDirectory() as loc, patch("results.home", return_value=Path(loc)):
            r = Path(loc)
            manifest = r / "lock.json"
            manifest.write_text("{}")
            with self.assertRaisesRegex(ValueError, "manifest"):
                locked("copd")
            data = pd.DataFrame(
                {"cohort": ["added"], "index": [0], "inchi": ["x"], "id": ["a"]}
            )
            names = ["signals.csv.gz", "training.csv", "index.csv", "choices.csv.gz"]

            def seal():
                manifest.write_text(
                    json.dumps(
                        {
                            k: hashlib.sha256((r / k).read_bytes()).hexdigest()
                            for k in names
                        }
                    )
                )

            for name in names:
                data.to_csv(r / name, index=False)
            seal()
            lookup, _ = locked("copd")
            self.assertEqual(lookup.id.tolist(), ["a"])
            pd.concat([data, data]).to_csv(r / "index.csv", index=False)
            with self.assertRaisesRegex(ValueError, "changed"):
                locked("copd")
            seal()
            with self.assertRaisesRegex(ValueError, "Duplicate"):
                locked("copd")
