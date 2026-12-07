"""Check published arm counts and independently score each archived forecast."""

import argparse
import json
import re
import subprocess
import tempfile
from pathlib import Path
from urllib.request import Request, urlopen
from xml.etree import ElementTree as ET

import numpy as np
from score import ROOT, counts, load_observations

SOURCES = {
    "china.xml": "https://pmc-oa-opendata.s3.amazonaws.com/PMC11264824.1/PMC11264824.1.xml",
    "italy-latest.xml": "https://pmc-oa-opendata.s3.amazonaws.com/PMC7734463.2/PMC7734463.2.xml",
    "greece.med": "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id=39111544&retmode=xml",
    "renovate.pdf": "https://www.hcor.com.br/wp-content/uploads/2024/12/hcor-renovate-resultado-profissionais-saude.pdf",
}


def content(node):
    return " ".join("".join(node.itertext()).split())


def rows(root, ident):
    return [
        [content(c) for c in r]
        for r in root.findall(f".//table-wrap[@id='{ident}']//tr")
    ]


def starts(table, label):
    return next(r[1:3] for r in table if r[0] == label)


def verify_sources(cache):
    cache.mkdir(parents=True, exist_ok=True)
    for name, url in SOURCES.items():
        path = cache / name
        if not path.exists():
            with urlopen(
                Request(url, headers={"User-Agent": "research-reproduction/1.0"}),
                timeout=45,
            ) as r:
                path.write_bytes(r.read())
    observed = load_observations()
    x = ET.parse(cache / "china.xml")
    china = json.loads((ROOT / "sources/china.json").read_text())["groups"]
    assert [
        v.split()[0] for v in starts(rows(x, "Tab2"), "Intention-to-treat analysis")
    ] == [f"{r['events']}/{r['total']}" for r in china]
    assert starts(rows(x, "Tab3"), "Invasive ventilation") == ["16 (14.2)", "6 (5.4)"]
    assert starts(rows(x, "Tab5"), "Nasal facial skin breakdown, n (%)") == [
        "3 (2.7)",
        "10 (8.9)",
    ]
    it = rows(ET.parse(cache / "italy-latest.xml"), "Tab2")
    assert starts(it, "Switch to NIV or HFNT") == ["13 (32.5)", "3 (7.7)"]
    assert starts(it, "Switch to IMV") == ["1 (2.5)", "1 (2.6)"]
    assert starts(it, "In patients switching to NIV or HFNT or IMV") == [
        "5 (35.7)",
        "3 (75)",
    ]
    assert starts(
        it, "In patients switching to no support or with no treatment change"
    ) == ["9 (34.6)", "26 (74.3)"]
    g = content(ET.parse(cache / "greece.med").find(".//Abstract"))
    for a, n in counts(observed["greece"]):
        assert f"{a} out of {n}" in g

    def pdf(*args):
        return subprocess.check_output(
            ["pdftotext", *args, "-layout", str(cache / "renovate.pdf"), "-"], text=True
        )

    fig = pdf("-f", "10", "-l", "10").split("Post hoc analysis")[0]
    by_label = {
        "hypoxemia": "Nonimmunocompromised",
        "immunocompromised": "Immunocompromised",
        "pulmonary_edema": "Acute cardiogenic pulmonary edema",
        "covid": "Hypoxemic COVID-19",
        "copd": "Chronic obstructive pulmonary",
    }
    for key, group in observed["renovate"].items():
        line = next(
            line for line in fig.splitlines() if line.strip().startswith(by_label[key])
        )
        assert re.findall(r"(\d+/\d+)", line) == [f"{a}/{n}" for a, n in counts(group)]
    whole = pdf()
    assert "210/437 (48.1)" in whole
    assert re.search(r"1.48 \(0.67-3.09\)\s+0.549", whole)


def verify_scores():
    obs = load_observations()
    results = json.loads((ROOT / "scores.json").read_text())

    def direct(pair, prob):
        outcomes = np.concatenate([np.arange(n) < e for e, n in pair])
        pred = np.repeat(prob, pair[:, 1])
        return ((outcomes - pred) ** 2).mean()

    for step, analysis in results["independent"]["checkpoints"].items():
        for r in analysis.values():
            np.testing.assert_allclose(
                direct(counts(obs["greece"]), r["risk"]), r["brier"], atol=1e-14, rtol=0
            )
        overall = {}
        for key, fold in results["transport"]["folds"].items():
            arm = counts(obs["renovate"][key])[:1]
            for method, r in fold["checkpoints"][step].items():
                calculated = direct(arm, [r["high_flow_risk"]])
                np.testing.assert_allclose(calculated, r["brier"], atol=1e-14, rtol=0)
                overall.setdefault(method, []).extend([calculated] * arm[0, 1])
        for method, losses in overall.items():
            assert len(losses) == 883
            np.testing.assert_allclose(
                np.mean(losses),
                results["transport"]["weighted_brier"][step][method],
                atol=1e-14,
                rtol=0,
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path)
    cache = parser.parse_args().cache
    with tempfile.TemporaryDirectory() as tmp:
        verify_sources(cache or Path(tmp))
    verify_scores()
    print("Verified four published studies and all trial and syndrome Brier scores.")
