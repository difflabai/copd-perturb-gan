"""Trial selection and dose panel safeguards without using efficacy data."""

import unittest

import numpy as np
import pandas as pd

from infer_trials import cosine
from screen import criteria, endpoints
from trial_rank import order


class Tests(unittest.TestCase):
    def setUp(self):
        self.links = pd.DataFrame({"parent": ["A", "A"]})
        self.info = {
            "allocation": "RANDOMIZED",
            "interventionModel": "PARALLEL",
            "maskingInfo": {"masking": "DOUBLE"},
        }
        self.arms = [{"type": "EXPERIMENTAL"}, {"label": "placebo"}]
        self.x = {
            "hasResults": True,
            "protocolSection": {
                "designModule": {
                    "designInfo": self.info,
                    "enrollmentInfo": {"count": 80},
                    "studyType": "INTERVENTIONAL",
                },
                "armsInterventionsModule": {"armGroups": self.arms},
            },
        }

    def test_two_target_drug(self):
        self.assertEqual(criteria(self.x, self.links), ("review", 80, "DOUBLE"))
        self.links.iloc[1, 0] = "B"
        self.assertEqual(criteria(self.x, self.links)[0], "multiple_mapped_drugs")

    def test_no_unblinding(self):
        self.x["resultsSection"] = {}
        with self.assertRaises(ValueError):
            criteria(self.x, self.links)

    def test_three_arms(self):
        self.arms.append({"type": "EXPERIMENTAL"})
        self.assertEqual(criteria(self.x, self.links)[0], "arms")

    def test_mask(self):
        self.info["maskingInfo"]["masking"] = "SINGLE"
        self.assertEqual(criteria(self.x, self.links)[0], "masking")

    def test_broad_and_baseline_exceptions(self):
        self.assertEqual(endpoints("copd")["NCT02105948"], ("rate", 2))
        self.assertEqual(endpoints("alz")["NCT00930059"], ("cognition", 2))
        self.assertEqual(endpoints("alz")["NCT01428453"], ("cognition", 4))
        self.assertNotIn("NCT01495000", endpoints("osteo"))

    def test_same_target(self):
        t = pd.DataFrame({"parent": ["C", "B", "A"], "value": [0.1, 0.4, 0.4]})
        self.assertEqual(order(t, "value", 2), ["A", "B"])

    def test_cosine(self):
        u = np.array([1, 0])
        self.assertEqual(cosine(u, -u), -1)
        self.assertEqual(cosine(u * 0, u), 0)
        with self.assertRaises(ValueError):
            cosine(u, u * 0)
        with self.assertRaises(ValueError):
            cosine(u * np.nan, u)


if __name__ == "__main__":
    unittest.main()
