"""Offline checks for inputs, family separation, math and the three freezes."""

import json
import os
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

from choices import DISPLAY, ROUND, order
from kernels import cosine, families, neighbors, ridge
from panels import Study, target
from profiles import DMSO, match, transform


class KernelTests(unittest.TestCase):
    def test_fractional_neighbors(self):
        x = np.array([[4, 3, 3, 3, -1], [0, 0, 0, 0, 0]])
        np.testing.assert_allclose(
            neighbors(x), [[1 / 3, 2 / 9, 2 / 9, 2 / 9, 0], [0.2] * 5]
        )

    def test_families_are_transitive(self):
        keys = ["A" * 14 + "x", "A" * 14 + "y", "B", "C", "D", "E"]
        sim = np.eye(6)
        sim[1, 2] = sim[2, 1] = 0.50
        g = families(keys, sim, ["", "", "cycle", "cycle", "", ""])
        self.assertEqual(list(g), ["A" * 14] * 4 + ["D", "E"])

    def test_zero_image(self):
        x = np.array([[0.0, 0.0], [0.0, 3.0], [0.0, -3.0]])
        np.testing.assert_allclose(cosine(x), [[0, 0, 0], [0, 1, -1], [0, -1, 1]])

    def test_against_primal_solution(self):
        rng = np.random.default_rng(51)
        x = rng.normal(9, 3, (12, 7))
        y = rng.normal(-3, 4, (12, 6))
        q = rng.normal(80, 3, (3, 7))
        centered = x - x.mean(0)
        w = np.linalg.solve(
            centered.T @ centered + np.eye(7), centered.T @ (y - y.mean(0))
        )
        expected = (q - x.mean(0)) @ w + y.mean(0)
        np.testing.assert_allclose(ridge(x @ x.T, q @ x.T) @ y, expected, atol=1e-10)

    def test_endpoints(self):
        score, dose = target("copd", np.array([[2, 1], [0, 1], [0.5, 0.5]]))
        np.testing.assert_allclose(score, [2, 1, 0.5])
        np.testing.assert_allclose(dose, [0.5, 5, 0.5])
        score, _ = target(
            "alz", np.array([[1.1, 1, 1, 0.71, 1, 1], [0.3, 1, 1, 1, 1, 1]])
        )
        np.testing.assert_allclose(score, [-0.09, 0])
        np.testing.assert_allclose(target("osteo", np.array([[0.6]]))[0], [-0.6])


class InputTests(unittest.TestCase):
    def test_unresolved_isomers_do_not_collapse(self):
        lib = pd.DataFrame(
            {
                "Metadata_InChIKey": ["A" * 14 + "-UHFFFAOYSA-N"],
                "Metadata_JCP2022": ["X"],
            }
        )
        q = pd.DataFrame(
            {
                "key": ["A" * 14 + "-1234", "A" * 14 + "-1235", ""],
                "excluded": ["", "", "unknown"],
            }
        )
        m = match(q, lib)
        self.assertEqual(
            m.excluded.tolist(), ["stereochemical conflict"] * 2 + ["unknown"]
        )
        self.assertEqual(match(q.iloc[[0]], lib).iloc[0]["match"], "connectivity")

    def test_block_and_well_filters(self):
        t = pd.DataFrame(
            [
                ["one", "a", "1", DMSO, 2, 0],
                ["one", "a", "2", DMSO, 4, 0],
                ["one", "a", "3", "test", 3, 2],
                ["one", "a", "4", "test", 3, 3],
                ["two", "a", "5", "test", 7, 8],  # wrong source, no control
                ["one", "b", "6", "test", 6, 4],  # plate lacks control
                ["one", "a", "7", "test", 7, np.inf],
                ["one", "a", "8", "single", 3, 4],
            ],
            columns=["source", "plate", "well", "jump", "x", "y"],
        )
        info, v, w = transform(t, ["x", "y"])
        self.assertEqual(v.jump.tolist(), ["test"])
        np.testing.assert_allclose(v[["x", "y"]].to_numpy(), [[0, 2.5]])
        self.assertEqual(info.iloc[0].cosine, 1)
        self.assertEqual(info.iloc[0].wells, 2)
        self.assertEqual(w.controls.min(), 2)


class IntegrationTests(unittest.TestCase):
    def programs(self):
        for name, variable in [
            ("copd", "AIRWAY"),
            ("osteo", "BONE"),
            ("alz", "NEURON"),
        ]:
            root = (
                Path(__file__).resolve().parents[3]
                if name == "copd"
                else os.environ.get(variable)
            )
            if root:
                yield Study.load(name, Path(root) / "research/treatment/morphology")

    def test_remove_entire_family(self):
        for s in self.programs():
            panel = s.panel
            self.assertEqual(
                s.test.sum(), {"copd": 62, "osteo": 50, "alz": 133}[s.disease]
            )
            eligible = np.flatnonzero(s.test)
            group = max(
                set(panel.group[eligible]),
                key=lambda g: ((panel.group[eligible] == g).sum(), g),
            )
            subset = (panel.group == group) & s.test
            corrupt = s.y.copy()
            corrupt[(panel.group == group) | ~s.available] = 1e6
            for frac, drop in [(1, False), (0.5, False), (0.25, False), (1, True)]:
                a = panel.predict(s.y, s.available, subset, frac, 0, drop)[0]
                b = panel.predict(corrupt, s.available, subset, frac, 0, drop)[0]
                np.testing.assert_equal(a, b)

    def test_frozen_choices_and_external_separation(self):
        for s in self.programs():
            if s.disease == "osteo":
                self.assertTrue(np.isnan(s.y[s.test]).all())
                self.assertEqual(s.available.sum(), 64)
            t = order(s)
            picks = json.loads(
                (s.folder.parents[1] / "rounds" / ROUND / "picks.json").read_text()
            )
            self.assertEqual(t.rule.nunique(), len(picks))
            for rule, g in t.groupby("rule"):
                self.assertEqual(g.key.nunique(), s.test.sum())
                self.assertEqual(g[g.selected].id.tolist(), picks[DISPLAY[rule]])
                self.assertEqual(g[g.selected].key.nunique(), 5)


if __name__ == "__main__":
    unittest.main()
