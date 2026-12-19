"""Count the training families supporting each earlier open medicine question."""

import argparse

import pandas as pd

import expanded_inputs as ei
import family_fit as prior
import family_panels as fp
import gemma_features as gf
from common import PINS, load, publish

COUNTS = ["both", "three_lines", "three_shared", "fixed_three", "all_query_lines"]


def count(r, g, family, cells):
    matched = fp.matched(g, r.low, r.high, 1).get((r.low, r.high), {})
    lines, members = fp.triple(family, matched, cells)

    def total(condition):
        return len({family[k] for k, v in matched.items() if condition(v)})

    stats = [
        total(lambda _: True),
        total(lambda v: len(v) >= 3),
        total(lambda v: len(v & cells) >= 3),
        len(members),
        total(lambda v: cells <= v),
    ]
    if (
        not cells
        or sorted(stats[:4], reverse=True) != stats[:4]
        or (len(cells) >= 3 and stats[-1] > stats[-2])
        or (len(cells) < 3 and (stats[-2] or stats[2]))
    ):
        raise ValueError("Invalid coverage")
    return dict(zip(COUNTS, stats, strict=True)), "|".join(lines)


def recount(d):
    added = ei.data(d)
    old = prior.full(d)
    original = load(prior.OUT / d / "lines.csv")
    more = ei.verify_lines(d, added)
    earlier = fp.grids(original)
    available = fp.grids(pd.concat([original, more], ignore_index=True))
    subjects = pd.concat([old, added], ignore_index=True)[
        ["key", "family", "fold"]
    ].drop_duplicates()
    if subjects.groupby("family").fold.nunique().max() > 1:
        raise ValueError("Split family")
    family = subjects.set_index("key", verify_integrity=True).family.to_dict()
    q = load(prior.OUT / d / "questions.csv")
    t = gf.references(d)
    query = fp.grids(t[t.comparison.eq(fp.PENDING)])
    if (
        not q.key.is_unique
        or set(query) != set(q.key)
        or set(q.family) & set(family.values())
    ):
        raise ValueError("Incorrect set of open questions")
    rows = []
    for r in q.itertuples(index=False):
        grid = query[r.key]
        cells = grid[r.low]
        if set(grid) != {r.low, r.high} or grid[r.high] != cells or len(cells) != r.n:
            raise ValueError("Different lines")
        before, _ = count(r, earlier, family, cells)
        after, panel = count(r, available, family, cells)
        if any(before[c] != getattr(r, c) or after[c] < before[c] for c in COUNTS):
            raise ValueError("Lost training families")
        rows.append(
            dict(
                disease=d,
                key=r.key,
                name=r.name,
                family=r.family,
                low=r.low,
                high=r.high,
                n=r.n,
                under_peak=r.under_peak,
                warning=r.warning,
                direct_open=r.direct_open,
                query="|".join(sorted(cells)),
                panel=panel,
                **{"old_" + k: v for k, v in before.items()},
                **after,
            )
        )
    return pd.DataFrame(rows)


def run(check=False):
    rows = pd.concat([recount(d) for d in PINS], ignore_index=True)
    if len(rows) != 162:
        raise ValueError("Lost an open question")
    publish(ei.OUT / "support.csv", rows, check)
    for d, t in rows.groupby("disease"):
        print(
            d,
            len(t),
            [
                (
                    int(
                        (
                            t["old_" + k].ge(fp.MINIMUM)
                            & (t.n.ge(3) if k == "all_query_lines" else True)
                        ).sum()
                    ),
                    int(
                        (
                            t[k].ge(fp.MINIMUM)
                            & (t.n.ge(3) if k == "all_query_lines" else True)
                        ).sum()
                    ),
                )
                for k in COUNTS
            ],
        )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check", action="store_true")
    run(p.parse_args().check)
