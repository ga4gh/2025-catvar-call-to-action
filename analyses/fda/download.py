import argparse
import json

import pandas as pd
import requests

parser = argparse.ArgumentParser()
parser.add_argument(
    "--indications",
    required=True,
    help="Path to a local Molecular Oncology Almanac indications.json, used for raw_biomarkers",
)
args = parser.parse_args()

with open(args.indications, "r") as handle:
    raw_biomarkers = {
        indication["id"]: indication.get("raw_biomarkers")
        for indication in json.load(handle)
    }

request = "https://api.moalmanac.org/indications?agent_id=agent:org:fda"
response = requests.get(url=request)
data = response.json()

records = []
for indication in data["data"]:
    document = indication["reportedIn"][0]
    doc_ext = {
        extension["name"]: extension["value"]
        for extension in document["extensions"]
    }
    record = {
        "application_number": doc_ext.get("regulatory_identifier"),
        "drug_name_brand": doc_ext.get("drug_name_brand"),
        "drug_name_generic": doc_ext.get("drug_name_generic"),
        "url": document["urls"][0],
        "indication": indication["description"],
        "raw_biomarkers": raw_biomarkers.get(indication["id"]),
        "involves_categorical_variants": None,
        "categorical_variants": None,
    }
    records.append(record)
records = pd.DataFrame(records)
records.to_csv("fda_indications.raw.tsv", sep="\t", index=False)
