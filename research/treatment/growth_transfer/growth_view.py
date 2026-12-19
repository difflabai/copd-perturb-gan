"""Build the public comparison from scored lists and the frozen plan, with no remote calls."""

import argparse
import json
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE / "comparable"
DOC = HERE.parents[2] / "docs" / "growth-check"
DISEASES = {"copd": "COPD", "osteo": "Osteoporosis", "alz": "Alzheimer’s"}
URL = "https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/growth_transfer/"
REPO = {"copd": "copd", "alz": "alz", "osteo": "osteoporosis"}
PG = ["fitted ParticleGAN 1200 22", "fitted ParticleGAN 1200 251"]
RULES = {
    "Median": "One growth reading",
    "Curve": "Full growth curve",
    "Stack without generated": "Simple combination¹",
    PG[0]: "ParticleGAN run 1",
    PG[1]: "ParticleGAN run 2",
}
TESTS = {"NCI and CTRP": "NCI and CTRP", "Sanger": "Sanger 2", "GDSC1": "Sanger 1"}


def read(p):
    return pd.read_csv(p, low_memory=False, float_precision="round_trip")


def records(t):
    return json.loads(t.to_json(orient="records", double_precision=14))


def overview():
    a = read(ROOT / "results/by_question.csv")
    b = read(ROOT / "results/pairs.csv")
    y = read(HERE.parent / "measurement_plan/expanded/support.csv")
    q = a.merge(
        y[["disease", "key", "fixed_three", "all_query_lines"]],
        on=["disease", "key"],
        validate="1:1",
    )
    q = q.sort_values(["disease", "name"])
    views = []
    for item in records(q):
        k = item["key"]
        d = item["disease"]
        x = b[b.key.eq(k) & b.disease.eq(d) & b.source.notna()]
        item["readings"] = records(
            x[
                [
                    "source",
                    "low_test",
                    "high_test",
                    "low_ptc",
                    "high_ptc",
                    "low_line",
                    "high_line",
                    "ptc_pair",
                    "line_pair",
                    "both_in_range",
                    "both_lower",
                ]
            ]
        )
        views.append(item)
    if len(views) != 162 or q.ptc_pair.sum() != 19 or q.review.sum() != 8:
        raise ValueError("Update the coverage text")
    if set(q[q.still_open & q.fixed_three.ge(30)].name) != {
        "papaverine",
        "regorafenib",
    }:
        raise ValueError("Changed examples")
    if not q.high.le(q.peak).all():
        raise ValueError("Plan exceeds the original estimate")
    return views


def chart_data():
    base = ROOT / "source/results"
    s = read(base / "scores.csv.gz")
    p = read(base / "picks.csv.gz")
    charts = {}
    for k in TESTS:
        for panel in ["earlier", "matched"]:
            for scope in ["all", "within"]:

                def group(t):
                    return t[
                        (t.test == k)
                        & (t.panel == panel)
                        & (t.layout == "full")
                        & (t.scope == scope)
                        & t.method.isin(RULES)
                    ]

                x = group(s[s.percent.eq(100)])
                z = group(p)
                if len(x) != 5 or len(z) != 50 or x.unknown.any():
                    raise ValueError("Wrong coverage")
                item = x.iloc[0]
                lab = {
                    "drugs": int(item.drugs),
                    "warnings": int(item.warning_drugs),
                    "n": int(item.rows),
                    "rows": [],
                }
                for method, name in RULES.items():
                    y = x[x.method.eq(method)].iloc[0]
                    selection = z[z.method.eq(method)].sort_values("rank")
                    if (
                        y.hits != selection.warning.sum()
                        or selection.key.nunique() != 10
                    ):
                        raise ValueError("Wrong list")
                    lab["rows"].append(
                        {
                            "method": name,
                            "hits": int(y.hits),
                            "error": round(y.brier, 4),
                            "picks": records(
                                selection[
                                    [
                                        "name",
                                        "source",
                                        "prism_level",
                                        "level",
                                        "median",
                                        "ptc",
                                        "warning",
                                        "within",
                                    ]
                                ]
                            ),
                        }
                    )
                charts["/".join([k, panel, scope])] = lab
    return charts


def trace():
    t = read(ROOT / "source/results/scores.csv.gz")
    q = t[
        t.layout.eq("full")
        & t.panel.eq("earlier")
        & t.scope.eq("all")
        & t.method.isin([*PG, "Stack", "Curve"])
    ]
    cols = [
        "test",
        "method",
        "percent",
        "families",
        "drugs",
        "warning_drugs",
        "hits",
        "brier",
        "average_precision",
        "predicted_rate",
        "observed_rate",
    ]
    return q[cols]


def publish(path, text, check):
    if check:
        if not path.exists() or text != path.read_text():
            raise ValueError("Stale " + str(path))
    else:
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_text(text)


def build(check):
    questions = overview()
    charts = chart_data()
    data = dict(questions=questions, charts=charts, diseases=DISEASES)
    obj = json.dumps(
        data, ensure_ascii=False, allow_nan=False, separators=(",", ":")
    ).replace("<", "\\u003c")
    template = (HERE / "growth_view.html").read_text()
    page = template.replace("@@DATA@@", obj).replace("@@URL@@", URL)
    if page == template or "@@" in page:
        raise ValueError("Missing template slot")
    publish(DOC / "index.html", page, check)
    publish(
        DOC / "learning.csv", trace().to_csv(index=False, float_format="%.12g"), check
    )
    for name in ["by_question", "pairs", "agreement"]:
        publish(
            DOC / (name + ".csv"),
            (ROOT / "results" / (name + ".csv")).read_text(),
            check,
        )
    print(len(questions), "questions,", len(charts), "comparisons")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check", action="store_true")
    build(p.parse_args().check)
