import unittest

from verdict import decision, p_test


class Tests(unittest.TestCase):
    def test_strict(self):
        for x in ["0.049", "< 0.05", "=.0002", "≤0.01", "3e-6"]:
            self.assertIs(p_test(x), True)
        for x in [">.05", "0.050", ">= 0.3", "1"]:
            self.assertIs(p_test(x), False)
        for x in ["", "≤0.05", "<.1", ">0.03"]:
            self.assertIsNone(p_test(x))
        for x in ["not significant", "1.001", "-0.5", "<0", "nan"]:
            with self.assertRaises(ValueError):
                p_test(x)

    def test_order_and_scales(self):
        for scale, null in [("ratio", 1), ("difference", 0)]:
            for order in ["active", "placebo"]:
                for favors in ["higher", "lower"]:
                    for side in [-1, 1]:
                        x = null + side * 0.25
                        settings = {
                            "order": order,
                            "scale": scale,
                            "favors": favors,
                            "estimate": x,
                        }
                        success = (order == "active") == (
                            (favors == "higher") == (side == 1)
                        )
                        label = "pass" if success else "fail"
                        self.assertEqual(decision(**settings), "unknown")
                        self.assertEqual(
                            decision(**settings, two_sided_p="0.05"), "fail"
                        )
                        self.assertEqual(
                            decision(**settings, two_sided_p="0.02"), label
                        )
                        self.assertEqual(
                            decision(**settings, low=x - 0.1, high=x + 0.1), label
                        )
                        self.assertEqual(
                            decision(**settings, low=x - 0.25, high=x + 0.25), "fail"
                        )
                        self.assertEqual(
                            decision(
                                **settings, low=x - 0.1, high=x + 0.1, two_sided_p="0.7"
                            ),
                            "unknown",
                        )
                        self.assertEqual(
                            decision(**settings, two_sided_p="<.001", unresolved=True),
                            "unknown",
                        )

    def test_bad_contrast(self):
        for x, a, b in [
            ("", "1", "2"),
            (1, "", 2),
            (2, 1, 1.5),
            (1, "NaN", 2),
            (-1, "", ""),
        ]:
            with self.assertRaises(ValueError):
                decision(
                    favors="lower",
                    order="active",
                    scale="ratio",
                    estimate=x,
                    low=a,
                    high=b,
                )
        self.assertEqual(
            decision(
                favors="lower",
                order="active",
                scale="ratio",
                estimate="",
                two_sided_p=".02",
            ),
            "unknown",
        )
