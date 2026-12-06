"""Identify ranges of personal event prevention and harm from randomized arm risks."""

from scipy.stats import binomtest

from readout import TIMING, rows, write


def limits(a, c):
    if not 0 <= a <= 1 or not 0 <= c <= 1:
        raise ValueError("Expected probabilities")
    return dict(
        prevented_min=max(0.0, c - a),
        prevented_max=min(c, 1 - a),
        caused_min=max(0.0, a - c),
        caused_max=min(a, 1 - c),
    )


def from_counts(name, a, c, *, comparisons=2):
    active, control = [k / n for k, n in (a, c)]
    (al, ah), (cl, ch) = [
        binomtest(k, n).proportion_ci(1 - 0.05 / comparisons, method="exact")
        for k, n in (a, c)
    ]
    return dict(
        outcome=name,
        active=active,
        control=control,
        **limits(active, control),
        outer_prevented_min=max(0, cl - ah),
        outer_prevented_max=min(ch, 1 - al),
        outer_caused_min=max(0, al - ch),
        outer_caused_max=min(ah, 1 - cl),
    )


def endpoint_counts():
    return {
        r["setting"]: [
            (int(r[a + "_events"]), int(r[a + "_n"])) for a in ("active", "control")
        ]
        for r in rows(TIMING / "effects.csv")
    }


def main():
    write(
        "event_bounds.csv",
        [from_counts("Death by 12 months", *endpoint_counts()["HOT-HMV"])],
    )
    from event_time import analyze

    analyze()


if __name__ == "__main__":
    main()
