"""Bound six-month response without a treatment-period pneumothorax in IMPACT."""

from decimal import Decimal, ROUND_HALF_UP

from calibrate import read, write


def responder_count(reported, n):
    quant = Decimal("0.1")
    matches = [
        k
        for k in range(n + 1)
        if (Decimal(100 * k) / n).quantize(quant, rounding=ROUND_HALF_UP)
        == Decimal(reported)
    ]
    if len(matches) != 1:
        raise ValueError("Published rounded percentage does not identify one count")
    return matches[0]


def main():
    data = read("response_margins.csv")
    rows = []
    for outcome in dict.fromkeys(r["outcome"] for r in data):
        row = dict(outcome=outcome)
        bounds = {}
        for group in (g for g in data if g["outcome"] == outcome):
            arm = group["arm"]
            n, assessed, harm = (
                int(group[k]) for k in ("randomized", "assessed", "early_pneumothorax")
            )
            if not (0 < assessed <= n and 0 <= harm <= n):
                raise ValueError("Invalid benefit or harm denominator")
            y = responder_count(group["responder_percent"], assessed)
            # Unknown benefit among omitted people and unknown overlap with early harm.
            lo = max(0, y - harm)
            hi = min(n - harm, y + n - assessed)
            bounds[arm] = (lo / n, hi / n)
            for k, v in dict(
                responders=y,
                assessed=assessed,
                randomized=n,
                early_harm=harm,
                responders_without_harm_min=lo,
                responders_without_harm_max=hi,
            ).items():
                row[arm + "_" + k] = v
        row["difference_min"] = bounds["active"][0] - bounds["control"][1]
        row["difference_max"] = bounds["active"][1] - bounds["control"][0]
        rows.append(row)
    write("clinical_bounds.csv", rows)


if __name__ == "__main__":
    main()
