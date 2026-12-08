"""Compare archived whole-trial predictions with published subgroup results."""
import argparse
import csv
import io
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
METHODS = ("anchor", "no_effect", "gaussian", "empirical", "primary", "challenger")


def read(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def forecasts():
    return {r["drug"]: {m: float(r[m]) for m in METHODS}
            for r in read(HERE.parent / "inputs/forecasts.csv")}


def calculate():
    data = read(HERE / "observed.csv")
    table = {(r["trial"], r["population"], r["arm"]): r for r in data}
    if len(table) != len(data):
        raise ValueError("duplicate subgroup record")
    rates, comparisons = [], []
    ratios = {}
    all_rates = {r["arm"]: int(r["events"])/float(r["patient_years"])
                 for r in data if r["trial"] == "BOREAS" and r["population"] == "all"}
    models = forecasts()["Dupilumab"]
    for trial in ("BOREAS", "NOTUS"):
        for group in ("FeNO >=20 ppb", "remainder"):
            arms = {}
            for arm in ("treated", "placebo"):
                high, all_patients = (table[trial, p, arm] for p in ("FeNO >=20 ppb", "all"))
                n, events, years = (float(high[k]) for k in ("n", "events", "patient_years"))
                if group == "remainder":
                    n = int(all_patients["n"])-n
                    events = int(all_patients["events"])-events
                    years = float(all_patients["patient_years"])-years
                if n <= 0 or events < 0 or years <= 0:
                    raise ValueError("inconsistent exposure or event totals")
                rate = events / years
                arms[arm] = rate
                rates.append(dict(trial=trial, group=group, arm=arm, n=int(n), events=int(events),
                                  patient_years=years, events_per_patient_year=rate))
            observed_ratio = arms["treated"]/arms["placebo"]
            ratios[trial, group] = observed_ratio
            if trial == "NOTUS":
                predicted = {m: math.exp(-effect) for m, effect in models.items()}
                predicted["BOREAS overall crude"] = all_rates["treated"]/all_rates["placebo"]
                predicted["BOREAS same subgroup crude"] = ratios["BOREAS", group]
                for method, rr in predicted.items():
                    observed = 100*(arms["placebo"]-arms["treated"])
                    projected = 100*arms["placebo"]*(1-rr)
                    comparisons.append(dict(group=group, method=method, observed_crude_rr=observed_ratio,
                                            predicted_rr=rr, observed_averted_per_100py=observed,
                                            predicted_averted_per_100py=projected,
                                            absolute_error_per_100py=abs(projected-observed)))
    return {"rates.csv": rates, "comparison.csv": comparisons}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    for name, rows in calculate().items():
        buffer = io.StringIO(newline="")
        writer = csv.DictWriter(buffer, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: f"{v:.8g}" if isinstance(v, float) else v for k, v in row.items()})
        target = HERE / name
        result = buffer.getvalue().encode()
        if args.check:
            if result != target.read_bytes():
                raise SystemExit(f"Output differs: {name}")
        else:
            target.write_bytes(result)


if __name__ == "__main__":
    main()
