"""Published PANTHEON curves and the five chemistry picks in the ENZO screen."""

from charts import bars, read


def people():
    source = "acetylcysteine/pantheon/burden.csv"
    (row,) = [r for r in read(source) if r["day"] == "360"]
    values = []
    for event in ("first", "second", "third"):
        gap = float(row[event + "_gap"])
        expected = float(row[event + "_placebo"]) - float(row[event + "_NAC"])
        if abs(gap - expected) > 1e-6:
            raise ValueError(f"Incorrect {event} flare-up difference")
        values.append(
            (event.title() + " flare-up", gap, f"{gap:.1f}", event != "first")
        )
    return bars(
        "Fewer flare-ups per 100 people",
        "Acetylcysteine vs placebo · day 360 estimates",
        source,
        ("Flare-up", "Estimated difference per 100"),
        values,
        maximum=12,
        label_width=157,
        footnote="PANTHEON · 482 per group · up to 3 attacks per person",
    )


def candidates():
    source = "airway/results.csv"
    picks = [
        r
        for r in read(source)
        if r["rule"] == "prior_growth"
        and r["omit_known"] == "False"
        and r["selected"] == "True"
    ]
    picks.sort(key=lambda r: int(r["rank"]))
    if [int(r["rank"]) for r in picks] != list(range(1, 6)) or any(
        float(r["um"]) != 5 for r in picks
    ):
        raise ValueError("Expected the first five chemistry picks at 5 µM")
    values = []
    for row in picks:
        value = float(row["z"])
        if row["hit"] != str(value > 1.96):
            raise ValueError(f"Unexpected growth label for {row['name']}")
        label = row["name"].replace(
            "5-Aza-2'-deoxycytidine", "5-Aza-2′-\ndeoxycytidine"
        )
        values.append(
            (label, value, f"{value:+.2f}".replace("-", "−"), row["hit"] == "True")
        )
    return bars(
        "Airway cell growth after four days",
        "Five picks by chemical similarity · 5 µM · one donor",
        source,
        ("Compound", "Growth score (Z)"),
        values,
        minimum=-0.5,
        maximum=3.5,
        threshold=1.96,
        label_width=156,
        footnote="Growth scores (Z) above the 1.96 line pass the check.",
    )
