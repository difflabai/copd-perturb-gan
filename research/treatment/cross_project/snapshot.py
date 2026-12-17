"""Check the published three-disease snapshot. No network or extraction required."""

import argparse
import csv
import hashlib
import io
import subprocess
import sys
import tempfile
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

HERE = Path(__file__).resolve().parent
PUB = HERE.parents[2] / "docs" / "searches"
SOURCE = (
    "collect.py",
    "connect.py",
    "share.py",
    "models.py",
    "plot.py",
    "priorities.py",
    "margin.py",
)
WEB = (
    "compare.csv",
    "index.html",
    "remaining-drugs.csv",
    "comparisons-needed.csv",
    "lab-results.csv",
    "run-limits.csv",
    "margins.csv",
    "fewest-tests.csv",
)


def digest(x):
    return hashlib.sha256(x).hexdigest()


class Check(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.local = set()
        self.anchors = []
        self.results = 0
        self.tags = Counter()
        self.options = set()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            assert a["id"] not in self.ids, a["id"]
            self.ids.add(a["id"])
        if tag == "a":
            u = a["href"]
            if u.startswith("#"):
                self.local.add(u[1:])
            else:
                assert u in WEB or u.startswith("https://"), u
            if a.get("class") == "rowlink":
                self.anchors.append(u)
        if tag == "td" and "data-tags" in a:
            self.results += 1
            self.tags.update(a["data-tags"].split())
        if tag == "option" and a["value"]:
            self.options.add(a["value"])


def published(rebuild=False):
    with ZipFile(PUB / "three-searches.zip") as z:
        assert z.testzip() is None
        data = z.read("manifest.sha256").decode()
        rows = [s.split("  ", 1) for s in data.splitlines()]
        hashes = {p: v for v, p in rows}
        assert len(hashes) == len(rows) == len(z.namelist()) - 1
        assert set(z.namelist()) == hashes.keys() | {"manifest.sha256"}
        for p, sha in hashes.items():
            assert Path(p).name == p and digest(z.read(p)) == sha
            if p in SOURCE or p == "DECISIONS.md":
                assert z.read(p) == (HERE / p).read_bytes(), p
            if p in WEB:
                assert z.read(p) == (PUB / p).read_bytes(), p
        check = Check()
        check.feed(z.read("index.html").decode())
        assert check.local <= check.ids
        assert len([s for s in check.ids if s.startswith("CHEMBL")]) == 593
        records = list(csv.DictReader(io.StringIO(z.read("compare.csv").decode())))
        assert check.results == len(records) == 1051
        assert sorted(check.anchors) == sorted(r["link"] for r in records)
        assert Counter(t for r in records for t in r["filters"].split()) == {
            t: check.tags[t] for t in {x for r in records for x in r["filters"].split()}
        }
        assert (
            check.tags["fits"] == 32
            and check.tags["fresh"] == 6
            and check.tags["gap"] == 710
            and check.tags["swap_gap"] == 2
            and check.tags["deciding"] == 46
            and check.tags["deciding_plan"] == 6
            and check.tags["confirmed_hit"] == 12
        )
        from priorities import CASES

        assert all(
            t in check.tags
            for t in check.options - {"copd", "osteo", "alz", *[c[0] for c in CASES]}
        )

        def table(name):
            return list(csv.DictReader(io.StringIO(z.read(name + ".csv").decode())))

        assert len(table("sources")) == 189
        assert [len(table(k)) for k in ("margins", "run-limits", "fewest-tests")] == [
            18,
            30,
            92,
        ]
        pairs = table("comparisons-needed")
        assert len(pairs) == len(table("lab-results")) == 15
        pending = table("remaining-drugs")
        assert len(pending) == 46 and len({r["key"] for r in pending}) == 45
        assert {(r["key"], r["disease"]) for r in pending} == {
            (r["key"], r["disease"])
            for r in records
            if "deciding" in r["filters"].split()
        }
        for row in pairs:
            assert sum(
                int(row[k]) for k in ["known_misses", "left_open", "right_open"]
            ) == 2 * (10 - int(row["shared"]))
            assert int(row["minimum"]) == -int(row["right_open"]) and int(
                row["maximum"]
            ) == int(row["left_open"])
            diff = [
                r
                for r in pending
                if row["disease"] == r["disease"]
                and row["comparison"] + "=" in r["affected_lists"]
            ]
            assert len(diff) == int(row["open_drugs"])
            assert sum(bool(r["support"]) for r in diff) == int(row["usable_plans"])
        assert "DECISIONS.md" in hashes
        print(len(hashes), "files,", len(records), "comparisons")
        if rebuild:
            with tempfile.TemporaryDirectory() as folder:
                for p in hashes:
                    (Path(folder) / p).write_bytes(z.read(p))
                for f in ("collect.py", "share.py", "models.py", "plot.py"):
                    subprocess.run([sys.executable, "-B", f], cwd=folder, check=True)
                for p, sha in hashes.items():
                    assert digest((Path(folder) / p).read_bytes()) == sha, p
                print("Rebuilt all tables, page and vector charts from pinned sources.")


def release(folder, stamp):
    """Package a prepared, reviewed snapshot with deterministic member timestamps."""
    assert folder.is_dir() and len(stamp) == 3
    files = sorted(
        p
        for p in folder.iterdir()
        if p.is_file() and p.suffix in {".py", ".md", ".png", ".csv", ".html", ".svg"}
    )
    names = {p.name for p in files}
    assert {p.name for p in files if p.suffix == ".py"} == set(SOURCE)
    assert (
        set(WEB)
        | {
            "DECISIONS.md",
            "MARGIN.md",
            "GUIDE.md",
            "README.md",
            "models.png",
            "comparison.png",
            "sources.csv",
        }
        <= names
    )
    for p in SOURCE:
        assert (folder / p).read_bytes() == (HERE / p).read_bytes(), p
    manifest = folder / "manifest.sha256"
    manifest.write_text("".join(f"{digest(p.read_bytes())}  {p.name}\n" for p in files))
    PUB.mkdir(exist_ok=True)
    with ZipFile(PUB / "three-searches.zip", "w") as z:
        for p in sorted(files + [manifest]):
            info = ZipInfo(p.name, (*stamp, 0, 0, 0))
            info.external_attr = 0o100644 << 16
            z.writestr(
                info, p.read_bytes(), compress_type=ZIP_DEFLATED, compresslevel=9
            )
    for p in WEB:
        (PUB / p).write_bytes((folder / p).read_bytes())


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--rebuild", action="store_true")
    p.add_argument("--publish-files", type=Path, metavar="REVIEWED_DIRECTORY")
    p.add_argument("--date", default="2026-12-17")
    a = p.parse_args()
    if a.publish_files:
        release(a.publish_files, tuple(map(int, a.date.split("-"))))
    published(a.rebuild)
