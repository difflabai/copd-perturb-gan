"""Check the spelling grid against the independent airway analysis and toy contrasts."""

import unittest

import numpy as np
import pandas as pd

from iteration_scope import local_imports, require_local

with local_imports():
    import inhaler_reference_eval as ref
require_local(ref, ref.m)

# Centered and mutually orthogonal, matching the RNA normalization.
V = np.column_stack([np.eye(3), -np.eye(3)])


class Airway(unittest.TestCase):
    def test_ties_negative_and_exact_id(self):
        meta = ref.read(ref.ref.text.DATA)
        pairs = ref.buckets(meta)
        table = pd.DataFrame(index=meta.key, columns=range(6), dtype=float)
        for i, k in enumerate(ref.m.DRUGS):
            table.loc[meta.loc[meta.molecule == k, "key"]] = V[i]
        targets = {
            z: V[ref.m.DRUGS.index(drug)] for z, (_, _, drug) in ref.m.STUDIES.items()
        }
        for form, n in [("main", 343), ("equal", 2401)]:
            a, t = ref.winners(table, targets, pairs, form)
            self.assertTrue(t.all())
            self.assertEqual(a["both_positive_first"], n)
            self.assertTrue(a["stable"])
        b = ref.m.PRIMARY[0]
        targets[b] = -V[1] - V[2]
        a, t = ref.winners(table, targets, pairs, "main")
        self.assertEqual((a["both_first"], t.sum()), (343, 0))
        targets[b] = V[0] + V[1]
        self.assertEqual(ref.winners(table, targets, pairs, "main")[1].sum(), 0)
        with self.assertRaises(ValueError):
            ref.buckets(meta.iloc[1:])

    def test_grid_and_splits(self):
        ref.run(None, None, True)
        a = ref.read(ref.P / "joint.csv")
        b = ref.read(ref.P / "paired.csv")
        key = ["tissue", "panel", "position", "form"]
        self.assertEqual(len(a), len(ref.STATES) * len(ref.m.PANELS) * 7 * 4)
        self.assertFalse(a.duplicated(key).any())
        self.assertTrue(a.both_positive_first.le(a.both_first).all())
        self.assertTrue(a.stable.eq(a.frequency >= 0.8).all())
        self.assertEqual(len(b) * 4, len(a) * 3)
        self.assertTrue(
            (b.both + b.generated_only + b.control_only + b.neither == b["all"]).all()
        )
        c = b.merge(a, on=key, validate="1:1")
        self.assertTrue((c.both + c.control_only == c.both_positive_first).all())
        v = a.query(
            "tissue=='generated' and panel=='all' and position=='balanced' and form=='main'"
        ).iloc[0]
        self.assertEqual((v.both_first, v.both_positive_first), (81, 29))

    def test_paired_and_distances(self):
        t = np.array([True, True, False, False])
        u = np.array([True, False, True, False])
        self.assertEqual(
            ref.paired(t, u),
            {"all": 4, "both": 1, "generated_only": 1, "control_only": 1, "neither": 1},
        )
        with self.assertRaises(ValueError):
            ref.paired(t, u[:2])
        groups = ref.buckets(ref.read(ref.ref.text.DATA))
        table = pd.DataFrame(
            {
                k: V[i]
                for i, drug in enumerate(ref.m.DRUGS)
                for k in groups[drug, "main"]
            }
        ).T
        d, r = ref.distances(table, groups)
        self.assertEqual(sorted(t["n"] for t in d), [21] * 3 + [49] * 3)
        np.testing.assert_allclose(
            [r["within"], r["between"], r["ratio"]], [0, 1, 0], atol=1e-14
        )


if __name__ == "__main__":
    unittest.main()
