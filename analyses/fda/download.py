import pandas as pd
import requests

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
        "raw_biomarkers": (
            indication["raw_biomarkers"]
            if "raw_biomarkers" in indication.keys()
            else None
        ),
        "involves_categorical_variants": None,
        "categorical_variants": None,
    }
    records.append(record)
records = pd.DataFrame(records)
records.to_csv("fda_indications.raw.tsv", sep="\t", index=False)
