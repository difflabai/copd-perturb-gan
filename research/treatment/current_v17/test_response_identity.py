"""The fitted airway score, controller slot and omitted column must agree."""

import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd

import response_fit as f
from response_fit import b, m


class NamedInputs(unittest.TestCase):
    def test_axis_and_panel_identity(self):
        rng = np.random.default_rng(21)
        pairs = {k: rng.normal(size=(8, 2, 14)) for k in b.SOURCES}
        projections = {k: rng.normal(size=(14, 6)) for k in b.CORE}
        cell = {c: np.eye(8) for c in m.GEM}
        expected = {}
        for k in b.CORE:
            expected[k] = m.cosine(pairs[b.ALL].mean(1) @ projections[k])
        self.assertEqual(len({v.tobytes() for v in expected.values()}), 3)
        for order in (b.CORE, tuple(reversed(b.CORE))):
            with (
                patch.object(b, "CORE", order),
                patch.object(f.data, "structure", return_value=(np.eye(8), None)),
            ):
                kernels, _ = f.prepare("mean", None, ({}, pairs, projections), cell)
            for key in ("direct", "compressed", "ParticleGAN"):
                np.testing.assert_allclose(kernels["Six " + key], expected[key])
            for name in ("Panel", "A549", "Other"):
                np.testing.assert_allclose(
                    kernels[name + " RNA"], m.cosine(pairs[name].mean(1))
                )

    def test_language_inputs(self):
        rng = np.random.default_rng(61)
        drugs = pd.DataFrame({"key": ["a", "b", "c"]})
        tags = list(reversed(f.cr.cd.CONTEXTS))
        t = pd.DataFrame(
            [(x, k) for x in tags for k in ("blank", "a", "b", "c")],
            columns=["state", "key"],
        )
        bits = rng.normal(size=(len(t), 2, 9))
        with (
            patch.object(f.cr.cd, "CONTEXTS", tags),
            patch.object(f.cr, "unpack", lambda v: v),
        ):
            mats = f.readouts((drugs, t, bits))
        ref = bits[t.state.eq("reference"), 1]
        r = ref[1:] - ref[0]
        for key in tags:
            q = bits[t.state.eq(key), 1]
            y = q[1:] - q[0]
            if key != "reference":
                y -= r
            np.testing.assert_allclose(mats["CellGemma " + key], m.cosine(y))
        prefix = bits[t.state.eq("reference"), 0]
        np.testing.assert_allclose(mats["Drug text"], m.cosine(prefix[1:] - prefix[0]))

    def test_exact_mask(self):
        for arm, columns in [
            (m.FULL, []),
            (
                m.NO_CELL,
                [
                    "CellGemma " + k
                    for k in ("direct", "generated", "reference", "projected")
                ],
            ),
            (m.NO_GEN, ["Six ParticleGAN", "Panel ParticleGAN", "CellGemma generated"]),
        ]:
            x = np.ones((4, 16))
            for array in m.masked(x, x, arm):
                self.assertEqual(
                    {k for j, k in enumerate(m.FEATURES) if (array[:, j] == 0).all()},
                    set(columns),
                )
                self.assertEqual(array.sum(), 4 * (16 - len(columns)))
            self.assertTrue(x.all())


if __name__ == "__main__":
    unittest.main()
