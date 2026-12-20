"""Record short population and design qualifiers for the protocol-defined comparisons."""

import argparse

import pandas as pd

from multi_collect import directory, entry, inputs, reg, snapshot
from multi_screen import screen_hash


def mapping(source):
    result = {}
    for label, nums in source.items():
        for token in nums.split():
            if "NCT" + token in result:
                raise ValueError("Repeated study " + token)
            result["NCT" + token] = label
    return result


LUNG = mapping(
    {
        "Moderate to severe": "00168831 00358436 00363896 00528996 00792805 00794157 00824382 00891462 01001494 01045161 01068600 01072448 01566604 01706536 01778062 02040792 04701983",
        "FEV1 at most 50% predicted": "00297102 00297115 01329029",
        "FEV1 40 to 70% predicted": "00313209 00424268",
        "FEV1 below 80% predicted": "00628862 00782210 00782509",
        "FEV1 35 to 70% predicted": "00676052",
        "FEV1/FVC below 0.70": "00917150",
        "At least a year of symptoms": "00949975",
        "COPD for at least two years": "01006616",
        "FEV1 25 to 70% predicted": "01030965",
        "FEV1 at most 80% predicted": "01218126",
        "FEV1 below 50% predicted": "01313494",
        "FEV1 at most 70% predicted": "01387230 01772134 02119286 02257372",
        "Acute respiratory symptoms up to seven days": "01483625",
        "FEV1 at least 30% and below 80% predicted": "01709864 01715298",
        "FEV1 above 20% up to 65% predicted. Primary comparison at baseline eosinophils ≥220/µL": "02138916 02155660",
        "FEV1 below 80% predicted and above 0.7 L": "02347761 02347774",
        "FEV1 at least 40% predicted": "03034967",
        "Acute flare requiring escalation of therapy": "03345407",
        "FEV1 40 to 80% predicted": "03443414",
        "FEV1 30 to 70% predicted": "03937479 04535986",
        "FEV1 above 20% up to 80% predicted. Eosinophil criteria": "04133909",
        "FEV1 above 30% up to 70% predicted. Eosinophils ≥300/µL at entry": "04456673",
        "FEV1 at least 20% and below 80% predicted": "05037929 05595642",
        "Severity unclear from entry fields": "00132730 00168844 01227278 02459080 02512510 04072887",
    }
)
TOBACCO = mapping(
    {
        "Unclear": "00132730 00168844 00297102 00297115 00313209 00358436 00363896 00424268 01778062 02459080 02512510",
        "Current or former": "00891462 00949975 01045161",
        "Any reported history": "01483625",
        "Over 10 pack-years": "00528996 00782210 00782509 00824382 01006616",
        "At least 20 pack-years": "00794157 00917150",
        "At least 20 pack-years. Current or quit at least a year ago": "01329029",
        "At least 10 pack-years. Current or quit at least a year ago": "01313494",
        "At least 10 pack-years. Quit at least six months earlier": "04701983",
        "At least 10 pack-years": "00168831 00628862 00676052 00792805 01001494 01030965 01068600 01072448 01218126 01227278 01387230 01566604 01706536 01709864 01715298 01772134 02040792 02119286 02138916 02155660 02257372 02347761 02347774 03034967 03345407 03443414 03937479 04072887 04133909 04456673 04535986 05037929 05595642",
    }
)
RATES = mapping(
    {
        "At least two moderate or at least one severe flare": "02138916 02155660 04133909 04456673 04701983",
        "At least two moderate or severe flares": "01329029 05037929 05595642",
        "At least one moderate or severe flare": "01227278",
    }
)
BONE = mapping(
    {
        "Postmenopausal for at least five years": "00112437",
        "Ambulatory postmenopausal women with low density": "00306189",
        "Older adults with previous vertebral fragility fractures": "00680953",
        "Extension in women previously given zoledronic acid. Continued treatment versus stopping": "00718861",
        "Postmenopausal women with prior or current alendronate": "00885170",
        "Postmenopausal women with at least three years of oral bisphosphonate exposure": "01803607",
        "Postmenopausal Japanese women with osteoporosis": "01992159",
        "Postmenopausal women of Chinese origin": "02014467",
        "Ambulatory men aged 55 to 90": "02186171",
    }
)
BRAIN = mapping(
    {
        "Mild to moderate, MMSE 10 to 26": "00348140",
        "Mild to moderate": "00359944 00594568 01739348",
        "MMSE 10 to 20": "00423085",
        "MMSE 16 to 26": "00667810",
        "MMSE 10 to 22": "00814801",
        "Moderate to severe, MMSE range amended": "00857649",
        "MMSE 12 to 21 on a cholinesterase inhibitor": "01324518",
        "Early disease including mild cognitive impairment": "01767311 02880956 02956486 03289143 03443973 04619420",
        "Mild to moderate, stable donepezil": "01955161 02006641",
        "Prodromal Alzheimer’s disease": "02240693",
        "MMSE 20 to 30": "02245737",
        "MMSE 21 to 26": "02615002",
        "MMSE at least 22": "03114657",
        "MMSE 20 to 28 or an allowed equivalent": "03367403",
        "Progressive memory change for over six months": "03518073",
        "MMSE at least 20, delayed memory index at most 85": "03817684",
        "MMSE 16 to 27": "05026177",
    }
)


def run(write):
    snapshot("context", False, False)
    for d, labels in zip(("copd", "osteo", "alz"), (LUNG, BONE, BRAIN), strict=True):
        group = inputs(d)
        group = group[~group.status.eq("exclude")]
        if set(group.trial) != set(labels) or (
            d == "copd"
            and (
                set(TOBACCO) != set(labels)
                or set(group[group.family.eq("rate")].trial) != set(RATES)
            )
        ):
            raise ValueError(
                (d, set(group.trial) ^ set(labels), set(TOBACCO) ^ set(LUNG))
            )
        details = []
        for record in group.itertuples():
            n = record.trial
            population = entry(n, "context")["eligibilityModule"]
            test = entry(n, "protocol")["outcomesModule"]["primaryOutcomes"][
                record.primary_ordinal - 1
            ]
            if screen_hash(test) != record.measure_sha:
                raise ValueError("Outcome changed")
            details.append(
                {
                    "trial": n,
                    "sex": population.get("sex", "Unknown"),
                    "minimum_age": population.get("minimumAge", "Unknown"),
                    "maximum_age": population.get("maximumAge", "Unknown"),
                    "smoking": TOBACCO.get(n, ""),
                    "flare_requirement": RATES.get(n, ""),
                    "eligibility": labels[n],
                    "protocol": "https://clinicaltrials.gov/study/"
                    + n
                    + "#participation-criteria",
                }
            )
        reg.save(directory(d) / "eligibility.csv", pd.DataFrame(details), write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check", action="store_true")
    run(not p.parse_args().check)
