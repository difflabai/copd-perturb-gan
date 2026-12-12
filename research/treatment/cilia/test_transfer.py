"""Check the single-feature shrinkage against the clinical solver and test masking."""

import unittest

import numpy as np

import transfer as t


class TestValidation(unittest.TestCase):
    def test_direction_matches_fitted_grid(self):
        rng = np.random.default_rng(32)
        c = rng.normal(size=(45, 7))
        c[1:5, 0] = np.nan
        x = rng.normal(size=(45, 1))
        y = x * 0.3 + rng.normal(size=x.shape)
        n = 30
        train = np.arange(n)
        test = np.arange(n, len(c))
        pred, _, z = t.nested.splitgrid({"pg": x}, c, y, train, test)
        v = x - z @ (np.linalg.pinv(z[:n]) @ x[:n])
        v = v[n:, 0] / np.sqrt(np.mean(v[:n] ** 2))
        for j, p in enumerate(t.nested.PENALTIES):
            _, s = t.direction(x, c, y, train, p)
            np.testing.assert_allclose(
                pred["pg"][:, j, 0] - pred["clinical"][:, 0, 0], v * s, atol=1e-10
            )

    def test_unseen_y(self):
        rng = np.random.default_rng(43)
        c = rng.normal(size=(60, 3))
        data = {"pg": rng.normal(size=(60, 1))}
        y = rng.normal(size=(60, 1))
        tr = np.arange(48)
        te = np.arange(48, 60)
        labels = np.tile(np.arange(4), 15)
        a = t.nested.nested(data, c, y, tr, te, labels, 891)
        y[te] = 1e9
        b = t.nested.nested(data, c, y, tr, te, labels, 891)
        for left, right in zip(a[:2], b[:2], strict=True):
            for k, z in left.items():
                np.testing.assert_array_equal(z, right[k])


if __name__ == "__main__":
    unittest.main()
