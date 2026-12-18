"""Retry only after three failed example orders. Keep failed checkpoints separate."""

import json
import sys
from contextlib import contextmanager
from unittest.mock import patch

import numpy as np

from common import scope


def train_until_finished(propose, examples, seed, history):
    # Only called for the third, draw-ordered input. Never yield partial attempts.
    for j in range(len(examples)):
        values = {}
        entry = {"order": f"shift {j}" if j else "draw"}
        try:
            for step, x in propose(np.roll(examples, -j, axis=0), seed):
                values[step] = x
        except RuntimeError as exc:
            if not str(exc).startswith("Numerical failure at step "):
                raise
            entry.update(
                result=str(exc),
                completed=list(values),
                weights={str(k): v.tolist() for k, v in values.items()},
            )
            history.append(entry)
            if j == len(examples) - 1:
                raise
        else:
            if list(values) != [300, 750, 1200]:
                raise ValueError("Missing checkpoints")
            history.append({**entry, "result": "completed"})
            yield from values.items()
            return


@contextmanager
def retry(d, folder, replay):
    if replay:
        yield
        return
    import fixed

    sys.path.insert(0, str(scope(d) / "repurpose"))
    import search

    attempts = {}
    retries = {}
    emit = fixed.emit
    propose = search.propose

    def eligible(examples, seed):
        attempts[seed] = attempts.get(seed, 0) + 1
        if attempts[seed] < 3:
            yield from propose(examples, seed)
            return
        if attempts[seed] != 3:
            raise ValueError("Unexpected order")
        retries[seed] = []
        yield from train_until_finished(propose, examples, seed, retries[seed])

    def record(path, value, check):
        if path.name.startswith("training_") and value["seed"] in retries:
            seed = value["seed"]
            if len(value["attempts"]) != 3 or value["attempts"][-1]["order"] != "draw":
                raise ValueError("Changed initial order")
            complete = value["attempts"][:2] + retries[seed]
            value = {**value, "attempts": complete}
            before = folder / f"exhausted_{seed}.json"
            if before.exists() and {**value, "attempts": complete[:3]} != json.loads(
                before.read_text()
            ):
                raise ValueError("Earlier numerical failures did not reproduce")
        emit(path, value, check)

    with patch.object(search, "propose", eligible), patch.object(fixed, "emit", record):
        yield
