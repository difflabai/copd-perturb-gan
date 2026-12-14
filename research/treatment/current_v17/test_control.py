"""Reject transplanted controls and replay the held trajectory endpoint."""

import unittest

import numpy as np
import torch

from refit import HERE, replay_control


class Control(unittest.TestCase):
    def setUp(self):
        torch.set_num_threads(1)
        with np.load(
            HERE.parent / "weights/fold0-primary-22.npz", allow_pickle=False
        ) as a:
            self.state = dict(a)
        with np.load(HERE / "fit/fold0-22.npz", allow_pickle=False) as b:
            self.expected = b["training_sha256"].item()

    def replay(self):
        return replay_control(self.state, 22, self.expected)

    def test_verified(self):
        self.replay()

    def test_changed_fit(self):
        for key, val in [
            ("native", True),
            ("release", "0.16.2"),
            ("seed", 251),
            ("space_sha256", "other fold"),
            ("formulation_sha256", "other recipe"),
            ("steps", [750, 1500, 2000]),
        ]:
            with self.subTest(key=key):
                old = self.state[key]
                self.state[key] = np.asarray(val)
                with self.assertRaises(ValueError):
                    self.replay()
                self.state[key] = old

    def test_changed_prediction(self):
        self.state["support_3000"][0, 0, 0] += 1
        with self.assertRaises(AssertionError):
            self.replay()


if __name__ == "__main__":
    unittest.main()
