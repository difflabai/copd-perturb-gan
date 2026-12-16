"""Review boundaries and the published counts."""

import unittest

from guide import guide
from inventory import HOME, match, rows
from trials import check_pair, checked_review, coverage, summarize, unique


class TrialTests(unittest.TestCase):
    def test_words_and_other_names(self):
        words = {"a": {"melatonin"}, "b": {"ab"}, "c": {"foo bar"}}
        self.assertEqual(
            list(match([{"name": "melatonins", "type": "DRUG"}], words)), []
        )
        self.assertEqual(
            list(match([{"name": "melatonin", "type": "DEVICE"}], words)), []
        )
        self.assertEqual(
            list(
                match(
                    [
                        {
                            "name": "ab",
                            "type": "DRUG",
                            "otherNames": ["foo", "bar", "Melatonin 1"],
                        }
                    ],
                    words,
                )
            ),
            [("a", "alias", "melatonin")],
        )
        self.assertEqual(
            list(
                match(
                    [{"name": "foo-bar (additional ingredients)", "type": "DRUG"}],
                    words,
                )
            ),
            [("c", "name", "foo bar")],
        )

    def test_no_repeated_link(self):
        with self.assertRaises(ValueError):
            unique([{"k": "x"}, {"k": "x"}], ["k"])

    def test_both_groups_same_measure(self):
        link = {
            "design": "add-on",
            "population": "A",
            "question": "score",
            "trial": "n",
            "name": "x",
            "with_group": "T",
            "comparison_group": "P",
            "outcome": "2",
        }
        row = {
            "group": "T",
            "outcome": "2",
            "section": "1",
            "category": "1",
            "time": "week 4",
            "value": "0",
            "section_n": "1 Participants",
            "outcome_n": "9 Participants",
        }
        second = {**row, "group": "P"}
        check_pair(link, [row, second])
        for patch in [
            {"section": "2"},
            {"category": "2"},
            {"outcome": "3"},
            {"value": "NA"},
            {"value": ""},
            {"value": "NaN"},
            {"time": "at baseline"},
            {"section_n": "0 Participants"},
            {"group": "T"},
        ]:
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                check_pair(link, [row, {**second, **patch}])
        for patch in [
            {"with_group": "P"},
            {"design": "pooled"},
            {"design": "shared"},
            {"design": "alternative"},
        ]:
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                check_pair({**link, **patch}, [row, second])

    def test_review_totals(self):
        _, panel, links, by_key = checked_review()
        self.assertEqual(len(panel), 529)
        self.assertEqual(len(links), 189)
        self.assertEqual(len(by_key), 19)
        self.assertEqual(
            sum(int(r["condition_search"]) for r in rows(HOME / "search.csv")), 493
        )
        self.assertEqual(
            sum(int(r["primary"]) for r in rows(HOME / "records.csv")), 338
        )
        self.assertEqual(len({r["trial"] for r in links}), 148)
        self.assertEqual(len({r["trial"] for r in links if r["focus"] == "1"}), 7)
        judged = [r for r in links if r["counted"]]
        self.assertEqual(len(judged), 65)
        self.assertEqual(len({r["trial"] for r in judged}), 62)
        self.assertEqual(sum(r["design"] == "add-on" for r in judged), 23)
        self.assertEqual(sum(r["earlier"] == "0" for r in judged), 9)
        still_open = [r for r in judged if r["lab"] == "Too little data"]
        self.assertEqual(len({r["key"] for r in still_open}), 14)
        self.assertEqual(
            len({r["key"] for r in still_open if r["first_link"] == "1"}), 3
        )
        check = {r["method"]: r for r in coverage(panel, summarize(panel, by_key))}
        self.assertEqual(len(check), 35)
        self.assertEqual(check["Full medicine list"]["comparison"], 15)
        self.assertEqual(check["All distinct picks"]["medicines"], 97)
        self.assertEqual(check["All distinct picks"]["comparison"], 6)
        self.assertEqual(check["ParticleGAN"]["comparison"], 0)
        self.assertEqual(check["ParticleGAN repeat"]["comparison"], 1)
        self.assertEqual(check["CellGemma drug"]["comparison"], 1)
        self.assertEqual(check["Fingerprint"]["comparison"], 1)
        self.assertEqual((HOME / "GUIDE.md").read_bytes(), guide())

    def test_shared_background(self):
        _, _, links, _ = checked_review()
        inhaler = {r["name"]: r for r in links if r["trial"] == "NCT02465567"}
        self.assertEqual(len(inhaler), 2)
        self.assertEqual(len({x["with_group"] for x in inhaler.values()}), 1)
        self.assertEqual(len({x["comparison_group"] for x in inhaler.values()}), 2)
        both = {r["name"]: r["counted"] for r in links if r["trial"] == "NCT00355342"}
        self.assertEqual(both, {"salmeterol": 0, "fluticasone propionate": 1})
        scan = [
            r
            for r in rows(HOME / "measures.csv")
            if r["trial"] == "NCT02696564" and r["outcome"] == "1"
        ]
        self.assertEqual([r["value"] for r in scan], ["1.35", "0.66"])
        self.assertEqual(
            [r["outcome_n"] for r in scan], ["94 Participants", "99 Participants"]
        )


if __name__ == "__main__":
    unittest.main()
