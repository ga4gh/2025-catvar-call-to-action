import json
import pandas as pd


def load_json(file):
    with open(file) as fp:
        data = json.load(fp)
    return data


def write_json(data, file):
    json_object = json.dumps(data, indent=2)
    with open(file, "w") as outfile:
        outfile.write(json_object)


approvals_annotated = "fda_indications.annotated.tsv"
variants_annotated = "variant_categories.annotated.tsv"
variants_constraints = "variant_categories.constraints.tsv"

output = "summary.json"

approvals = pd.read_csv(approvals_annotated, sep="\t", index_col=False)
approvals = approvals.loc[
    approvals["categorical_variants"].dropna().index, :
].reset_index(drop=True)
variants = pd.read_csv(variants_annotated, sep="\t", index_col=False)
expressibility = pd.read_csv(variants_constraints, sep="\t", index_col="categorical variant")[
    "expressibility"
]
missing = set(variants["entity"]) - set(expressibility.index)
if missing:
    raise ValueError(f"Missing from {variants_constraints}: {sorted(missing)}")

approval_columns = [
    "application_number",
    "drug_name_brand",
    "drug_name_generic",
    "indication",
    "raw_biomarkers",
    "url",
    "categorical_variants",
]

categorical_variant_delimiter = "; "
approval_variants = approvals["categorical_variants"].str.split(
    categorical_variant_delimiter
)

records = []
matched_indices = {}
for index in variants.index:
    series = variants.loc[index, :]
    variant = str(series.loc["entity"])

    # Exact match on each delimited entry; a substring match would count
    # e.g. "IDH1 variants" inside "susceptible IDH1 variants".
    is_match = approval_variants.apply(lambda entries: variant in entries)
    matched_indices[variant] = approvals.index[is_match].tolist()
    relevant_approvals = approvals.loc[is_match, approval_columns]
    relevant_approvals = relevant_approvals.to_dict("records")

    with pd.option_context("future.no_silent_downcasting", True):
        categories = (
            series.drop("entity").sort_index().fillna(value=False).to_dict()
        )

    record = {
        variant: {
            "categories": categories,
            "cat_vrs_expressibility": expressibility.loc[variant],
            "relevant_approvals": relevant_approvals,
            "relevant_approvals_count": len(relevant_approvals),
        }
    }
    records.append(record)

    print(
        f"{variant}: {pd.Series(categories)[pd.Series(categories)].shape[0]} categories and {len(relevant_approvals)} relevant approvals"
    )

write_json(data=records, file=output)

# Collapse entities that differ only by gene (e.g., BRCA1 and BRCA2), for
# the figure. Approvals are counted once per collapsed
# entity, even if they cite more than one of its members.
collapse_map = {
    "(suspected) deleterious BRCA1 variants": "(suspected) deleterious BRCA1/2 variants",
    "(suspected) deleterious BRCA2 variants": "(suspected) deleterious BRCA1/2 variants",
    "(suspected) deleterious gBRCA1 variants": "(suspected) deleterious gBRCA1/2 variants",
    "(suspected) deleterious gBRCA2 variants": "(suspected) deleterious gBRCA1/2 variants",
    "deleterious BRCA1 variants": "deleterious BRCA1/2 variants",
    "deleterious BRCA2 variants": "deleterious BRCA1/2 variants",
    "PDGFRA rearrangements": "PDGFRA/B rearrangements",
    "PDGFRB rearrangements": "PDGFRA/B rearrangements",
    "TSC1 variants": "TSC1/2 variants",
    "TSC2 variants": "TSC1/2 variants",
    "NTRK1 fusions": "NTRK fusions",
    "NTRK2 fusions": "NTRK fusions",
    "NTRK3 fusions": "NTRK fusions",
}
output_collapsed = "summary.collapsed.json"

collapsed = {}
for record in records:
    variant, value = next(iter(record.items()))
    name = collapse_map.get(variant, variant)
    if name not in collapsed:
        collapsed[name] = {
            "categories": value["categories"],
            "cat_vrs_expressibility": value["cat_vrs_expressibility"],
            "indices": [],
        }
    elif collapsed[name]["categories"] != value["categories"]:
        raise ValueError(f"{variant} has different categories than {name}")
    elif collapsed[name]["cat_vrs_expressibility"] != value["cat_vrs_expressibility"]:
        raise ValueError(f"{variant} has different Cat-VRS expressibility than {name}")
    for approval_index in matched_indices[variant]:
        if approval_index not in collapsed[name]["indices"]:
            collapsed[name]["indices"].append(approval_index)

collapsed_records = []
for name, value in collapsed.items():
    relevant_approvals = approvals.loc[
        sorted(value["indices"]), approval_columns
    ].to_dict("records")
    collapsed_records.append(
        {
            name: {
                "categories": value["categories"],
                "cat_vrs_expressibility": value["cat_vrs_expressibility"],
                "relevant_approvals": relevant_approvals,
                "relevant_approvals_count": len(relevant_approvals),
            }
        }
    )

write_json(data=collapsed_records, file=output_collapsed)
