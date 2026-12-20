"""Two distinct measurements per compound. Missing follow-up is shown explicitly."""

import argparse
import html
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[2] / "docs/airway-clusters.svg"
NAMES = [
    "Luteolin",
    "Abacavir sulfate",
    "Leflunomide",
    "Nabumetone",
    "Phenazopyridine",
    "Rabeprazole",
]
BLUE = "#123841"
TEAL = "#006453"


def records():
    t = pd.read_csv(HERE / "area/matches.csv")
    a = t[t.center.notna()].copy()
    if len(t) != 15 or len(a) != 6 or not a.repurchase_increased_growth.eq(1).all():
        raise ValueError("Wrong set")

    def short(s):
        return (
            s.replace(" Sulfate", " sulfate")
            .split(" hydrochloride")[0]
            .split(" Sodium salt")[0]
        )

    v = (
        a.assign(label=a.entry.map(short))
        .set_index("label", verify_integrity=True)
        .loc[NAMES]
    )
    rows = []
    for x, p, q in zip(
        v.index,
        v.increased_bronchosphere_area,
        v.increased_colony_formation,
        strict=True,
    ):

        def status(k):
            return "Unknown" if pd.isna(k) else {1.0: "Yes", 0.0: "No"}[k]

        rows.append([x, status(p), status(q)])
    if [x for x, y, z in rows if y == z == "Yes"] != ["Luteolin"] or sum(
        y == "Yes" for _, y, _ in rows
    ) != 3:
        raise ValueError("Changed compound results")
    return rows


def render():
    rows = records()
    desc = " ".join(
        f"{x}. Larger clusters, {y.lower()}. More colonies, {z.lower()}."
        for x, y, z in rows
    )
    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="636" height="649.5" viewBox="0 0 424 433" role="img" aria-labelledby="t d" font-family="Arial, Liberation Sans, sans-serif">',
        '<title id="t">Which compounds passed two airway tests?</title>',
        f'<desc id="d">{html.escape(desc)} Experiments used different drug amounts. No evidence of improved breathing here.</desc>',
        '<rect width="424" height="433" rx="12" fill="#f3f8f7"/>',
    ]

    def label(x, y, text, size=17, bold=False, c=BLUE, a="start"):
        out.append(
            f'<text x="{x}" y="{y}" text-anchor="{a}" fill="{c}" font-weight="{700 if bold else 400}" font-size="{size}">{html.escape(text)}</text>'
        )

    label(16, 31, "One compound passed both", 23, True)
    label(16, 55, "Two follow-up tests in human airway cells", 16)
    label(16, 100, "Compound", 16, True)
    for i, (a, b) in enumerate([("Larger", "clusters?"), ("More", "colonies?")]):
        x = 245 + i * 112
        label(x, 84, a, 16, True, a="middle")
        label(x, 102, b, 16, True, a="middle")
    for i, row in enumerate(rows):
        y = 112 + i * 39
        if not i:
            out.append(
                f'<rect x="8" y="{y}" width="408" height="37" rx="6" fill="#c6eee0"/>'
            )
        elif i:
            out.append(f'<path d="M16 {y - 1} H408" stroke="#c5dcd9"/>')
        label(16, y + 25, row[0], 18, not i, TEAL if not i else BLUE)
        for j, k in enumerate(row[1:]):
            label(
                245 + j * 112,
                y + 25,
                k,
                17,
                k == "Yes",
                TEAL if k == "Yes" else "#435d62",
                "middle",
            )
    out.append('<path d="M16 347 H408" stroke="#93b9b8"/>')
    label(16, 370, "The tests used different drug levels.", 17, True)
    label(16, 393, "No means the test found no clear increase.", 16)
    label(16, 415, "Unknown means we lack a result.", 16)
    return ("\n".join(out) + "\n</svg>\n").encode()


def run(check):
    data = render()
    if check:
        if data != OUT.read_bytes():
            raise ValueError("Stale chart")
    else:
        OUT.write_bytes(data)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--check", action="store_true")
    run(**vars(p.parse_args()))
