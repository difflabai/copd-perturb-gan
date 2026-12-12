"""Fail closed on a changed release or binary."""

import unittest

from verify_wheel import RELEASE, WHEEL_SHA256, published


class Release(unittest.TestCase):
    def test_release(self):
        record = {
            "packagetype": "bdist_wheel",
            "yanked": False,
            "digests": {"sha256": WHEEL_SHA256},
        }
        data = {"info": {"version": RELEASE}, "urls": [record]}
        self.assertEqual(published(data), RELEASE)
        for edit in [
            {"yanked": True},
            {"digests": {"sha256": "0" * 64}},
            {"packagetype": "sdist"},
        ]:
            with self.assertRaises(ValueError):
                published(dict(data, urls=[{**record, **edit}]))
        with self.assertRaises(ValueError):
            published(dict(data, info={"version": "new"}))
        with self.assertRaises(ValueError):
            published(dict(data, urls=[record, record]))
