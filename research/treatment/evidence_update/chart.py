"""Draw paired risks from people with events in the two original arms."""

from math import hypot, isclose, sqrt
from statistics import NormalDist

from charts import BLUE, MUTED, PALE, SLATE, Chart, box, read, text

DATE = "24 December 2026"
SOURCE = "evidence_update/events.csv"


SLUG = "flare-ups"
TOPIC = "COPD · Treatment evidence"
LINK = "How many people had flare-ups or serious side effects?"
TITLE = "COPD outcomes over one year"
SUBTITLE = "Share of people affected in the MACRO trial"
LIMIT = 0.8
GROUPS = {
    ("macro", "any_flare"): ("At least one treated flare-up", "Azithromycin"),
    ("macro", "serious"): ("At least one serious adverse event", "Azithromycin"),
}


def wilson(x, n):
    if not 0 <= x <= n or n <= 0:
        raise ValueError("Invalid number of people")
    p = x / n
    z = NormalDist().inv_cdf(0.975)
    center = (x + z * z / 2) / (n + z * z)
    width = z * sqrt(x * (1 - p) + z * z / 4) / (n + z * z)
    return p, max(0, center - width), min(1, center + width)


def measures(r):
    x, n, y, m = (int(r[k]) for k in ("treated", "n_treated", "control", "n_control"))
    a, lo1, hi1 = wilson(x, n)
    b, lo2, hi2 = wilson(y, m)
    delta = a - b
    interval = (delta, delta - hypot(a - lo1, hi2 - b), delta + hypot(hi1 - a, b - lo2))
    for key, value in zip(
        ("difference_pp", "low_pp", "high_pp"), interval, strict=True
    ):
        if not isclose(float(r[key]), 100 * value, abs_tol=1e-9):
            raise ValueError("Counts disagree with the published interval")
    return (a, b), (f"{x:,}/{n:,}", f"{y:,}/{m:,}"), tuple(100 * t for t in interval)


def signed(x):
    return f"{x:+.2f}".replace("-", "−")


def render(data):
    if [(r["study"], r["endpoint"]) for r in data] != list(GROUPS):
        raise ValueError("Missing, swapped or unexpected endpoint")
    marks, rows = [], []
    for j, (r, (label, drug)) in enumerate(zip(data, GROUPS.values(), strict=True)):
        if r["active"] != drug or r["comparator"] != "Placebo":
            raise ValueError("Unexpected trial arm")
        rates, counts, (difference, low, high) = measures(r)
        y = 110 + j * 148
        marks.append(text(24, y, label, weight=700, size=20))
        for k, (name, risk, color) in enumerate(
            zip((drug, "Placebo"), rates, (BLUE, SLATE), strict=True)
        ):
            if risk > LIMIT:
                raise ValueError("Rate outside chart limits")
            baseline = y + 33 + 34 * k
            marks.extend(
                [
                    text(24, baseline, name, size=18, weight=600),
                    box(178, baseline - 14, 255, 14, PALE),
                    box(178, baseline - 14, 255 * risk / LIMIT, 14, color),
                    text(
                        516,
                        baseline,
                        f"{100 * risk:.2f}%",
                        anchor="end",
                        size=18,
                        weight=700,
                    ),
                ]
            )
        marks.append(
            text(
                24,
                y + 102,
                f"Difference per 100   {signed(difference)}   (95% interval {signed(low)} to {signed(high)})",
                size=17.5,
                fill=MUTED,
            )
        )
        rows.append(
            (
                f"{label} · {drug}",
                *counts,
                signed(difference),
                f"{signed(low)} to {signed(high)}",
            )
        )
    marks.append(box(24, 234, 492, 1, PALE))
    return Chart(
        TITLE,
        SUBTITLE,
        ("Outcome and drug", "Drug", "Placebo", "Per 100", "95% interval"),
        rows,
        marks,
        389,
        SOURCE,
    )


def chart():
    return render(read(SOURCE))
