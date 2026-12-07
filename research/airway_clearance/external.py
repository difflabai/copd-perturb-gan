"""Score frozen forecasts against change statistics in a separate COPD cohort."""

import argparse
import hashlib
import itertools
import json
from pathlib import Path
from urllib.request import urlopen

import numpy as np
from scipy.stats import norm, t

ROOT = Path(__file__).resolve().parent
URL = "https://www.dovepress.com/get_supplementary_file.php?f=219480.doc"
DIGEST = "ece6c20caef9d97535c36b1a7bf020ebfaa61e181712aec83bc934234b5d45c8"


def extract(path):
    if not path.exists():
        with urlopen(URL, timeout=25) as r:
            path.write_bytes(r.read())
    payload = path.read_bytes()
    assert hashlib.sha256(payload).hexdigest() == DIGEST

    def section(start, n):
        # These portions of the published Word tables use UTF-16LE cell delimiters.
        pos = payload.index(start.encode("utf-16-le"))
        return payload[pos : pos + n].decode("utf-16-le").split("\x07")

    cells = section("Table S.2: Correlations", 1100)
    k = cells.index("∆ LCQ (n=45)")
    assert "∆ CAT" in cells[:k]
    correlation = float(cells[k + 5].removeprefix("r="))
    cells = section("Table S.3: Patient-reported", 1500)
    assert cells[cells.index("∆ CAT") + 1] == "∆ SGRQ"
    assert cells[cells.index("≥2") :][:8] == [
        "≥2",
        "<2",
        "≥2",
        "<2",
        "≥2",
        "<2",
        "≥4",
        "<4",
    ]
    n = cells.index("n, (%)")
    d = cells.index("∆")
    count = [int(v.split()[0]) for v in cells[n + 5 : n + 7]]
    data = np.array([v.split("±") for v in cells[d + 5 : d + 7]], dtype=float)
    return np.array(count), data[:, 0], data[:, 1], correlation


def evaluate(path):
    n, y, sd, r = extract(path)
    weights = n / n.sum()
    frozen = json.loads((ROOT / "group_forecasts.json").read_text())["means"]
    uk = json.loads((ROOT / "uk_transfer.json").read_text())
    within = ((n - 1) * sd**2).sum() / n.sum()
    models = {}
    for name, p in frozen.items():
        pred = np.array(p)
        err = pred - y
        other = np.array(frozen["pooled"])
        # The paired difference in squared loss is linear in each group mean.
        terms = (2 * weights * (other - pred) * sd) ** 2 / n
        se = np.sqrt(terms.sum())
        difference = np.average(err**2 - (other - y) ** 2, weights=weights)
        delta = (
            0
            if se == 0
            else t.ppf(0.975, terms.sum() ** 2 / np.sum(terms**2 / (n - 1))) * se
        )
        worst = (abs(err) + 0.05) ** 2
        best = np.maximum(abs(err) - 0.05, 0) ** 2
        models[name] = {
            "weighted_mean_score": float(weights @ err**2),
            "equal_group_score": float(np.mean(err**2)),
            "individual_mse_from_moments": float(weights @ err**2 + within),
            "mean_score_rounding_range": [
                float(weights @ best),
                float(weights @ worst),
            ],
            "difference_vs_pooled": float(difference),
            "approx_95_vs_pooled": [
                float(difference - delta),
                float(difference + delta),
            ],
        }
    winners = []
    for offset in itertools.product([-0.05, 0.05], repeat=2):
        actual = y + offset
        winners.append(
            min(frozen, key=lambda k: weights @ np.square(np.array(frozen[k]) - actual))
        )
    zdiff = np.arctanh(uk["pearson"]) - np.arctanh(r)
    return {
        "group_n": n.tolist(),
        "observed_lcq_means": y.tolist(),
        "observed_lcq_sd": sd.tolist(),
        "external_pearson": r,
        "external_pearson_95": np.tanh(
            np.arctanh(r) + np.array([-1, 1]) * 1.96 / np.sqrt(n.sum() - 3)
        ).tolist(),
        "fisher_two_sample_p": float(
            2 * norm.sf(abs(zdiff) / np.sqrt(1 / (uk["n"] - 3) + 1 / (n.sum() - 3)))
        ),
        "models": models,
        "winners_at_rounding_corners": winners,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("supplement", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    path = ROOT / "external.json"
    data = json.dumps(evaluate(args.supplement), indent=2, allow_nan=False) + "\n"
    if args.write:
        path.write_text(data)
    else:
        assert path.read_text() == data
