"""Small checks of matched-patient inference, sign, and uncertainty."""

import unittest

import numpy as np
import pandas as pd

from sources import pairs
from validate import align, samples


class Analysis(unittest.TestCase):
    def test_pairs_do_not_mix_people(self):
        m = pd.DataFrame(
            {"id": [1, 2, 2, 1, 3], "time": [0, 1, 0, 1, 0], "arm": [1, 0, 0, 1, 0]},
            index=list("abcde"),
        )
        genes = pd.DataFrame({"g": [3, 12, 7, 1, 17]}, index=m.index)
        meta, d = pairs(m, genes, "time", 0, 1)
        self.assertEqual(meta.id.tolist(), [1, 2])
        self.assertEqual(d.g.tolist(), [-2, 5])
        self.assertEqual((samples(meta) @ d.to_numpy())[0, 0], -7)

    def test_stratification(self):
        w = samples(pd.DataFrame({"arm": [1, 1, 1, 3, 3, 0, 0]}))
        np.testing.assert_allclose(w[:, :3].sum(1), 3 / 5)
        np.testing.assert_allclose(w[:, 3:5].sum(1), 2 / 5)
        np.testing.assert_allclose(w[:, 5:].sum(1), -1)
        np.testing.assert_allclose(w[0], [0.2] * 5 + [-0.5] * 2)

    def test_gram_matches_full_cosine(self):
        rng = np.random.default_rng(43)
        x = rng.normal(size=(11, 130))
        y = rng.normal(size=(130, 7))
        w = samples(pd.DataFrame({"arm": [1] * 11}))[:23]
        obs = w @ x
        explicit = (obs / np.linalg.norm(obs, axis=1)[:, None]) @ (
            y / np.linalg.norm(y, axis=0)
        )
        np.testing.assert_allclose(align(w, x, y), explicit, atol=1e-14)


if __name__ == "__main__":
    unittest.main()
