"""Evaluate archived forecasts against external clinical cohorts."""
import argparse
import csv
import io
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read(name):
    with (ROOT / name).open(newline="") as source:
        return list(csv.DictReader(source))


def calculate():
    rates = read("../subgroups/rates.csv")
    clinical = {r["setting"]: r for r in read("cohorts.csv")}
    target = clinical["Soochow"]
    control = float(target["comparator_events_per_py"])
    observed = float(target["treated_events_per_py"])
    reported = float(target["adjusted_irr"])
    forecasts = next(r for r in read("../inputs/forecasts.csv") if r["drug"] == "Dupilumab")
    bounds = []
    for method in ("anchor", "no_effect", "gaussian", "empirical", "primary", "challenger"):
        rr = math.exp(-float(forecasts[method]))
        bounds.append((method,rr,rr))
    for trial in ("BOREAS", "NOTUS"):
        rr = []
        for group in ("FeNO >=20 ppb", "remainder"):
            cells = {r["arm"]: int(r["events"])/float(r["patient_years"]) for r in rates
                     if r["trial"] == trial and r["group"] == group}
            rr.append(cells["treated"]/cells["placebo"])
        # A standardized marginal rate ratio weights strata by comparator event burden.
        bounds.append((trial+" subgroup range",min(rr),max(rr)))
    comparisons = []
    for method, low, high in bounds:
        comparisons.append(dict(method=method, rr_low=low, rr_high=high,
                                projected_rate_low=low*control, projected_rate_high=high*control,
                                observed_rate=observed, observed_adjusted_irr=reported,
                                distance_to_observed_rate=max(low*control-observed, observed-high*control, 0),
                                intersects_adjusted_95ci=low<=float(target["upper95"]) and high>=float(target["lower95"])))
    return {"comparisons.csv": comparisons}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    for filename, rows in calculate().items():
        stream = io.StringIO(newline="")
        writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: f"{v:.9g}" if isinstance(v, float) else v for k, v in row.items()})
        result = stream.getvalue().encode()
        path = ROOT / filename
        if args.check:
            if path.read_bytes() != result:
                raise SystemExit(f"Output differs: {filename}")
        else:
            path.write_bytes(result)


if __name__ == "__main__":
    main()
