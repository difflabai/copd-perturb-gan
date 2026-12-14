"""Count concurrent changes on the same workbook row. See BREATHE.md."""

from estimates import binary, bounds
from trials import cli, load, save


def rules(t):
    distance = t.walk_post - t.walk
    impact = t.cat - t.cat_post
    breath = t.d12 - t.d12_post
    activity = t.mmrc - t.mmrc_post
    for cat in [0, 2, 3]:
        for d12, mmrc in [(0, 0), (3, 0), (6, 0), (0, 1), (3, 1)]:
            if not cat and not d12 and not mmrc:
                continue
            keep = t.extra.notna()
            possible = keep.copy()
            label = []
            if cat:
                keep &= (distance >= 30) & (impact >= cat)
                possible &= t.cat >= cat
                label.extend(["walk30", f"cat{cat}"])
            if d12:
                keep &= breath >= d12
                possible &= t.d12 >= d12
                label.append(f"d12_{d12}")
            if mmrc:
                keep &= activity >= mmrc
                possible &= t.mmrc >= mmrc
                label.append("mmrc")
            if (keep & ~possible).any():
                raise ValueError("Improved beyond a scale's minimum")
            yield "+".join(label), keep, possible


def comparisons(t):
    results = []
    for name, sub in [("complete", t), ("ratio_below_70", t[t.ratio < 70])]:
        a = sub.extra.eq(1)
        for key, hit, possible in rules(sub):
            stats = (
                int(hit[a].sum()),
                int(a.sum()),
                int(hit[~a].sum()),
                int((~a).sum()),
            )
            rows = (
                bounds("acbt", key, *stats)
                if name == "complete"
                else [
                    dict(
                        trial="acbt",
                        endpoint=key,
                        missing="available",
                        **binary(*stats),
                    )
                ]
            )
            for row in rows:
                results.append(
                    dict(
                        sample=name,
                        **row,
                        extra_room_at_baseline=int(possible[a].sum()),
                        control_room_at_baseline=int(possible[~a].sum()),
                    )
                )
    return results


def check(t):
    hit_25 = (t.walk_post - t.walk >= 25) & (t.cat - t.cat_post >= 2)
    hit_30 = (t.walk_post - t.walk >= 30) & (t.cat - t.cat_post >= 2)
    if not hit_25.equals(hit_30):
        raise ValueError("Walk cutoffs give different responders")
    counts = {
        k: tuple(int(v[t.extra.eq(a)].sum()) for a in (1, 0)) for k, v, _ in rules(t)
    }
    for key, n in {
        "walk30+cat2": (17, 4),
        "d12_3": (17, 6),
        "d12_6": (1, 0),
        "mmrc": (10, 10),
    }.items():
        if counts[key] != n:
            raise ValueError(key)


if __name__ == "__main__":
    args = cli(__doc__)
    t = load(args.folder, "acbt")
    check(t)
    save("concurrent", comparisons(t), args.write)
