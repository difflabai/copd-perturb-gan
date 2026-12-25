"""Check the shared chart, table and README contract without an inference run."""

import csv
import json
import subprocess
import sys
import unittest
from hashlib import sha256
from html import escape
from pathlib import Path
from xml.etree import ElementTree as ET

import decision
from treatment.acetylcysteine import conditional_display
import explorer
import figures
from treatment.current_v17 import matched_evidence_chart, rank_transfer_chart, completion_chart, response_chart, outside_chart, calibration_chart, inverse_chart, inhaler_bone_chart, other_trials_chart, linked_chart, notation_chart, metabolic_chart, revefenacin_chart, inhaler_benefit_chart, inhaler_decoder_chart, prior_chart, attainable_chart, expanded_chart
from treatment.plate_order import rank_figure
from build import Anchors, clinical_chart, comparators_chart, everyday_chart, full_chart, inhaler_chart, second_gene_chart, study
from charts import bars, read

ROOT = Path(__file__).resolve().parents[1]


class ReportTests(unittest.TestCase):
    def test_project_goal_opens_the_guides(self):
        title, method, _ = (ROOT / "RESEARCH.md").read_text().split("\n\n", 2)
        goal = title.split(" · ", 1)[1]
        for file in ("STUDY_GUIDE.md",):
            opening = "\n\n".join((ROOT / file).read_text().split("\n\n")[:3])
            self.assertIn(goal, opening)
            self.assertIn(method, opening)

    def test_simulation_overview(self):
        report = (ROOT / "RESEARCH.md").read_text()
        opening = report.split("\n## Drug search\n", 1)[0].strip()
        lead_in, details = opening.split("\n## Results by medicine\n", 1)
        title, method, result, table, note, scope = lead_in.strip().split("\n\n")
        self.assertTrue(title.startswith("# " + study.NAME + " · "))
        self.assertIn("existing medicines", title)
        self.assertIn("ease breathing and prevent flare-ups", title)
        self.assertIn("machine learning models", method)
        self.assertIn("simulate gene activity in lung tissue", method)
        self.assertIn("six simulations", scope)
        self.assertIn("We didn’t measure", scope)
        self.assertNotIn("We found no new use", opening)
        self.assertIn("| Medicine | Higher | Lower |", details)
        self.assertLess(len(lead_in.split()), 130)
        headline = result.split("**")[1]
        self.assertEqual(headline, "170 of 529 medicines")
        for path in ("README.md", "research/treatment/README.md"):
            raw = (ROOT / path).read_text()
            self.assertEqual(raw.split("<!-- end overview -->")[0].strip(), opening)
            self.assertLess(raw.index(scope), raw.index("## Results by medicine"))
            self.assertLess(raw.index(details), raw.index("<details>"))
        slug = "simulation"
        page = (ROOT / f"docs/{slug}.html").read_text()
        site = (ROOT / "docs/index.html").read_text()
        lead = site.split(f'id="{slug}">', 1)[1].split("</section>", 1)[0]
        self.assertIn(f"<title>{title[2:]} · DiffLab</title>", site)
        self.assertIn(f'<meta name="description" content="{method}">', site)
        self.assertLess(lead.index(f"<h1>{title[2:]}</h1>"), lead.index(method))
        self.assertLess(lead.index(method), lead.index(f"<strong>{headline}</strong>"))
        self.assertIn(scope, lead)
        self.assertIn(note.split(" [", 1)[0], lead)
        self.assertIn(f'href="#{slug}"', site)
        findings = "https://difflabai.github.io/copd-perturb-gan/findings.html"
        for text in (
            site, page, (ROOT / "README.md").read_text(),
            (ROOT / "research/treatment/README.md").read_text(),
        ):
            self.assertIn(findings, text)
        self.assertNotIn("<details", lead)
        self.assertEqual(lead.count("<table>"), 1)
        # Deep links must work in both README locations and on the static site.
        for text in (result, note):
            href = text.split("](", 1)[1].split(")", 1)[0]
            root = f"https://difflabai.github.io/{study.PROJECT}/"
            self.assertTrue(href.startswith(f"{root}{slug}.html"))
            fragment = href.split("#", 1)[1]
            self.assertIn(f'href="{escape(href.removeprefix(root))}"', lead)
            self.assertIn(f'<section id="{fragment}"', page)
        rows = [[s.strip() for s in line.strip("|").split("|")] for line in table.splitlines()[2:]]
        for row in rows:
            for value in row:
                self.assertIn(f">{value}</td>", lead)

        self.assertIn('href="simulation.html"', site)
        for anchor in ("explore", "explained", "checks", "shortlist", "misses", "next-test"):
            self.assertEqual(page.count(f'<section id="{anchor}"'), 1)
        study_data = ROOT / "research/treatment/simulation"
        for source, download in (("levels/paired.csv", "simulation-levels.csv"),
                                 ("levels/consistency.csv", "simulation-fits.csv"),
                                 ("comparison/assay.csv", "simulation-screen.csv")):
            self.assertEqual((study_data / source).read_text(), (ROOT / "docs" / download).read_text())
            self.assertIn(f'href="{download}"', page)
        with (study_data / "levels/consistency.csv").open(newline="") as handle:
            checks = {r["key"]: r for r in csv.DictReader(handle)}
        with (study_data / "levels/paired.csv").open(newline="") as handle:
            by_key = {r["key"]: r for r in csv.DictReader(handle)}
        decision = json.loads((study_data / "levels/decision.json").read_text())
        n = decision["eligible"]
        self.assertEqual(len(by_key), n)
        self.assertEqual(rows, [[name, f"{decision[key]} of {n}"] for name, key in (
            ("Higher", "higher_closer"), ("Lower", "lower_closer"), ("Both", "closer_both"))])
        profiles = json.loads(page.split('id="profiles">', 1)[1].split("</script>")[0])
        self.assertEqual(len(profiles), n)
        self.assertEqual({r["id"] for r in profiles}, set(by_key))
        expected = [decision["higher_closer"], decision["lower_closer"], decision["closer_both"]]
        self.assertEqual(page.count('<option value="'), n)
        panel = site.split('<table id="drug-data">', 1)[1].split("</table>", 1)[0]
        self.assertEqual(panel.count('href="simulation.html?drug='), n)
        for row in profiles:
            drug_url = f'simulation.html?drug={row["id"]}#explore'
            entry = site.split(f'<tr id="drug-{row["id"]}"', 1)[1].split("</tr>", 1)[0]
            self.assertIn(f'href="{drug_url}"', entry)
            record = by_key[row["id"]]
            comparison = checks[row["id"]]
            self.assertEqual(row["average"], comparison["mean_both"] == "True")
            self.assertEqual(row["fits"], {k: int(comparison[k + "_fits"]) for k in ("small", "particles", "large")})
            self.assertTrue(all(0 <= n <= 6 for n in row["fits"].values()))
            self.assertEqual(len(row["runs"]), 6)
            self.assertEqual(len({(r["fold"], r["seed"]) for r in row["runs"]}), 6)
            for step in ("small", "particles", "large"):
                runs = [r[step] for r in row["runs"]]
                self.assertEqual(row["fits"][step], sum(min(pair) > 0 for pair in runs))
                for index, change in enumerate(row["values"][step]):
                    self.assertAlmostEqual(change, sum(r[index] for r in runs) / 6, places=8)
            self.assertEqual(row["levels"], [record["high"], record["low"]])
            self.assertEqual(row["rank"], int(record["high_particles_rank"]))
            self.assertEqual(row["control"], int(record["high_mean_rank"]))
            self.assertEqual(row["match"], record["rna_agreement"] == "True")
            self.assertEqual(row["hold"], record["identity_hold"] == "True")
            self.assertEqual(row["growth"], {
                "unknown": "Growth data incomplete", "clear": "No warning in the growth screen",
                "warning": "Cell growth warning",
            }[record["growth_check"]])
            for step in ("small", "particles", "large"):
                self.assertEqual(row["values"][step], [float(record[side + "_" + step])
                                                       for side in ("high", "low")])
        changes = [row["values"]["particles"] for row in profiles]
        self.assertEqual([sum(a > 0 for a, b in changes), sum(b > 0 for a, b in changes),
                          sum(min(a, b) > 0 for a, b in changes)], expected)
        self.assertEqual(sum(min(r["values"]["large"]) > 0 for r in profiles), 0)
        self.assertIn('src="simulation.js"', page)
        self.assertIn('href="simulation.css"', page)
        for key, value in zip(("high", "low", "both"), expected, strict=True):
            self.assertIn(f'id="{key}-count">{value}<small> / {n}</small>', page)

    def test_results_by_medicine(self):
        site = (ROOT / "docs/index.html").read_text()
        md = (ROOT / "RESEARCH.md").read_text().split("\n## Results by medicine\n", 1)[1]
        block = site.split('id="results-by-medicine"', 1)[1].split("</section>", 1)[0]
        self.assertLess(site.index('id="results-by-medicine"'), site.index('id="treatment-guide"'))
        self.assertLess(site.index('id="treatment-guide"'), site.index('<details id="earlier-work"'))
        self.assertLess(site.index('<details id="earlier-work"'), site.index('id="clinical-comparisons"'))
        self.assertIn('href="#earlier-work"', site)
        self.assertIn('href="observations.css"', site)
        self.assertIn("using only the higher concentration", block)
        self.assertIn("/simulation/levels/high/ranks.csv", block)
        self.assertIn("/simulation/levels/high/ranks.csv", md)
        for text in (md, block):
            self.assertIn("The cell growth check cannot establish safety.", text)
        for anchor in ("explore", "checks"):
            self.assertIn(f'href="simulation.html#{anchor}"', block)
        levels = ROOT / "research/treatment/simulation/levels"
        with (levels / "paired.csv").open(newline="") as stream:
            panel = sorted(csv.DictReader(stream), key=lambda r: int(r["high_particles_rank"]))
        # Keep the preselected three distinct from any additions after the second reading.
        original = json.loads((levels / "high/picks.json").read_text())["ParticleGAN"]
        self.assertEqual([r["inchikey"] for r in panel[:3]], original)
        expected = panel[:3] + [r for r in panel[3:] if r["closer_both"] == "True"]
        page = (ROOT / "docs/simulation.html").read_text()
        profiles = json.loads(page.split('id="profiles">', 1)[1].split("</script>")[0])
        models = {r["id"]: r["runs"] for r in profiles}
        body = ET.fromstring("<tbody>" + block.split("<tbody>")[1].split("</tbody>")[0] + "</tbody>")
        md_rows = [s for s in md.split("\n## Drug search\n")[0].splitlines() if s.startswith("| ")][1:]
        self.assertEqual(len(expected), len(body))
        self.assertEqual(len(expected), len(md_rows))
        growth = {"unknown": "Incomplete", "clear": "No warning", "warning": "Warning"}
        for record, row, line in zip(expected, body, md_rows, strict=True):
            rank, key = record["high_particles_rank"], record["key"]
            url = f"simulation.html?drug={key}&runs=1#explore"
            link = row.find("th/a")
            self.assertEqual(row.findtext("th/span"), rank + ".")
            self.assertEqual(link.text.lower(), record["name"].lower())
            self.assertEqual(link.get("href"), url)
            runs = models[key]
            self.assertEqual(len({r["fold"] for r in runs}), 3)
            for a, b in zip(runs[::2], runs[1::2], strict=True):
                self.assertEqual(a["fold"], b["fold"])
                self.assertNotEqual(a["seed"], b["seed"])
            votes = [min(r["particles"]) > 0 for r in runs]
            dots = row.findall("td/span/i")
            self.assertEqual([dot.get("class") == "closer" for dot in dots], votes)
            scores = [float(record[f"{side}_particles"]) for side in ("high", "low")]
            values = [f"{s:+.4f}%".replace("-", "−") if s else "0%" for s in scores]
            values += [f"{sum(votes)} of 6", growth[record["growth_check"]]]
            self.assertEqual([el.text for el in row.findall("td")], values)
            full = f"https://difflabai.github.io/{study.PROJECT}/{url}"
            self.assertEqual(line, f"| {rank}. [{link.text}]({full}) | " + " | ".join(values) + " |")
        with (levels / "controls.csv").open(newline="") as stream:
            controls = {r["method"]: r["both"] for r in csv.DictReader(stream)}
        for text in (md, block):
            self.assertIn(f'{controls["small"]} of {len(panel)} medicines', text)
            self.assertIn(f'10% shift, the count was {controls["particles"]}.', text)
            self.assertIn(f'At 20%, it was {controls["large"]}.', text)

    def test_previous_patient_overview(self):
        from treatment.evidence_update import chart as update

        archive = (ROOT / "research/treatment/evidence_update/OVERVIEW.md").read_text()
        _, _, result, table, note, _ = archive.split("\n\n")
        self.assertEqual(result.split("**")[1], "About 11 fewer people in 100 needed treatment for a flare-up.")
        rows = [[s.strip() for s in line.strip("|").split("|")] for line in table.splitlines()[2:]]
        flare, _ = read(update.SOURCE)
        (a, b), _, (delta, _, _) = update.measures(flare)
        self.assertEqual(rows, [[flare["active"], f"{a * 100:.0f} in 100"],
                                [flare["comparator"], f"{b * 100:.0f} in 100"]])
        self.assertIn(f"{-delta:.0f} fewer people in 100", result)
        self.assertIn("high risk", result)
        self.assertIn("antibiotic resistance", note)

    def test_shared_findings(self):
        page = (ROOT / "docs/findings.html").read_text()
        notes = (ROOT / "research/treatment/SHARE.md").read_text().split("<!-- earlier reports -->")[0]
        self.assertIn("<h1>Finding existing medicines that might help</h1>", page)
        for text in (page, notes):
            self.assertLess(text.index("machine learning models"), text.index("simulate gene activity"))
            self.assertNotIn("All eight signals disappeared", text)
            for goal, result in (
                ("protect memory and independence", "0.0032%"),
                ("ease breathing and prevent flare-ups", "4 of 6 runs"),
                ("prevent fractures and keep people mobile", "cell growth warning"),
            ):
                self.assertLess(text.index("simulate gene activity"), text.index(goal))
                self.assertLess(text.index(goal), text.index(result))
                self.assertLess(text.index(result), text.index("What changed when we varied"))
            self.assertEqual(text.count("#results-by-medicine"), 3)
            self.assertEqual(text.count("runs=1#explore"), 6)
        self.assertIn('id="did-particlegan-help"', page)
        tables = [ET.fromstring("<table>" + p.split("</table>")[0] + "</table>")
                  for p in page.split("<table>")[1:]]
        self.assertEqual(len(tables), 3)
        data = [[["".join(cell.itertext()) for cell in row] for row in table.findall("tbody/tr")]
                for table in tables]
        self.assertEqual(data[0], [
            ["Alzheimer’s", "1 of 10", "0 of 10", "0 of 10"],
            ["COPD", "9 of 170", "5 of 170", "2 of 170"],
            ["Osteoporosis", "21 of 161", "18 of 161", "6 of 161"],
        ])
        self.assertEqual(data[1], [
            ["Alzheimer’s", "0", "0", "0"],
            ["COPD", "11", "2", "0"],
            ["Osteoporosis", "11", "6", "0"],
        ])
        self.assertEqual(data[2], [
            ["Alzheimer’s", "0", "0", "0"],
            ["COPD", "2", "8", "2"],
            ["Osteoporosis", "6", "5", "5"],
        ])
        self.assertEqual(page.count('aria-current="page"'), 1)
        self.assertEqual(page.count('<section id="'), 7)
        self.assertNotIn("Earlier questions, draft messages", page)
        for path in (
            *(f"{project}-perturb-gan/simulation.html#{anchor}"
              for project in ("alz", "copd", "osteoporosis")
              for anchor in ("explore", "checks", "shortlist")),
            "alz-perturb-gan/jepa.html#how-we-checked-the-trial",
            "alz-perturb-gan/jepa.html#how-we-tested-the-models",
            "copd-perturb-gan/flare-ups.html#how-we-counted-flare-ups",
            "osteoporosis-perturb-gan/clinical-fractures.html#how-we-counted-fractures",
        ):
            self.assertIn(path, page)
            self.assertIn(path, notes)

    def test_dated_update(self):
        from treatment.evidence_update import chart as update

        chart = update.chart()
        slug = update.SLUG
        site = (ROOT / "docs/index.html").read_text()
        page = (ROOT / f"docs/{slug}.html").read_text()
        chart_file = ROOT / f"docs/{slug}.svg"
        self.assertEqual(chart_file.read_text(), chart.svg())
        self.assertEqual(ET.fromstring(chart.svg()).findtext("{*}title"), chart.title)
        self.assertLess(site.index('id="study-data"'), site.index(f'id="{slug}"'))
        self.assertLess(site.index('id="treatment-guide"'), site.index('id="study-data"'))
        self.assertLess(site.index(f'id="{slug}"'), site.index('id="target-forecast"'))
        self.assertIn(f'href="{slug}.html"', site)
        self.assertIn(f'href="./#{slug}"', page)
        self.assertIn('id="medicines"', site)
        self.assertIn('id="evidence"', page)
        self.assertEqual(page.count("<h1>"), 1)
        self.assertNotIn("<script", page)
        for html in (site, page):
            self.assertIn("research.css?v=purpose-24", html)
            self.assertIn(update.DATE, html)
            self.assertEqual(html.count(f'src="{slug}.svg"'), 1)
            self.assertEqual(html.count(chart.table()), 1)
            self.assertIn("research/treatment/" + chart.source, html)
        for path in ("README.md", "research/treatment/README.md", "RESEARCH.md"):
            self.assertIn(f"/{slug}.html", (ROOT / path).read_text())

    def test_trial_counts_and_intervals(self):
        from treatment.evidence_update import chart as update

        data = read(update.SOURCE)
        expected = ((317, 558, 380, 559, -16.75, -5.49), (217, 570, 217, 572, -5.48, 5.75))
        self.assertEqual(len(data), len(expected))
        for row, (x, n, y, m, lower, upper) in zip(data, expected, strict=True):
            rates, _, (diff, low, high) = update.measures(row)
            self.assertEqual(rates, (x / n, y / m))
            self.assertAlmostEqual(diff, 100 * (x / n - y / m))
            self.assertAlmostEqual(low, lower, places=2)
            self.assertAlmostEqual(high, upper, places=2)

    def test_reject_invalid_comparisons(self):
        from treatment.evidence_update import chart as update

        data = read(update.SOURCE)
        for bad in (data[:-1], data[::-1], data + data):
            with self.assertRaises(ValueError):
                update.render(bad)
        for key in ("treated", "n_control", "difference_pp", "low_pp", "high_pp", "active"):
            with self.subTest(field=key), self.assertRaises(ValueError):
                update.render([dict(data[0], **{key: "0"}), data[1]])

    def test_blood_pressure_coverage(self):
        from treatment.current_v17 import blood_pressure_chart as chart
        site = (ROOT / "docs/index.html").read_text()
        self.assertLess(site.index('id="drug-search"'), site.index('id="blood-pressure"'))
        self.assertLess(site.index('id="blood-pressure"'), site.index('id="initial-search"'))
        self.assertEqual((ROOT / "docs/blood-pressure.svg").read_text(), chart.render())
        self.assertEqual(site.count('src="blood-pressure.svg"'), 1)
        self.assertEqual(ET.fromstring(chart.render()).findtext("{*}title"), chart.TITLE)
        self.assertIn(chart.SOURCE, site)
        self.assertEqual(len(chart.rows()), 2)
        for row in chart.rows():
            self.assertIn(row[0], site)
            self.assertEqual(len(row), len(chart.COLUMNS))
            self.assertEqual(int(row[1]) + int(row[3]) - int(row[4]), int(row[2]))
            self.assertLessEqual(int(row[5]), int(row[2]))
        with self.assertRaises(ValueError):
            chart.counts(chart.data()[:-1])
        for name in ("README.md", "RESEARCH.md", "research/treatment/README.md"):
            text = (ROOT / name).read_text()
            self.assertEqual(text.count("docs/blood-pressure.svg"), 1)
            self.assertIn("current_v17/BLOOD_PRESSURE.md", text)

    def test_molecule_forecast(self):
        result = ROOT / "research/treatment/current_v17/molecule_forecast"
        record = json.loads((result / "evaluation.json").read_text())
        self.assertEqual(sha256((result / "predictions.json").read_bytes()).hexdigest(), record["frozen"])
        for name, digest in record["checks"].items():
            self.assertEqual(sha256((result / (name + ".csv")).read_bytes()).hexdigest(), digest)
        with (result / "comparisons.csv").open(encoding="utf8", newline="") as stream:
            tests = [r for r in csv.DictReader(stream) if r["required"] == "True"]
        self.assertTrue(tests)
        self.assertEqual(all(r["passes"] == "True" for r in tests), record["decision"]["qualified"])
        for name in ("README.md", "RESEARCH.md", "research/treatment/README.md", "docs/index.html"):
            self.assertIn("current_v17/MOLECULE_FORECAST.md", (ROOT / name).read_text())

    def test_stability_chart(self):
        from treatment.current_v17 import stability_chart as chart
        figure = chart.render()
        self.assertEqual((ROOT / "docs/forecast-stability.svg").read_text(), figure)
        self.assertEqual(ET.fromstring(figure).findtext("{*}title"), chart.TITLE)
        self.assertIn("docs/forecast-stability.svg", (ROOT / "research/treatment/current_v17/FORECAST_STABILITY.md").read_text())
        self.assertEqual(len(list(chart.results(chart.data()))), 4)
        with self.assertRaises(ValueError):
            list(chart.results([r for r in chart.data() if r["method"] != "origin"]))

    def test_formulation_chart(self):
        from treatment.current_v17 import formulation_chart as chart
        figure = chart.render()
        self.assertEqual((ROOT / "docs/formulation-check.svg").read_text(), figure)
        self.assertEqual(ET.fromstring(figure).findtext("{*}title"), chart.TITLE)
        self.assertIn("docs/formulation-check.svg", (ROOT / "research/treatment/current_v17/FORMULATION_CHECK.md").read_text())
        self.assertEqual(len(list(chart.results(chart.data()))), 5)
        with self.assertRaises(ValueError):
            list(chart.results([r for r in chart.data() if r["arm"] != "new"]))

    def test_diabetes_choice_chart(self):
        from treatment.current_v17 import diabetes_choice_chart as chart
        figure = chart.render()
        self.assertEqual((ROOT / "docs/diabetes-choice.svg").read_text(), figure)
        self.assertEqual(ET.fromstring(figure).findtext("{*}title"), chart.TITLE)
        self.assertIn("docs/diabetes-choice.svg", (ROOT / "research/treatment/current_v17/DIABETES_CHOICE.md").read_text())
        self.assertEqual(len(list(chart.results(chart.data()))), 11)
        with self.assertRaises(ValueError):
            list(chart.results([r for r in chart.data() if r["trial"] != "NCT01177813"]))

    def test_matched_reports_chart(self):
        from treatment.current_v17 import matched_reports_chart as chart
        figure = chart.render()
        self.assertEqual((ROOT / "docs/matched-reports.svg").read_text(), figure)
        self.assertEqual(ET.fromstring(figure).findtext("{*}title"), chart.TITLE)
        self.assertIn("docs/matched-reports.svg", (ROOT / "research/treatment/current_v17/MATCHED_REPORTS.md").read_text())
        site = (ROOT / "docs/index.html").read_text()
        self.assertEqual(site.count('src="matched-reports.svg"'), 1)
        self.assertIn("current_v17/MATCHED_REPORTS.md", site)
        self.assertLess(site.index('id="clinical-comparisons"'), site.index('id="matched-reports"'))
        self.assertLess(site.index('id="matched-reports"'), site.index('id="initial-search"'))
        self.assertEqual([n for _, n in chart.rows()], ["18","9","2"])
        self.assertEqual(len(list(chart.results(chart.data()))), 18)
        with self.assertRaises(ValueError):
            list(chart.results([r for r in chart.data() if r["first"] != "canagliflozin"]))

    def test_target_forecast_chart(self):
        from treatment.current_v17 import target_forecast_chart as chart
        figure = chart.render()
        self.assertEqual((ROOT / "docs/target-forecast.svg").read_text(), figure)
        self.assertEqual(ET.fromstring(figure).findtext("{*}title"), chart.TITLE)
        self.assertIn("docs/target-forecast.svg", (ROOT / "research/treatment/current_v17/TARGET_FORECAST.md").read_text())
        site = (ROOT / "docs/index.html").read_text()
        self.assertEqual(site.count('src="target-forecast.svg"'), 1)
        self.assertLess(site.index('id="treatment-guide"'), site.index('id="target-forecast"'))
        self.assertLess(site.index('id="target-forecast"'), site.index('id="clinical-comparisons"'))
        self.assertLess(site.index('id="clinical-comparisons"'), site.index('id="blood-pressure"'))
        block = site.split('id="target-forecast"')[1].split('<details class="wrap more-results"')[0]
        self.assertIn("current_v17/TARGET_FORECAST.md", block)
        self.assertIn(chart.SOURCE, block)
        self.assertEqual([list(row[1:]) for row in chart.rows()], [["+1.78","+1.60","+3.36"],["+1.30","+1.18","+3.37"]])
        for row in chart.rows():
            for value in row:
                self.assertIn(value, block)
                self.assertIn(value, figure)
        for path in ("README.md", "research/treatment/README.md"):
            public = (ROOT / path).read_text().split("<details>", 1)[1].split("</details>", 1)[0]
            self.assertIn("target-forecast.svg", public)
            self.assertIn("TARGET_FORECAST.md", public)
        raw = chart.data()
        with self.assertRaises(ValueError):
            list(chart.results(raw[:-1] + [raw[0]]))
        self.assertEqual(len(list(chart.results(chart.data()))), 2)
        with self.assertRaises(ValueError):
            list(chart.results([r for r in chart.data() if r["trial"] != "NCT03930732"]))

    def test_ethos_year_chart(self):
        from treatment.current_v17 import ethos_year_chart as chart
        figure = chart.render()
        self.assertEqual((ROOT / "docs/ethos-year.svg").read_text(), figure)
        self.assertEqual(ET.fromstring(figure).findtext("{*}title"), chart.TITLE)
        self.assertIn("docs/ethos-year.svg", (ROOT / "research/treatment/current_v17/ETHOS_YEAR.md").read_text())
        site = (ROOT / "docs/index.html").read_text()
        self.assertIn('id="ethos-year"', site)
        self.assertIn('src="ethos-year.svg"', site)
        self.assertIn(chart.SOURCE, site)
        self.assertIn("ETHOS_YEAR.md", site.split('id="clinical-comparisons"')[1])
        self.assertEqual([row[1:] for row in chart.rows()], [("44.2%", "36.5%"), ("4.2%", "2.3%"), ("3.0%", "1.3%")])
        for file in ("README.md", "RESEARCH.md", "research/treatment/README.md"):
            self.assertIn("docs/ethos-year.svg", (ROOT / file).read_text())
        self.assertEqual(len(list(chart.results(chart.data()))), 3)
        with self.assertRaises(ValueError):
            list(chart.results([r for r in chart.data() if r["outcome"] != "response"]))

    def test_matched_evidence(self):
        chart = matched_evidence_chart
        site = (ROOT / "docs/index.html").read_text()
        self.assertEqual((ROOT / "docs/same-question.svg").read_text(), chart.render())
        self.assertIn("<h2>We found a benefit our COPD ranking missed.</h2>", site)
        self.assertEqual(site.count("<h1>"), 1)
        self.assertEqual(site.count('src="same-question.svg"'), 1)
        self.assertLess(site.index('id="drug-search"'), site.index('src="same-question.svg"'))
        self.assertLess(site.index('src="same-question.svg"'), site.index('id="initial-search"'))
        self.assertLess(site.index('id="initial-search"'), site.index('id="trial-exits"'))
        self.assertIn("current_v17/MATCHED_EVIDENCE.md", site)
        self.assertIn(chart.SOURCE, site)
        self.assertEqual(len(chart.rows()), 5 if chart.LUNG else 3)
        self.assertEqual(ET.fromstring(chart.render()).findtext("{*}title"), chart.TITLE)
        for item in chart.rows():
            self.assertEqual(len(item), len(chart.COLUMNS))
            self.assertIn(item[0], site)
        for path in ("README.md", "research/treatment/README.md", "RESEARCH.md"):
            overview = (ROOT / path).read_text()
            self.assertIn("We found a benefit our COPD ranking missed.", overview)
            self.assertEqual(overview.count("docs/same-question.svg"), 1)
            self.assertIn("MATCHED_EVIDENCE.md", overview)

    def test_preference_search(self):
        chart = rank_transfer_chart
        self.assertEqual((ROOT / "docs/rank-transfer.svg").read_text(), chart.render())
        site = (ROOT / "docs/index.html").read_text()
        self.assertEqual(site.count('src="rank-transfer.svg"'), 1)
        self.assertLess(site.index('id="trial-exits"'), site.index('id="rank-transfer"'))
        self.assertLess(site.index('id="rank-transfer"'), site.index('id="improvement"'))
        self.assertIn("/RANK_TRANSFER.md", site)
        self.assertIn("/PREFERENCES.md", site)
        self.assertIn("/rank_transfer/predictions.csv", site)
        self.assertTrue((ROOT / "research/treatment/current_v17/rank_transfer/predictions.csv").is_file())
        self.assertTrue(all(len(r) == 4 for r in chart.table()))
        self.assertEqual(len(chart.table()), 4 if chart.DISEASE == "osteo" else 6)
        for _, a, b, _ in chart.extract():
            self.assertTrue(all(1 <= int(rank) <= chart.SIZE[0] for rank in (a, b)))

    def test_departures(self):
        self.assertEqual((ROOT / "docs/completion.svg").read_text(), completion_chart.render())
        site = (ROOT / "docs/index.html").read_text()
        self.assertEqual(site.count('src="completion.svg"'), 1)
        self.assertLess(site.index('id="drug-search"'), site.index('id="trial-exits"'))
        self.assertLess(site.index('id="trial-exits"'), site.index('id="improvement"'))
        self.assertIn("/COMPLETION.md", site)
        self.assertIn("/completion/chart.csv", site)
        self.assertTrue((ROOT / "research/treatment/current_v17/completion/chart.csv").is_file())
        self.assertTrue(all(len(r) == 4 for r in completion_chart.table()))
        self.assertEqual(len(completion_chart.table()), 3)
        self.assertIn("118/2,157", site)
        self.assertIn("147/2,143", site)

    def test_responder_chart(self):
        self.assertEqual((ROOT / "docs/response.svg").read_text(), response_chart.render())
        site = (ROOT / "docs/index.html").read_text()
        self.assertEqual(site.count('src="response.svg"'), 1)
        self.assertLess(site.index('id="drug-search"'), site.index('id="improvement"'))
        self.assertLess(site.index('id="improvement"'), site.index('id="extra-trials"'))
        self.assertIn("/RESPONDERS.md", site)
        self.assertTrue(all(len(r) == 3 for r in response_chart.table()))

    def test_extra_trials_chart(self):
        self.assertEqual((ROOT / "docs/outside.svg").read_text(), outside_chart.render())
        site = (ROOT / "docs/index.html").read_text()
        self.assertEqual(site.count('src="outside.svg"'), 1)
        self.assertLess(site.index('id="drug-search"'), site.index('id="extra-trials"'))
        self.assertLess(site.index('id="extra-trials"'), site.index('id="inhaler-benefit"'))
        self.assertIn("/OUTSIDE.md", site)
        self.assertTrue(all(len(r) == 3 for r in outside_chart.table()))

    def test_inhaler_bone_chart(self):
        self.assertIn("current_v17/INHALER_BONE.md", (ROOT / "docs/index.html").read_text())
        image = inhaler_bone_chart.render()
        self.assertEqual((ROOT / "docs/inhaler-bone.svg").read_text(), image)
        self.assertEqual(ET.fromstring(image).get("role"), "img")
        self.assertIn("All three reduced flare-up rates", image)
        site = (ROOT / "docs/index.html").read_text()
        self.assertEqual(site.count('src="inhaler-bone.svg"'), 1)
        self.assertLess(site.index('id="inhaler-bone"'), site.index('id="diabetes-medicines"'))
        for row in inhaler_bone_chart.table():
            self.assertEqual(len(row), 3)
            for field in row:
                self.assertIn(str(field), site)

    def test_other_trials_chart(self):
        self.assertIn("current_v17/OTHER_TRIALS.md", (ROOT / "docs/index.html").read_text())
        image = other_trials_chart.render()
        self.assertEqual((ROOT / "docs/other-trials.svg").read_text(), image)
        self.assertEqual(ET.fromstring(image).get("role"), "img")
        self.assertIn("Formoterol vs arformoterol · 26 weeks", image)

    def test_linked_chart(self):
        self.assertIn("current_v17/LINKED.md", (ROOT / "docs/index.html").read_text())
        image = linked_chart.render()
        self.assertEqual((ROOT / "docs/linked.svg").read_text(), image)
        self.assertEqual(ET.fromstring(image).get("role"), "img")
        self.assertIn("ACLIFORM", image)

    def test_notation_chart(self):
        self.assertIn("current_v17/NOTATION.md", (ROOT / "docs/index.html").read_text())
        image = notation_chart.render()
        self.assertEqual((ROOT / "docs/notation.svg").read_text(), image)
        self.assertEqual(ET.fromstring(image).get("role"), "img")
        self.assertIn("Only one pick stayed", image)

    def test_metabolic_chart(self):
        self.assertIn("current_v17/METABOLIC.md", (ROOT / "docs/index.html").read_text())
        image = metabolic_chart.render()
        self.assertEqual((ROOT / "docs/metabolic.svg").read_text(), image)
        self.assertEqual(ET.fromstring(image).get("role"), "img")
        self.assertIn("equal odds", image)
        site = (ROOT / "docs/index.html").read_text()
        self.assertIn("docs/metabolic.svg", (ROOT / "research/treatment/current_v17/METABOLIC.md").read_text())
        self.assertIn("current_v17/DIABETES_CHOICE.md", site)
        self.assertEqual(site.count('src="diabetes-choice.svg"'), 1)
        self.assertLess(site.index('src="diabetes-choice.svg"'), site.index('id="trial-question"'))

    def test_revefenacin_chart(self):
        self.assertIn("current_v17/REVEFENACIN.md", (ROOT / "docs/index.html").read_text())
        image = revefenacin_chart.render()
        self.assertEqual((ROOT / "docs/revefenacin.svg").read_text(), image)
        self.assertEqual(ET.fromstring(image).get("role"), "img")
        self.assertIn("Revefenacin at 175 micrograms",image)

    def test_inhaler_benefit_chart(self):
        self.assertIn("current_v17/INHALER_BENEFIT.md", (ROOT / "docs/index.html").read_text())
        image = inhaler_benefit_chart.render()
        self.assertEqual((ROOT / "docs/inhaler-benefit.svg").read_text(), image)
        self.assertEqual(ET.fromstring(image).get("role"), "img")
        self.assertIn("Allow group changes", image)

    def test_inhaler_decoder_chart(self):
        self.assertIn("current_v17/INHALER_DECODER.md", (ROOT / "docs/index.html").read_text())
        image = inhaler_decoder_chart.render()
        self.assertEqual((ROOT / "docs/inhaler-decoder.svg").read_text(), image)
        self.assertEqual(ET.fromstring(image).get("role"), "img")
        self.assertIn("inhaler was used", image)
        self.assertEqual(inhaler_decoder_chart.results()[0]["generated"], 7)

    def test_prior_chart(self):
        self.assertIn("current_v17/PRIOR_USE.md", (ROOT / "docs/index.html").read_text())
        image = prior_chart.render()
        self.assertEqual((ROOT / "docs/prior-use.svg").read_text(), image)
        self.assertEqual(ET.fromstring(image).get("role"), "img")
        self.assertIn("Lab result", image)
        self.assertIn("Passed", image)
        self.assertIn("Unclear", image)

    def test_attainable_chart(self):
        self.assertIn("current_v17/ATTAINABLE.md", (ROOT / "docs/index.html").read_text())
        image = attainable_chart.render()
        self.assertEqual((ROOT / "docs/attainable.svg").read_text(), image)
        self.assertEqual(ET.fromstring(image).get("role"), "img")
        self.assertIn("COPD", image)
        self.assertIn("40 could reach", image)
        self.assertIn("ParticleGAN added none", image)

    def test_first_attack_error_bound(self):
        site = (ROOT / "docs/index.html").read_text()
        chart = (ROOT / "docs/first-attack-limit.svg").read_text()
        self.assertIn("acetylcysteine/CONDITIONAL.md", site)
        self.assertEqual(site.count('src="first-attack-limit.svg"'), 1)
        self.assertEqual(chart, conditional_display.render())
        self.assertEqual(ET.fromstring(chart).get("role"), "img")
        self.assertIn("0.46%", chart)
        self.assertIn("0.09%", chart)

    def test_expanded_chart(self):
        self.assertIn("current_v17/EXPANDED.md", (ROOT / "docs/index.html").read_text())
        image = expanded_chart.render()
        self.assertEqual((ROOT / "docs/expanded.svg").read_text(), image)
        self.assertEqual(ET.fromstring(image).get("role"), "img")
        n, entries = expanded_chart.rows()
        self.assertEqual((n, len(entries), entries[0][1][2]), (691, 8, 4))
        self.assertEqual(sum(q[2] for q in entries), 7)

    def test_long_decoder(self):
        self.assertIn("current_v17/FULL_DECODER.md", (ROOT / "docs/index.html").read_text())
        image = full_chart.render()
        self.assertEqual((ROOT / "docs/decoder.svg").read_text(), image)
        self.assertEqual(ET.fromstring(image).get("role"), "img")
        n, k, rows = full_chart.rows()
        self.assertEqual((n, k), (25, 4))
        for col in range(5):
            self.assertEqual(sorted(r[col] for _, r, _ in rows if r[col] <= k), list(range(1, k + 1)))
        self.assertIn("8,192", image)

    def test_inverse_search(self):
        self.assertIn("current_v17/INVERSE.md", (ROOT / "docs/index.html").read_text())
        image = inverse_chart.render()
        self.assertEqual((ROOT / "docs/inverse.svg").read_text(), image)
        self.assertEqual(ET.fromstring(image).get("role"), "img")
        n, found, lost, tests = inverse_chart.rows()
        self.assertEqual((n, found, lost), (438, 4, 4))
        self.assertEqual(tests["Combined"]["hits"], "0")
        self.assertEqual({r["slots"] for r in tests.values()}, {"5"})

    def test_assay_calibration(self):
        self.assertIn("current_v17/CALIBRATION.md", (ROOT / "docs/index.html").read_text())
        image = calibration_chart.render()
        self.assertEqual((ROOT / "docs/calibration.svg").read_text(), image)
        self.assertEqual(ET.fromstring(image).get("role"), "img")
        n, hits, selected, profiles = calibration_chart.rows()
        self.assertEqual((n, hits, selected), (72, 29, [4, 5]))
        self.assertTrue(all(x < profiles[-1] for x in profiles[:-1]))
        self.assertIn("50%", image)

    def test_paired_model_records_are_available(self):
        # Check on a fresh checkout too. A global runs/ ignore used to omit the fits.
        base = ROOT / "research"
        study = base / "treatment/current_v17"
        records = json.loads((study / "paired/lock.json").read_text())
        self.assertEqual(sum("/paired/runs/" in path for path in records), 88)
        for name, digest in records.items():
            with self.subTest(path=name):
                self.assertEqual(sha256((base / name).read_bytes()).hexdigest(), digest)
        for folder in ("retest", "first"):
            receipt = study / folder / "lock.json"
            if receipt.is_file():
                runs = json.loads(receipt.read_text())["runs"]
                self.assertTrue(runs)
                for name, digest in runs.items():
                    with self.subTest(study=folder, run=name):
                        self.assertEqual(sha256((receipt.parent / "runs" / name).read_bytes()).hexdigest(), digest)

    def test_every_follow_up_is_accounted_for(self):
        html = (ROOT / "docs/follow.html").read_text()
        self.assertEqual(html, explorer.follow.page("https://github.com/difflabai/copd-perturb-gan"))
        good, skipped = explorer.follow.panels()
        self.assertEqual((len(good), len(skipped)), (1, 27))
        self.assertEqual(html.count('class="bar"'), len(good))
        for r in good + skipped:
            self.assertIn(f'id="{r["first"]}"', html)
        self.assertIn('href="follow.html"', (ROOT / "docs/index.html").read_text())
        self.assertEqual((ROOT / "docs/follow.csv").read_bytes(),
                         (ROOT / "research/treatment/daily_function/results.csv").read_bytes())

    def test_surveys_show_all_pairs(self):
        html = (ROOT / "docs/exams.html").read_text()
        self.assertEqual(html, explorer.exams.page("https://github.com/difflabai/copd-perturb-gan"))
        good, skipped = explorer.exams.data()
        self.assertEqual((len(good), len(skipped)), (3, 25))
        self.assertEqual(html.count('class="bar"'), len(good))
        for r in good + skipped:
            self.assertIn(f'id="{r["first"]}"', html)
        self.assertIn('href="exams.html"', (ROOT / "docs/index.html").read_text())
        self.assertEqual((ROOT / "docs/exams.csv").read_bytes(),
                         (ROOT / "research/treatment/survey_exams/results.csv").read_bytes())

    def test_flags_do_not_change_original_verdicts(self):
        site = (ROOT / "docs/index.html").read_text()
        self.assertEqual(site.count('id="flags"'), 1)
        self.assertIn("#flags", (ROOT / "docs/medicines.js").read_text())
        self.assertEqual(site.count('data-flagged="1"'), 72)
        self.assertEqual(site.count('data-flagpair="1"'), 23)
        self.assertEqual(set(explorer.FLAGS), {
            k for k,row in explorer.WELLS.items() if row["original"] == "Too little data"
        })
        self.assertTrue(explorer.FLAGGED_PAIRS <= explorer.FLAGGED)
        self.assertFalse(explorer.FLAGGED_PAIRS & explorer.WITH_PAIR)
        self.assertEqual((ROOT / "docs/flags.csv").read_bytes(),
                         (ROOT / "research/treatment/flagged_samples/impact.csv").read_bytes())

    def test_all_chart_views_use_the_same_rows(self):
        site = (ROOT / "docs/index.html").read_text()
        for name, chart in (
            (
                "decision",
                decision.results(
                    study.NAME, decision.current(explorer.expanded(explorer.listed()))
                ),
            ),
            ("search", figures.candidates()),
            ("methods", figures.methods()),
            ("order", rank_figure.chart()),
            ("plates", figures.plates()),
            ("warnings", figures.warnings()),
        ):
            with self.subTest(name=name):
                self.assertTrue((ROOT / "research/treatment" / chart.source).is_file())
                self.assertIn("research/treatment/" + chart.source, site)
                self.assertIn(chart.table(), site)
                svg = (ROOT / "docs" / f"{name}.svg").read_text()
                self.assertEqual(svg, chart.svg())
                image = ET.fromstring(svg)
                self.assertEqual(image.findtext("{*}title"), chart.title)
                description = image.findtext("{*}desc")
                table = ET.fromstring(chart.table())
                cells = [
                    tuple(c.text for c in row) for row in table.findall("tbody/tr")
                ]
                self.assertEqual(cells, chart.rows)
                for row in cells:
                    for cell in row:
                        self.assertIn(cell, description)

    def test_old_bookmarks_do_not_intercept_report_links(self):
        if study.LEGACY_REPORT:
            report, legacy = Anchors(), Anchors()
            report.feed((ROOT / "docs/index.html").read_text())
            legacy.feed((ROOT / "docs" / study.LEGACY_REPORT).read_text())
            self.assertEqual(report.ids & legacy.ids, set())

    def test_treatment_guide(self):
        site = (ROOT / "docs/index.html").read_text()
        index = site.index('id="treatment-guide"')
        self.assertLess(index, site.index('id="drug-search"'))
        self.assertLess(index, site.index('id="clinical-comparisons"'))
        self.assertIn('href="#clinical-comparisons"', site)
        self.assertIn('href="#treatment-guide"', site)
        self.assertIn('id="initial-search"', site[index:])
        guide = site[index:site.index('<details id="earlier-work"')]
        self.assertEqual(guide.count("<h3>"), 3)
        self.assertIn("What else we checked", guide)
        self.assertIn("simulation.html#shortlist", guide)
        self.assertIn("simulation.html#misses", guide)
        self.assertIn("ParticleGAN", guide)
        self.assertIn("simulation/README.md#next-test", guide)
        for file in ("README.md", "research/treatment/README.md"):
            raw = (ROOT / file).read_text()
            self.assertEqual(raw.count("<details>"), raw.count("</details>"))
            self.assertEqual(raw.count("<!-- treatment guide -->"), 1)
            visible = raw.split("<details>")[0]
            self.assertNotIn("same-question.svg", visible)
            self.assertIn("Earlier drug comparisons and model results", raw)
            self.assertIn("Look up a medicine", visible)
            advice = visible.split("<!-- treatment guide -->", 1)[1]
            self.assertLess(len(advice.split()), 240)
            head, rest = visible.split("\n## Results by medicine\n", 1)
            prose = head + rest.split("<!-- end overview -->", 1)[1]
            self.assertLess(len(prose.split()), 350)
            self.assertIn("What’s still open?", visible)
            self.assertIn("A comparison with group averages", visible)

    def test_lead_and_secondary_charts(self):
        root = (ROOT / "README.md").read_text()
        study = (ROOT / "RESEARCH.md").read_text()
        treatments = (ROOT / "research/treatment/README.md").read_text()
        site = (ROOT / "docs/index.html").read_text()
        names = ("comparators.svg", "decision.svg", "search.svg", "methods.svg", "order.svg")
        for name in names:
            self.assertEqual(site.count(f'src="{name}"'), 1)
            for doc in (root, study):
                self.assertEqual(doc.count(f"](docs/{name})"), 1)
        ordered = sorted(names, key=lambda name: site.index(f'src="{name}"'))
        self.assertEqual(tuple(ordered), names)
        for doc in (root, study, treatments):
            self.assertEqual(sorted(names, key=doc.index), ordered)
        for name in names:
            self.assertEqual(treatments.count(f"](../../docs/{name})"), 1)

    def test_episode_counts(self):
        site = (ROOT / "docs/index.html").read_text()
        self.assertLess(site.index('id="repeat-attacks"'), site.index('id="lab-result"'))
        self.assertIn("two-year study", site)
        self.assertIn("five days", site)
        self.assertEqual(site.count('src="episode-ranges.svg"'), 1)
        chart = (ROOT / "docs/episode-ranges.svg").read_text()
        for text in ["3.9 to 16.6 fewer", "1.7 to 14.5 fewer", "Chance could also explain"]:
            self.assertIn(text, chart)
        self.assertEqual(
            (ROOT / "docs/episode-ranges.csv").read_bytes(),
            (ROOT / "research/treatment/acetylcysteine/episode_ranges.csv").read_bytes(),
        )

    def test_external_growth_check(self):
        site = (ROOT / "docs/index.html").read_text()
        for name, source in [("growth", "coverage"), ("new-tests", "proposed")]:
            self.assertEqual((ROOT / f"docs/{name}.csv").read_bytes(),
                             (ROOT / f"research/treatment/growth_panels/{source}.csv").read_bytes())
            self.assertIn(f'href="{name}.csv" download', site)
        self.assertEqual(site.count('id="growth-data"'), 1)
        self.assertIn("#growth-data", (ROOT / "docs/medicines.js").read_text())
        for label, count in (("caution", 3), ("newtests", 14), ("backed", 3)):
            self.assertEqual(site.count(f'data-{label}="1"'), count)
            self.assertIn(f'<option value="{label}">', site)

    def test_binding_results(self):
        site = (ROOT / "docs/index.html").read_text()
        folder = ROOT / "research/treatment/media_limits"
        self.assertEqual((ROOT / "docs/binding.csv").read_bytes(), (folder / "limits.csv").read_bytes())
        self.assertEqual(site.count('id="binding"'), 1)
        self.assertIn('href="binding.csv" download', site)
        self.assertIn("#binding", (ROOT / "docs/medicines.js").read_text())

    def test_signed_bars_start_at_zero_and_never_clip(self):
        def plot(value):
            return bars(
                "Test",
                "Units",
                "test.csv",
                ("Item", "Score"),
                [("Item", value, str(value), True)],
                minimum=-2,
                maximum=2,
            )

        def bar(value):
            return ET.fromstring(plot(value).svg()).findall("{*}rect")[2]

        left, right = bar(-1), bar(1)
        self.assertEqual(left.get("width"), right.get("width"))
        self.assertAlmostEqual(
            float(left.get("x")) + float(left.get("width")), float(right.get("x"))
        )
        for value in (-3, 3, float("nan")):
            with self.assertRaises(ValueError):
                plot(value)


class MedicineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder = ROOT / "research/treatment/repurpose"
        cls.lists = ROOT / "research/rounds/2026-12-15-products/picks.json"
        cls.picks = json.loads(cls.lists.read_text())
        cls.frozen = json.loads((cls.folder / "freeze.json").read_text())
        cls.summary = figures.study()
        cls.rows = explorer.listed()

    def test_product_selection_and_separation(self):
        ids = {r["key"] for r in self.rows}
        self.assertEqual(len(ids), self.summary["listed"])
        self.assertEqual({r["key"] for r in read("repurpose/products.csv")}, ids)
        pool = read("repurpose/universe.csv")
        self.assertEqual({r["key"] for r in pool if r["role"] == "listed"}, ids)
        targets = {r["family"] for r in pool if r["role"] in {"listed", "history"}}
        train = {r["family"] for r in pool if r["role"] == "fit"}
        self.assertTrue(train)
        self.assertTrue(train.isdisjoint(targets))
        self.assertEqual({r["key"] for r in read("repurpose/views.csv.gz")}, ids)

    def test_other_cells_replay(self):
        subprocess.run(
            [sys.executable, "-B", str(self.folder / "other_cells.py"), "--check"],
            check=True,
        )
        rows = read("repurpose/other_cells.csv")
        self.assertEqual(
            len(rows), {"copd": 2, "osteo": 4, "alz": 7}[self.summary["study"]]
        )
        both = {
            r["name"] for r in rows if r["target_call"] == r["earlier_call"] == "pass"
        }
        self.assertEqual(
            both,
            {"azacitidine", "decitabine"}
            if self.summary["study"] == "osteo"
            else set(),
        )

    def test_locked_predictions_and_all_selections(self):
        self.assertEqual(
            sha256(self.lists.read_bytes()).hexdigest(), self.frozen["picks_sha256"]
        )
        for path, digest in self.frozen["hashes"].items():
            self.assertEqual(
                sha256((self.folder / path).read_bytes()).hexdigest(), digest, path
            )
        ranks = [r for r in read("repurpose/rankings.csv") if r["role"] == "listed"]
        perf = {r["method"]: r for r in read("repurpose/performance.csv")}
        hits = {
            r["key"] for r in self.rows if float(r["target"]) > self.frozen["cutoff"]
        }
        self.assertEqual(len(hits), self.summary["passes"])
        self.assertEqual(set(self.picks), set(perf))
        for name, ids in self.picks.items():
            order = sorted(ranks, key=lambda r: (-float(r[name]), r["key"]))
            self.assertEqual(len(ids), 10, name)
            self.assertEqual([r["key"] for r in order[:10]], ids, name)
            self.assertEqual(int(perf[name]["hits"]), len(hits.intersection(ids)), name)

    def test_browser_csv_and_sort_orders(self):
        site = (ROOT / "docs/index.html").read_text()
        with (ROOT / "docs/medicines.csv").open(newline="") as f:
            downloads = list(csv.DictReader(f))
        self.assertEqual(len(downloads), len(self.rows))
        for r, export in zip(self.rows, downloads):
            self.assertEqual(export, {name: r[name] for name in export})
            self.assertIn('id="drug-' + r["key"] + '"', site)
            self.assertEqual(
                r["target_call"] == "pass", float(r["target"]) > self.frozen["cutoff"]
            )
            if not r["lower"]:
                self.assertEqual(r["two_doses"], "unknown")
        for field, label in explorer.RANKS.items():
            self.assertIn(label, site)
            ordered = sorted(downloads, key=lambda r: int(r[field]))
            self.assertEqual(
                [int(r[field]) for r in ordered], list(range(1, len(ordered) + 1))
            )
            self.assertEqual(
                [r["key"] for r in ordered[:10]], self.picks[explorer.METHOD[field]]
            )

    def test_decision_and_missing_information(self):
        # Reconstruct the decision independently of the display labels.
        passed = missed = missing = 0
        for r in self.rows:
            if r["pair"] == "fail" or (
                r["pair"] == "pass" and r["pair_growth"] == "warning"
            ):
                expected = "Fell short"
                missed += 1
            elif r["pair"] == "pass" and r["pair_growth"] == "clear":
                expected = "Passed both checks"
                passed += 1
            else:
                expected = "Too little data"
                missing += 1
            self.assertEqual(decision.OUTCOMES[r["exposure"]][0], expected, r["name"])
            if r["exposure"] == "no peak" and r["second_result"] == "RNA miss":
                expected = decision.MISS
            elif r["name"] == "azacitidine" and self.summary["study"] == "osteo":
                expected = decision.MIXED
            self.assertEqual(decision.outcome(r)[0], expected, r["name"])
            self.assertIn(f'class="result">{expected}</td>', explorer.row(r))
        self.assertEqual(passed, self.summary["cleared_rna_and_growth_at_peak"])
        self.assertEqual(missed, self.summary["two_levels_within_peak"])
        self.assertEqual(
            (passed, missed, missing),
            {"copd": (0, 99, 341), "osteo": (0, 71, 115), "alz": (0, 4, 168)}[
                self.summary["study"]
            ],
        )
        n = {"copd": 18, "osteo": 11, "alz": 2}[self.summary["study"]]
        different = int(self.summary["study"] == "osteo")
        table = decision.table(self.rows)
        self.assertEqual(
            table, (self.folder.parent / "coverage/current.csv").read_text()
        )
        chart = decision.results(study.NAME, self.rows)
        self.assertEqual(
            chart.rows,
            [
                (decision.MIXED if different else decision.PASS, str(different)),
                ("Fell short", str(missed + n)),
                ("Too little data", str(missing - n - different)),
            ],
        )
        # A real pass would require a new headline, not a silent count change.
        with self.assertRaises(ValueError):
            decision.results(study.NAME, [{"exposure": "both clear"}])
        with self.assertRaises(KeyError):
            decision.outcome({"exposure": "new category"})

    def test_additions_leave_original_model_and_decisions_intact(self):
        site = (ROOT / "docs/index.html").read_text()
        current = explorer.expanded(self.rows)
        expected = {"copd": (89, 27, 385), "osteo": (143, 58, 188), "alz": (21, 2, 185)}
        count, extra_miss, missing = expected[self.summary["study"]]
        new = current[len(self.rows) :]
        self.assertEqual(len(new), count)
        self.assertEqual(len(current), len({r["key"] for r in current}))
        self.assertEqual(len(current), site.count('<tr id="drug-'))
        self.assertEqual(
            sum(decision.outcome(r)[0] == decision.MISS for r in new), extra_miss
        )
        self.assertEqual(
            sum(decision.outcome(r)[0] == decision.UNKNOWN for r in current), missing
        )
        table = decision.table(current)
        self.assertEqual(
            table, (self.folder.parent / "extended/current.csv").read_text()
        )
        for r in new:
            self.assertTrue(r["added"])
            self.assertTrue(set(explorer.RANKS).isdisjoint(r))
            self.assertIn('data-ranks=""', explorer.row(r))
            self.assertIn('id="drug-' + r["key"] + '"', site)
            self.assertEqual(
                decision.outcome(r)[0],
                decision.MISS if r["result"] == "RNA miss" else decision.UNKNOWN,
            )
        if self.summary["study"] == "osteo":
            b = next(r for r in new if r["name"] == "bortezomib")
            self.assertIn("second reliable reading", decision.outcome(b)[1])

    def test_published_decisions_and_measured_growth(self):
        website = (ROOT / "docs/index.html").read_text()
        current = decision.current(explorer.expanded(self.rows))
        self.assertEqual(
            decision.table(current), (ROOT / "docs/decisions.csv").read_text()
        )
        self.assertEqual(
            decision.table(current),
            (self.folder.parent / "parent_levels/current.csv").read_text(),
        )
        self.assertEqual(
            decision.table(decision.current(explorer.expanded(self.rows), snapshot="plasma_review")),
            (self.folder.parent / "plasma_review/current.csv").read_text(),
        )
        self.assertEqual(
            decision.table(decision.current(explorer.expanded(self.rows), snapshot="available_peaks")),
            (self.folder.parent / "available_peaks/current.csv").read_text(),
        )
        self.assertEqual(
            decision.table(decision.current(explorer.expanded(self.rows), snapshot="exposure_gaps")),
            (self.folder.parent / "exposure_gaps/current.csv").read_text(),
        )
        self.assertEqual(
            decision.table(
                decision.current(explorer.expanded(self.rows), snapshot="common_levels")
            ),
            (self.folder.parent / "common_levels/current.csv").read_text(),
        )
        self.assertEqual(
            decision.table(
                decision.current(
                    explorer.expanded(self.rows), snapshot="clinical_levels"
                )
            ),
            (self.folder.parent / "clinical_levels/current.csv").read_text(),
        )
        self.assertEqual(
            decision.table(
                decision.current(explorer.expanded(self.rows), snapshot="bounds")
            ),
            (self.folder.parent / "bounds/current.csv").read_text(),
        )
        expected = {
            "copd": (170, 359, 42),
            "osteo": (160, 168, 23),
            "alz": (10, 183, 34),
        }
        self.assertEqual(
            (
                sum(decision.outcome(r)[0] == decision.MISS for r in current),
                sum(decision.outcome(r)[0] == decision.UNKNOWN for r in current),
                sum(r["can_check"] for r in current),
            ),
            expected[self.summary["study"]],
        )
        for r in current:
            self.assertIn(explorer.row(r), website)
            self.assertEqual(decision.outcome(r)[0], r["audit"]["result"])
            if r["can_check"]:
                self.assertEqual(decision.outcome(r)[0], decision.UNKNOWN)
            if (
                r["audit"]["levels_in_range"] == "2"
                and r["audit"]["result"] == decision.UNKNOWN
            ):
                self.assertIn("too close", decision.outcome(r)[1])
            if r.get("material"):
                self.assertEqual(decision.outcome(r)[0], decision.UNKNOWN)
                self.assertEqual(decision.gap(r), "material")
                self.assertNotIn(r["key"], explorer.REPEATED | explorer.RECOVERED | explorer.FIXED)
                self.assertIn("Why we set the readings aside", explorer.row(r))
                if r["before_material"] == decision.MISS:
                    self.assertEqual((self.summary["study"], r["name"]), ("copd", "ranitidine"))
            elif r["audit"]["previous"] == decision.MISS:
                self.assertEqual(decision.outcome(r)[0], decision.MISS)

    def test_verdict_before_other_tests(self):
        title = "Our search picked three established COPD drugs."
        site = (ROOT / "docs/index.html").read_text()
        self.assertIn(f"<h2>{title}</h2>", site)
        self.assertLess(site.index(title), site.index('src="comparators.svg"'))
        self.assertLess(site.index('src="comparators.svg"'), site.index('id="trial-question"'))
        self.assertLess(site.index('id="trial-question"'), site.index('src="decision.svg"'))
        self.assertIn(clinical_chart().table(), site)
        self.assertIn("research.css?v=purpose-24", site)
        for row in ET.fromstring(clinical_chart().table()).findall("./tbody/tr"):
            self.assertEqual(tuple(el.attrib["data-label"] for el in row.findall("td")), clinical_chart().columns[1:])
        self.assertEqual((ROOT / "docs/everyday.svg").read_text(), everyday_chart.render())
        self.assertEqual((ROOT / "docs/second-gene.svg").read_text(), second_gene_chart.render())
        self.assertIn("current_v17/SECOND_GENE.md", site)
        self.assertIn("current_v17/COMPARATORS.md", site)
        self.assertIn("current_v17/INHALER.md", site)
        image = inhaler_chart.render()
        self.assertEqual((ROOT / "docs/inhaler.svg").read_text(), image)
        self.assertIn("58%", image)
        self.assertIn("Leave out VIM", image)
        self.assertEqual([n for _, n in inhaler_chart.rows()[0]], [1, 8, 9, 9])
        self.assertEqual(ET.fromstring(image).get("role"), "img")
        self.assertEqual((ROOT / "docs/comparators.svg").read_text(), comparators_chart.render())
        chart = clinical_chart()
        *_, rows = comparators_chart.table()
        self.assertEqual(rows, chart.rows)
        n, k = 6, 3
        self.assertEqual(len(chart.rows), len(rows))
        for j in (1, 2, 3):
            self.assertEqual(sum(row[j] <= k for row in chart.rows), k)
            self.assertTrue(all(1 <= row[j] <= n for row in chart.rows))
        self.assertIn('ParticleGAN 0.19.0', site)
        self.assertIn('ParticleGAN 0.19.1 reproduced all 18 current fits.', site)
        self.assertIn('CellGemma', site)
        self.assertIn('revefenacin', site.lower())
        self.assertIn('No drug passed both lab checks.', site)
        self.assertEqual(site.count('id="checks"'), 1)
        self.assertEqual(site.count('<details class="evidence">'), 2)
        self.assertIn('<option value="name">Name (A–Z)</option>', site)
        positions = [
            site.index(f'id="drug-{r["key"]}"')
            for r in sorted(self.rows, key=lambda r: r["name"].casefold())
        ]
        self.assertEqual(positions, sorted(positions))
        for path in [
            "README.md",
            "RESEARCH.md",
            "research/treatment/README.md",
            "research/treatment/repurpose/README.md",
        ]:
            doc = (ROOT / path).read_text()
            if "repurpose/" in path:
                self.assertIn("No drug passed both lab checks.", doc[:220])
            else:
                self.assertIn("We found a benefit our COPD ranking missed.", doc)
                self.assertTrue(doc.split("\n\n", 3)[2].startswith("**170 of 529 medicines**"))
                self.assertIn(title, doc)
            if "repurpose/" not in path:
                images = [line for line in doc.splitlines() if line.startswith("![")]
                self.assertIn("same-question.svg", images[0])
                self.assertIn("target-forecast.svg", images[1])
                self.assertIn("blood-pressure.svg", images[2])
                self.assertIn("matched-reports.svg", images[3])
                alt = images[4]
                self.assertIn("comparators.svg", alt)
                self.assertIn("No drug passed both lab checks.", doc)
                self.assertIn("ParticleGAN 0.19.0", doc)
                self.assertIn("ParticleGAN 0.19.1 reproduced all 18 current fits.", doc)
                self.assertIn("CellGemma", doc)
                alt = next(l for l in doc.splitlines() if l.startswith("![") and "decision.svg" in l)
                for label, count in decision.results(
                    study.NAME, decision.current(explorer.expanded(self.rows))
                ).rows:
                    self.assertIn(
                        count
                        + " "
                        + label.lower().replace(
                            "too little data", "had too little data"
                        ),
                        alt,
                    )

    def test_in_range_and_replicate_counts(self):
        expr = read("repurpose/in_range.csv")
        self.assertTrue(all(float(r["pert_dose"]) <= float(r["unbound"]) for r in expr))
        counts = {r["key"] for r in expr if r["supported"] == "True"}
        self.assertEqual(
            counts,
            {
                r["key"]
                for r in expr
                if r["outcome"] == "pass" and r["growth"] == "clear"
            },
        )
        nearby = read("repurpose/nearby.csv")
        for f in (1.05, 1.10, 1.20):
            rows = [r for r in nearby if float(r["factor"]) == f]
            self.assertEqual({r["key"] for r in rows}, counts)
            for r in rows:
                self.assertEqual(
                    r["consistent"] == "True",
                    int(r["series"]) >= 2 and r["n"] == r["passing"],
                )
        matched = sum(
            r["supported"] == "True" and r["generated_supported"] == "True"
            for r in expr
        )
        self.assertEqual(
            (len(expr), len(counts), matched),
            {"copd": (582, 8, 8), "osteo": (428, 2, 2), "alz": (25, 3, 2)}[
                self.summary["study"]
            ],
        )

    def test_headline_has_a_measured_denominator(self):
        views = read("repurpose/views.csv.gz")
        if self.summary["study"] == "copd":
            entries = read("repurpose/mechanisms.csv")
            sets = [
                {
                    r["key"]
                    for r in entries
                    if r["gene"] == g and r["actionType"] == "INHIBITOR"
                }
                for g in ["MAP2K1", "MAP2K2"]
            ]
            self.assertEqual(*sets)
            group = sets[0]
            measured = {r["key"] for r in self.rows if r["lower"]}
            passed = {r["key"] for r in self.rows if r["two_doses"] == "pass"}
            self.assertEqual((len(group & measured), len(group & passed)), (5, 3))
            self.assertEqual((len(measured - group), len(passed - group)), (236, 1))
            self.assertTrue(
                all(
                    r["growth_10"] == "warning"
                    for r in self.rows
                    if r["key"] in group | passed
                )
            )
        elif self.summary["study"] == "osteo":
            series = read("repurpose/series.csv.gz")
            for drug, first in (("decitabine", 0.37), ("azacitidine", 3.33)):
                levels = [
                    float(r["pert_dose"])
                    for r in series
                    if r["series"] == "LJP008"
                    and r["name"] == drug
                    and float(r["rna"]) > self.frozen["cutoff"]
                ]
                self.assertAlmostEqual(min(levels), first)
        else:
            both = [r for r in views if r["joint"] and r["target_call"] == "pass"]
            self.assertEqual(sum(bool(r["joint"]) for r in views), 109)
            self.assertEqual(len(both), 8)
            self.assertTrue(all(float(r["ab42"]) > 0.8 for r in both))
            self.assertEqual(
                [r["name"] for r in views if r["joint"] == "True"], ["trifluoperazine"]
            )


if __name__ == "__main__":
    unittest.main()
