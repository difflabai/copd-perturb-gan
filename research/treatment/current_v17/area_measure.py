"""Read positions of the published airway markers. Nothing here estimates response in people."""

import argparse
import hashlib
import itertools
import subprocess
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image
from scipy.stats import rankdata, studentized_range

HERE = Path(__file__).resolve().parent
P = HERE / "area"
SCREEN = HERE.parent / "second_donor"
SUPPL = "joces-138-263487-s1.pdf"
G2 = "joces-138-263487-g2.jpg"
PEER = "joces-138-263487_review_history.pdf"
SHA = {
    SUPPL: "c67ef185185749eaac1c9b56794c5d7b9f545d7e616222bb590427b310131681",
    G2: "87bc601edfb8709ab2a1345f9223cfda2bfaf00a54d954851cbab0d86ade5402",
    PEER: "7b6f8584268c6a45931e7b1cd235c25972f7c111870ec230bb7175a99ec9b0d1",
    "area-000.jpg": "20e78a1a9aaac810a056b5ec020c1dfe5f3422a501ee89c9d522b5f0a42f4150",
    "area-001.jpg": "d7762eaec82aa7472173f7fc51f9c582af60aa85c11a79296f6617fb6416f516",
    "area-003.jpg": "f0d8cdd1ac96b8692065293acbc60ede9d9ce36758260168b9302dc748427ba8",
}
LABELS = [
    "Abacavir Sulfate",
    "Ceftazidime pentahydrate",
    "Chlorothiazide",
    "Dyclonine hydrochloride",
    "Ethinylestradiol",
    "Ezetimibe",
    "Leflunomide",
    "Luteolin",
    "Metolazone",
    "Nabumetone",
    "Oxfendazol",
    "Phenazopyridine hydrochloride",
    "Pinacidil",
    "Quetiapine hemifumarate",
    "Rabeprazole Sodium salt",
]
ANTIVIRALS = [
    LABELS[0],
    "Efavirenz",
    "Emtricitabine",
    "Lamivudine",
    "Nevirapine",
    "Tenofovir alafenamide fumarate",
    "Tenofovir disoproxil fumarate",
    "Zidovudine",
]
ROWS = [0, 6, 7, 9, 11, 14]
CENTERS = [
    (146, 223, 300, 377),
    (500, 577, 654),
    (777, 854, 931),
    (1053, 1130, 1207),
    (1329, 1406, 1483),
    (1606, 1683, 1760),
]
LEVELS = [(0, 1, 5, 10), (0, 1, 5), *((0, 5, 10),) * 4]
ABC_MASS = 286.33
REFERENCE = (6.02 / 12 * 1000 * 0.5 / ABC_MASS, 3 * 1000 * 0.5 / ABC_MASS)


def save(name, t, check):
    p = P / name
    b = t.to_csv(index=False, float_format="%.9g", lineterminator="\n").encode()
    if check:
        if b != p.read_bytes():
            raise ValueError("Changed " + name)
    else:
        P.mkdir(parents=True, exist_ok=True)
        p.write_bytes(b)


def read(path):
    return pd.read_csv(
        P / path, na_values=[""], keep_default_na=False, float_precision="round_trip"
    )


def checksum(path):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != SHA[path.name]:
            raise ValueError("Changed " + path.name)


def load(path):
    checksum(path)
    with Image.open(path) as im:
        return np.asarray(im.convert("RGB"), dtype=np.int16)


def ordinate(y, one=571.0, three=160.0, err=2.0):
    y = float(y)

    def at(x, a, b):
        return 1.0 + 2.0 * (a - x) / (a - b)

    choices = [
        at(y + i, one + j, three + k)
        for i, j, k in itertools.product([-err, err], repeat=3)
    ]
    return at(y, one, three), min(choices), max(choices)


def dark_lines(plot, x, required=46):
    mask = np.max(plot[:, x - 26 : x + 27], axis=2) < 78
    y = np.flatnonzero(mask[411:695].sum(1) >= required) + 411
    runs = np.split(y, np.flatnonzero(np.diff(y) > 1) + 1)
    if (
        len(runs) != 3
        or any(len(a) < 1 for a in runs)
        or len(runs[1]) <= max(len(runs[0]), len(runs[2]))
    ):
        raise ValueError("Check box at " + str(x))
    return [float(q.mean()) for q in runs[::-1]]


def boxes(plot, g2):
    rows = []
    for h, (i, xs, amts) in enumerate(zip(ROWS, CENTERS, LEVELS, strict=True)):
        for j, (x, a) in enumerate(zip(xs, amts, strict=True)):
            row = {
                "entry": LABELS[i],
                "feed_uM": a,
                "earlier_plot_uM": ([0, 5, 10][j] if h == 1 else a),
                "x": x,
                "bracket_0_at_p05": (h < 3 and a == 5),
                "donors": 5,
                "wells_per_condition_per_donor": 12,
            }
            marks = np.array(
                [dark_lines(plot, x, threshold) for threshold in [44, 46, 48]]
            )
            if np.ptp(marks, axis=0).max() > 1:
                raise ValueError("Inconsistent line")
            for name, y in zip(["lower", "center", "upper"], marks[1], strict=True):
                v, lo, hi = ordinate(y)
                row.update(
                    {name + "_y": y, name: v, name + "_lo": lo, name + "_hi": hi}
                )
            if h in [2, 3, 4]:
                xc = [172, 234, 295][h - 2] + 17 * j
                q = g2[703:740, xc - 5 : xc + 6].mean(axis=(1, 2))
                yy = q.argmin() + 703
                if q.min() > 47:
                    raise ValueError("Check Figure 2D line")
                row.update(fig2_x=xc, fig2_y=yy, fig2_center=1.0 + (725 - yy) / 59)
                if abs(row["center"] - row["fig2_center"]) > 0.04:
                    raise ValueError("Figure 2 differs")
            rows.append(row)
    t = pd.DataFrame(rows)
    if np.ptp(t[t.feed_uM == 0].center) > 0.02:
        raise ValueError("Changed controls")
    return t


def light(plot, kind):
    labels, first, step, inc, zero, tick, margin = {
        "S2A": (LABELS, 91.5, 131.15, 19.8, 482.7, 377.0, 7),
        "S2C": (ANTIVIRALS, 163, 238.18, 36.45, 866.65, 693.2, 14),
        "2A": (
            [LABELS[i] for i in [0, 4, 6, 7, 9, 11, 14]],
            73.0,
            91.7,
            14.27,
            346.1,
            311.5,
            5,
        ),
    }[kind]
    rows = []
    for i, name in enumerate(labels):
        for h, amt in enumerate([0.05, 0.1, 0.5, 1.0, 5.0, 10.0]):
            center = round(first + i * step + h * inc)
            a = plot[:, center - margin : center + margin + 1]
            # Even on bars crossed by dark donor markers most pixels share a hue.
            base = np.median(a[int(zero - 14) : int(zero - 4)], axis=(0, 1))
            diff = np.linalg.norm(255 - base)
            unit = (255 - base) / diff
            w = (255.0 - a) @ unit
            c = np.ptp(a, axis=2)

            # Find the first row with sustained colored evidence. Vary thresholds independently.
            def top(strength, w=w, c=c, diff=diff, base=base, center=center):
                signal = (w >= strength * diff) & (c >= max(8, 0.25 * np.ptp(base)))
                amount = signal.sum(1)
                valid = amount >= max(3, margin * 0.48)
                need = 2 if kind == "2A" else 3
                score = np.convolve(
                    valid.astype(int), np.ones(need, dtype=int), "valid"
                )
                start = int(zero - 3.35 * (zero - tick))
                match = np.flatnonzero(score[start : int(zero - 2)] == need)
                if not len(match):
                    raise ValueError(f"Missing {kind} {center}")
                return start + match[0]

            y = np.array([top(r) for r in [0.42, 0.55, 0.7]])
            manual = kind == "S2A" and i == 0 and amt == 1
            if manual and y[1] != 344:
                raise ValueError("Recheck occluded bar")
            use = 340 if manual else y[1]
            heights = 100 * (zero - y + 0.5) / (zero - tick)
            rows.append(
                {
                    "panel": kind,
                    "entry": name,
                    "amount_uM": amt,
                    "x": center,
                    "y": use,
                    "mask_y": y[1],
                    "manual": manual,
                    "lower_y": y.min(),
                    "upper_y": y.max(),
                    "bar": 100 * (zero - use + 0.5) / (zero - tick),
                    "spread": np.ptp(heights),
                }
            )
    return pd.DataFrame(rows)


def extract(source):
    checksum(source / SUPPL)
    checksum(source / PEER)
    main = load(source / G2)
    with tempfile.TemporaryDirectory() as root:
        folder = Path(root)
        subprocess.run(
            [
                "pdfimages",
                "-f",
                "2",
                "-l",
                "2",
                "-j",
                str(source / SUPPL),
                str(folder / "area"),
            ],
            check=True,
        )
        a, c, d = [load(folder / f"area-00{i}.jpg") for i in [0, 1, 3]]
    panel = boxes(d, main)
    bars = pd.concat(
        [light(a, "S2A"), light(c, "S2C"), light(main, "2A")], ignore_index=True
    )
    return panel, bars


def rank_bound(k, ties=False, divisor=1, n=5):
    """Enumerate sums of twice the rank gap. A donor is a block."""
    critical = studentized_range.ppf(1 - 0.05 / divisor, k, float("inf")) * np.sqrt(
        k * (k + 1) / (12 * n)
    )
    if ties:
        scores = rankdata(np.array(list(itertools.product(range(k), repeat=k))), axis=1)
        margins = np.unique(np.rint(2 * (scores[:, 1] - scores[:, 0])).astype(int))
    else:
        margins = [2 * (x - y) for x, y in itertools.permutations(range(k), 2)]
    choices = {(0, 0)}
    for _ in range(n):
        choices = {
            (diff + g, count + int(g > 0)) for diff, count in choices for g in margins
        }
    passes = [(v / (2 * n), c) for v, c in choices if v / (2 * n) > critical]
    return {
        "conditions": k,
        "donors": n,
        "ties_allowed": ties,
        "tests": divisor,
        "critical": critical,
        "smallest": min(v for v, c in passes) if passes else np.nan,
        "min_positive": min(c for _, c in passes) if passes else np.nan,
        "possible": bool(passes),
    }


def level(incoming, gel, reset):
    if incoming <= 0 or gel not in (0.0, 30.0):
        raise ValueError("Invalid feed")
    amounts = 50 * incoming * (np.ones(3) if reset else np.arange(1, 4))
    v = amounts / (gel + 65 + 50 * np.arange(1, 4))
    return {
        "gel_uL": gel,
        "previous": "lost before next addition" if reset else "retained",
        "d3": v[0],
        "d10": v[1],
        "d17": v[2],
        "mean_3_to_21": (v @ np.array([7, 7, 4])) / 18,
    }


def amounts(panel):
    rows = []
    for v in panel[panel.feed_uM.gt(0)].itertuples():
        names = [("published", v.feed_uM)]
        if v.earlier_plot_uM != v.feed_uM:
            names.append(("review figure", v.earlier_plot_uM))
        for basis, q in names:
            for copies in [1, 2] if v.entry == LABELS[0] else [1]:
                for gel, reset in itertools.product([0.0, 30.0], [False, True]):
                    rows.append(
                        dict(
                            entry=v.entry,
                            feed_uM=v.feed_uM,
                            label_source=basis,
                            reading_uM=q,
                            center=v.center,
                            parents=copies,
                            incoming_equiv=q * copies,
                            **level(q * copies, gel, reset),
                        )
                    )
    t = pd.DataFrame(rows)
    for name, ref in zip(["average", "peak"], REFERENCE, strict=True):
        t["free_serum_" + name] = np.where(t.entry == LABELS[0], ref, np.nan)
        t["well_mean_over_" + name] = t.mean_3_to_21 / t["free_serum_" + name]
    return t


def lines(t):
    """Compare the final figure annotations against the previous, complete source audit."""
    src = read(SCREEN / "all_signals.csv").set_index("entry", verify_integrity=True)
    if set(src.index) != set(LABELS):
        raise ValueError("Study roster changed")
    v = src.loc[LABELS].reset_index()

    def match(f, key="entry"):
        return read(SCREEN / f).set_index(key, verify_integrity=True)

    mapped = match("identity.csv", "name")
    enzyme = match("fresh_enzyme.csv")
    if not np.array_equal(v.entry.map(mapped.used), v.used):
        raise ValueError("Changed identity")
    v["earlier_key"] = v.entry.map(mapped.earlier_key).where(v.earlier)
    v["screen_key"] = v.entry.map(mapped.key).where(v.used)
    v["enzyme"] = v.entry.map(enzyme.call)
    ab = match("multiple.csv").loc[LABELS[0]]
    if (
        ab["copies"] != 2
        or ab["key"] != v.earlier_key[0]
        or str(ab["cids"]) != "441384"
    ):
        raise ValueError("Salt identity")
    v["cayman"] = [
        "",
        "",
        "",
        "",
        "",
        "",
        "14860",
        "10004161",
        "",
        "20251",
        "",
        "29683",
        "",
        "",
        "14939",
    ]
    u = t[t.feed_uM.eq(5)].set_index("entry", verify_integrity=True)
    if set(v.entry[v.increased_bronchosphere_area.notna()]) != set(u.index):
        raise ValueError("Missing organoid")
    np.testing.assert_array_equal(
        v.increased_bronchosphere_area.dropna().astype(bool), u.bracket_0_at_p05
    )
    for field in ["center", "lower", "upper", "earlier_plot_uM"]:
        v[field] = v.entry.map(u[field])
    p = read(HERE / "first/panel.csv").set_index("key", verify_integrity=True)
    scores = read(HERE / "first/scores.csv.gz")
    q = scores[~scores.reverse & scores.fraction.eq(1)].set_index(
        "key", verify_integrity=True
    )
    ready = v.earlier_key.isin(p.index)
    if ready.sum() != 9 or not q.index.equals(p.index):
        raise ValueError("Registry mismatch")
    a = p.loc[v.earlier_key[ready]]
    np.testing.assert_allclose(
        a[["growth1", "growth2"]], v.loc[ready, ["donor1", "donor2a"]], rtol=1.0e-10
    )
    picks = read(HERE / "first/followup_picks.csv.gz")
    for rule, name in [
        ("First score", "first"),
        ("ParticleGAN", "pg"),
        ("Without first / ParticleGAN", "no_first"),
    ]:
        ranks = (
            q.loc[a.index, [rule]]
            .reset_index()
            .sort_values([rule, "key"], ascending=[False, True])
            .key
        )
        ids = picks[picks.rule == rule].sort_values("position").key
        if not np.array_equal(ranks[:3].to_numpy(), ids.to_numpy()):
            raise ValueError("Changed first choices")
        v[name + "_rank"] = v.earlier_key.map(
            dict(zip(ranks, range(1, len(ranks) + 1), strict=True))
        )
    return v


def assemble(t, bars):
    matrix = bars.pivot(
        index=["entry", "amount_uM"], columns="panel", values="bar"
    ).reset_index()
    both = matrix["2A"].notna() & matrix["S2A"].notna()
    if both.sum() != 42 or (matrix["2A"] - matrix["S2A"]).abs().max() > 5:
        raise ValueError("Check repeated bars")
    if (len(bars), len(t), t.bracket_0_at_p05.sum()) != (180, 19, 3):
        raise ValueError("Different panel")
    v = lines(t)
    for name, rows in matrix.groupby("amount_uM"):
        v[f"light_{name:g}"] = v.entry.map(rows.set_index("entry")["S2A"])
    if not np.isfinite(v.filter(like="light_").values).all():
        raise ValueError("Missing bar")
    return [
        ("matches.csv", v),
        ("feed.csv", amounts(t)),
        (
            "ranks.csv",
            pd.DataFrame(
                [
                    rank_bound(k, h, d)
                    for k, h, d in itertools.product([3, 4], [False, True], [1, 6])
                ]
            ),
        ),
    ]


def run(source, check):
    if source:
        t, bars = extract(source)
        save("area.csv", t, check)
        save("light.csv", bars, check)
    elif not check:
        raise ValueError("Pass --source or --check")
    for path, value in assemble(read("area.csv"), read("light.csv")):
        save(path, value, check)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--source", type=Path)
    p.add_argument("--check", action="store_true")
    run(**vars(p.parse_args()))
