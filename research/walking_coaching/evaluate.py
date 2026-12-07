"""Evaluate the opposite-arm forecasts against the linked trial figure."""

import argparse
import hashlib
import json

import numpy as np
from source import ARMS, ROOT, STATES, archive


def forecasts(held, tables):
    path = ROOT / "training" / f"{held}.json"
    raw = path.read_bytes()
    training = json.loads(raw)
    other = next(a for a in ARMS if a != held)
    source = np.asarray(tables[other]["links"])[:3, :3]
    if (
        training["held"] != held
        or training["training"] != other
        or training["total"] != source.sum(axis=1).tolist()
        or training["declines"] != source[:, 2].tolist()
    ):
        raise ValueError("Training inputs do not match opposite-arm outcomes")
    totals = source.sum(axis=1)
    events = source[:, 2]
    probs = {
        "overall": np.repeat(events.sum() / totals.sum(), 3),
        "category": events / totals,
        "prior_decline": np.array([0.0, 0.0, 1.0]),
    }
    for variant in ("primary", "challenger"):
        runs = []
        for seed in [22, 251]:
            record = json.loads(
                (ROOT / "fits" / f"{held}-{variant}-{seed}.json").read_text()
            )
            if record["training_sha256"] != hashlib.sha256(raw).hexdigest() or (
                record["held"],
                record["variant"],
                record["seed"],
                record["draws_per_state"],
            ) != (held, variant, seed, 4096):
                raise ValueError("Wrong fit for evaluation")
            runs.append(np.asarray(record["decline_draws"]) / 4096)
        probs[variant] = np.mean(runs, axis=0)
    return probs


def score(totals, events, missing, probs):
    flag = probs >= 0.3
    error = (events * (1 - probs) ** 2 + (totals - events) * probs**2).sum()
    return {
        "people": int(totals.sum()),
        "declines": int(events.sum()),
        "squared_error_sum": float(error),
        "brier": float(error / totals.sum()),
        "flagged": int(totals[flag].sum()),
        "declines_flagged": int(events[flag].sum()),
        "missing_flagged": int(missing[flag].sum()),
        "missing_unflagged": int(missing[~flag].sum()),
    }


def evaluate():
    tables = json.loads((ROOT / "transitions.json").read_text())
    by_arm = {}
    all_states = np.zeros((4, 4), dtype=int)
    for held in ARMS:
        tab = tables[held]
        counts = np.array(tab["links"])
        counts[:, 3] += tab["unlinked"]  # Unknown twelve-month outcome
        all_states += counts
        totals, events, missing = (
            counts[:3, :3].sum(axis=1),
            counts[:3, 2],
            counts[:3, 3],
        )
        by_arm[held] = {
            name: {
                "probabilities": probs.tolist(),
                **score(totals, events, missing, probs),
            }
            for name, probs in forecasts(held, tables).items()
        }
    overall = {}
    for name in by_arm["full"]:
        arms = [by_arm[a][name] for a in ARMS]
        n = sum(a["people"] for a in arms)
        ev = sum(a["declines"] for a in arms)
        found = sum(a["declines_flagged"] for a in arms)
        mflag = sum(a["missing_flagged"] for a in arms)
        mother = sum(a["missing_unflagged"] for a in arms)
        overall[name] = {
            "people": n,
            "brier": sum(a["squared_error_sum"] for a in arms) / n,
            "flagged": sum(a["flagged"] for a in arms),
            "declines": ev,
            "declines_flagged": found,
            "sensitivity": found / ev,
            "sensitivity_bounds_with_missing": [
                found / (ev + mother),
                (found + mflag) / (ev + mflag),
            ],
        }
    rates = {}
    for state, row in zip(STATES, all_states, strict=True):
        n, obs, miss = int(row.sum()), int(row[:3].sum()), int(row[3])
        rates[state] = {
            "people": n,
            "measured_at_twelve": obs,
            "improved": int(row[0]),
            "declines": int(row[2]),
            "unknown_at_twelve": miss,
            "decline_fraction_bounds": [float(row[2] / n), float((row[2] + miss) / n)],
        }
    primary = overall["primary"]
    advance = (
        primary["brier"] < min(overall[n]["brier"] for n in ["overall", "category"])
        and all(
            by_arm[a]["primary"]["declines_flagged"]
            >= 0.8 * by_arm[a]["primary"]["declines"]
            for a in ARMS
        )
        and primary["flagged"] < primary["people"]
    )
    return {
        "six_month_state": rates,
        "held_arm": by_arm,
        "pooled": overall,
        "primary_advances": advance,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    archive(ROOT / "results.json", evaluate(), parser.parse_args().write)
