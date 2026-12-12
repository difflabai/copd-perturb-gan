"""Check selected article numbers from ACBT Tables 1–2 and IMT Table 3."""

import numpy as np

from trials import cli, load, save


def compare(folder):
    a = load(folder, "acbt")
    b = load(folder, "imt")
    out = []
    for g in [1, 0]:
        x = a[a.extra == g]
        y = b[b.extra == g]
        delta = y.walk_post - y.walk
        checks = [
            ("acbt", "walk_before", x.walk.mean(), 310.36 if g else 301.54),
            ("acbt", "walk_after", x.walk_post.mean(), 364.30 if g else 335.77),
            ("acbt", "ratio_before", x.ratio.mean(), 65.79 if g else 59.41),
            ("acbt", "recorded_ratio_at_least_70", int((x.ratio >= 70).sum()), np.nan),
            (
                "acbt",
                "FEV_pct_predicted_unsuffixed_vs_baseline",
                x.predicted.mean(),
                75.64 if g else 66.14,
            ),
            ("acbt", "CAT_before", x.cat.mean(), 4.52 if g else 5.50),
            ("acbt", "CAT_after", x.cat_post.mean(), 2.56 if g else 4.35),
            ("imt", "walk_before", y.walk.mean(), 426.3 if g else 428.2),
            ("imt", "walk_after", y.walk_post.mean(), 468.6 if g else 457.9),
            ("imt", "walk_change", delta.mean(), 42.6 if g else 29.8),
            ("imt", "walk_change_sd", delta.std(ddof=1), 25.4 if g else 15.2),
        ]
        for key, metric, value, reported in checks:
            out.append(
                {
                    "study": key,
                    "extra": g,
                    "metric": metric,
                    "reconstructed": value,
                    "reported": reported,
                    "difference": value - reported,
                }
            )
    return out


if __name__ == "__main__":
    args = cli(__doc__)
    save("source_check", compare(args.folder), args.write)
