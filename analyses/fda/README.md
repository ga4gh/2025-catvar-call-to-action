# US Food and Drug Administration

To characterize the number of oncology approvals by the US Food and Drug Administration, we reviewed fda approvals associated with a biomarker and categorized each as involving a broad class of genomic variation.

This analysis currently sources data from the [Molecular Oncology Almanac](https://dev.moalmanac.org), November 5th 2026 release. The following steps were performed to produce these results:

1. [Download and reformat data](#download-and-reformat-data)
2. [Annotate approvals for categorical variants](#annotate-approvals-for-categorical-variants)
3. [Extract categorical variants](#extract-categorical-variants)
4. [Annotate categorical variants for variant categories](#annotate-categorical-variants-for-variant-categories)
5. [Create summary file](#create-summary-file)
6. [Create visualization](#create-visualization)

## Download and reformat data

Regulatory approvals for oncology treatments from the [U.S. Food and Drug Administration](https://www.fda.gov/drugs/resources-information-approved-drugs/oncology-cancerhematologic-malignancies-approval-notifications) involving a biomarker were downloaded from the [Molecular Oncology Almanac](https://dev.moalmanac.org), 2026 November 5th release. These approvals were formatted into a tab delimited file, [fda_indications.raw.tsv](./fda_indications.raw.tsv), containing one approval per line with the following columns:

- `application_number`: The source drug's US FDA application number, prefixed by its application type (e.g., `NDA216793` or `BLA125514`).
- `drug_name_brand`: The brand name of the drug associated with the approval.
- `drug_name_generic`: The generic name of the drug associated with the approval.
- `indication`: The approval text from the US FDA.
- `url`: The url for the approval's drug's package insert which contains the approval.
- `raw_biomarkers`: The biomarker details as described in `indication`. Previously curated by the Molecular Oncology Almanac.
- `involves_categorical_variants`: None, a preallocated column.
- `categorical_variants`: None, a preallocated column.

```bash
python download.py --indications <path to moalmanac-db>/referenced/indications.json
```

**Note**: This also takes a local version of indications.json from moalmanac-db. We removed "raw_biomarkers" from being accessible through the API, so we re-annotate that value with a local copy of the referenced file with the `--indications` argument.

## Annotate approvals for categorical variants

The previously generated file of regulatory approvals, [fda_indications.raw.tsv](./fda_indications.raw.tsv), was copied to [fda_indications.annotated.tsv](./fda_indications.annotated.tsv). The latter file was manually reviewed to populate the `involves_categorical_variants` and `categorical_variants` columns, as follows:

- `involves_categorical_variants` (bool): A True or False label for if the approval cites a genomic variant with ambiguity (e.g., _BRAF_ V600 or t(_KMT2A_;v)), in contrast to a specific biomarker (e.g., _BRAF_ p.V600E or _BCR_::_ABL1_).
- `categorical_variants` (string): A formatted version of `raw_biomarkers` to group biomarkers cited. Multiple biomarkers per approval were delimited by a semicolon and space, `; `. For example, "deleterious or suspected deleterious BRCA-mutated (BRCAm)" was standardized to "(suspected) deleterious BRCA1 variants; (suspected) deleterious BRCA2 variants".

Categorical variants were named using the following conventions:

- **Negations are ignored** For example, "no EGFR or ALK genomic tumor aberrations" was annotated as "EGFR variants; ALK variants", and "RAS wild-type" as "KRAS variants; NRAS variants".
- **Genes are split when the approval lists them**. For example, "BRCA" was annotated as _BRCA1_ and _BRCA2_, and "TSC1/2" as _TSC1_ and _TSC2_. A named gene set whose members are listed elsewhere, such as homologous recombination repair (HRR) genes, is kept as one categorical variant.
- **A "g" prefix marks a germline requirement** (e.g., "gBRCA1").

## Extract categorical variants

Next, categorical variants were extracted from [fda_indications.annotated.tsv](./fda_indications.annotated.tsv) and written to a new file that places one per line, [variant_categories.raw.tsv](./variant_categories.raw.tsv) using the script [extract_categorical_variants.py](./extract_categorical_variants.py). This script will additional print:

- The number of regulatory approvals involving a biomarker that cite a genomic variant with ambiguity.
- The above, as a fraction.
- The number of unique variant categories observed.

```bash
python extract_categorical_variants.py
```

With the November 5th 2026 release, 115 of 263 (43.73%) oncology approvals involving a biomarker cited a categorical variant, and 53 unique categorical variants were observed.

## Annotate categorical variants for variant categories

The previously generated file of variant categories, [variant_categories.raw.tsv](./variant_categories.raw.tsv), was copied to [variant_categories.annotated.tsv](./variant_categories.annotated.tsv). The latter file was then manually reviewed to add columns of variant categories that represent dimensions of categorical variation. Each column was populated with `TRUE` if the categorical variant listed in the `entity` column was constrained by that column's category. Every column has the same meaning for `TRUE`: the approval states this constraint. The following categories were identified from 53 reported variants:

- `allele_origin` - specifies an allele origin (e.g., germline).
- `gene` - specifies an involved gene or named gene set.
- `location` - specifies a location within the gene, such as an exon (e.g., _EGFR_ exon 19), a codon (e.g., _BRAF_ V600), or a protein domain (e.g., _ERBB2_ tyrosine kinase domain), but not the resulting change.
- `function` - specifies a functional effect on the gene product (e.g., activating).
- `pathogenicity` - specifies a pathogenicity requirement (e.g., deleterious, suspected deleterious).
- `tx_susceptibility` - specifies a therapeutic response requirement (e.g., susceptible, sensitizing, non-resistant).
- `variant_type` - specifies the type of genomic variation (e.g., deletion, insertion, internal tandem duplication, rearrangement, fusion).

## Create summary file

Next, a json file was created to summarize findings to an output file called [summary.json](./summary.json), using [fda_indications.annotated.tsv](./fda_indications.annotated.tsv), [variant_categories.annotated.tsv](./variant_categories.annotated.tsv), and [variant_categories.constraints.tsv](./variant_categories.constraints.tsv). Approvals are matched to a categorical variant only when it is one of the exact `; `-delimited entries in `categorical_variants`. The top level of the file are categories of variation (the column `entity` from [variant_categories.annotated.tsv](./variant_categories.annotated.tsv)), with nested keys for `categories` (dictionary of booleans), `cat_vrs_expressibility` (string), `relevant_approvals` (list of dictionaries), and `relevant_approvals_count` (integer). 

```bash
python generate_summary.py
```

For example:

```json
[
  {
    "(suspected) deleterious BRCA1 variants": {
      "categories": {
        "allele_origin": false,
        "function": false,
        "gene": true,
        "location": false,
        "pathogenicity": true,
        "tx_susceptibility": false,
        "variant_type": false
      },
      "cat_vrs_expressibility": "fully expressible",
      "relevant_approvals": [
        {
          "application_number": "NDA216793",
          "drug_name_brand": "Akeega",
          "drug_name_generic": "abiraterone acetate and niraparib",
          "indication": "AKEEGA is a combination of niraparib, a poly (ADP-ribose) polymerase (PARP) inhibitor, and abiraterone acetate, a CYP17 inhibitor indicated with prednisone for the treatment of adult patients with deleterious or suspected deleterious BRCA-mutated (BRCAm) metastatic castration-resistant prostate cancer (mCRPC). Select patients for therapy based on an FDA-approved test for AKEEGA.",
          "raw_biomarkers": "deleterious or suspected deleterious BRCA-mutated (BRCAm)",
          "url": "https://www.accessdata.fda.gov/drugsatfda_docs/label/2025/216793s001lbl.pdf",
          "categorical_variants": "(suspected) deleterious BRCA1 variants; (suspected) deleterious BRCA2 variants"
        },
        ...
      ],
      "relevant_approvals_count": 5
    }
  },
...
]
```

The same script also writes [summary.collapsed.json](./summary.collapsed.json), which uses the same format but merges categorical variants that differ only by gene. An approval is counted once per merged variant, even if it cites more than one of its members. The figures are made from this file, so they show 46 categorical variants rather than the 53 in [summary.json](./summary.json). The total number of approvals, 115, is the same in both files. Merging removes seven entries:

| Merged categorical variant | Categorical variants merged | Entries removed |
|---|---|---|
| (suspected) deleterious BRCA1/2 variants | (suspected) deleterious BRCA1 variants; (suspected) deleterious BRCA2 variants | 1 |
| (suspected) deleterious gBRCA1/2 variants | (suspected) deleterious gBRCA1 variants; (suspected) deleterious gBRCA2 variants | 1 |
| deleterious BRCA1/2 variants | deleterious BRCA1 variants; deleterious BRCA2 variants | 1 |
| TSC1/2 variants | TSC1 variants; TSC2 variants | 1 |
| PDGFRA/B rearrangements | PDGFRA rearrangements; PDGFRB rearrangements | 1 |
| NTRK fusions | NTRK1 fusions; NTRK2 fusions; NTRK3 fusions | 2 |

The merges are defined by `collapse_map` in [generate_summary.py](./generate_summary.py). The script stops with an error if the members of a merged categorical variant have different categories.

## Create visualization

Two figures were generated with the Jupyter notebook [visualize_categories.ipynb](./visualize_categories.ipynb) from [summary.collapsed.json](./summary.collapsed.json). Each plots the observed categorical variants against the categories they are constrained by as a grid, with the number of US FDA approvals that cite each categorical variant as a bar plot alongside. Categorical variants are sorted with those fully expressible in Cat-VRS first, then those partially expressible. Within each group, they are grouped by the categories they are flagged for, so that variants with the same pattern sit together, and then alphabetized. A separate row (or column), set slightly apart from the grid, shows whether each categorical variant is fully or partially expressible in Cat-VRS (see [Assess expressibility in Cat-VRS](#assess-expressibility-in-cat-vrs)).

- [fda_categorical_variants/](./fda_categorical_variants/) - double column (183 mm wide), with categorical variants as columns and category labels shown.
- [fda_categorical_variants.hide_categories/](./fda_categorical_variants.hide_categories/) - single column (89 mm wide), with categorical variants as rows and category labels hidden.

The figures follow _Nature_'s [formatting guide](https://www.nature.com/nature/for-authors/formatting-guide): Arial text at 5–7 pt, standard widths of 89 mm or 183 mm with heights under 170 mm, editable vector output, and raster output at 450 dpi. Each folder contains the same figure as `.eps`, `.pdf`, `.svg`, `.png`, `.transparent.png`, and `.ppt.png`. The `.ppt.png` file carries DPI metadata so that PowerPoint places it at its true printed width.

```bash
jupyter nbconvert --to notebook --execute --inplace visualize_categories.ipynb
```

## Assess expressibility in Cat-VRS

[variant_categories.constraints.tsv](./variant_categories.constraints.tsv) records whether each categorical variant can be expressed with Cat-VRS constraints. It has one row per categorical variant (`categorical variant`, matching `entity` in [variant_categories.annotated.tsv](./variant_categories.annotated.tsv)) and these columns:

- One column per Cat-VRS constraint (`defining_allele`, `defining_location`, `copy_count`, `copy_change`, `feature_context`, `function`, `adjacency`, `oncogenicity`, `pathogenicity`), populated with `TRUE` if the constraint is used to express the categorical variant.
- `expressibility` - `fully expressible` if every defining property is captured by a constraint, `partially expressible` if at least one is not, and `not yet expressible` if none are.
- `gap` - the property that is not captured by a constraint.

Genes are expressed with `feature_context`, exons, codons, and domains with `defining_location`, fusions with `adjacency`, activating variants with `function`, and deleterious variants with `pathogenicity`. The remaining gaps fall into three groups:

- Variant types without a matching constraint: rearrangements, deletions (_EGFR_ exon 19), insertions (_EGFR_ exon 20), exon skipping (_MET_ exon 14), and internal tandem duplications (_FLT3_).
- Properties that depend on evidence or context beyond the variant: allele origin (germline _BRCA1/2_) and therapeutic susceptibility (e.g., susceptible _IDH1_). These are noted as `(va-spec)`, as they are in scope of the GA4GH Variant Annotation Specification rather than Cat-VRS, and are counted as partially expressible.
- Co-occurring variants across a named gene set (HRR genes).

Of the 53 categorical variants, 34 are fully expressible and 19 are partially expressible. 71 of the 115 approvals cite only fully expressible categorical variants.

[generate_summary.py](./generate_summary.py) copies `expressibility` into both summary files as `cat_vrs_expressibility`, and stops with an error if a categorical variant is missing from this file or if merged categorical variants differ in expressibility.
