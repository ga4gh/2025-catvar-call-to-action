# ClinVar

To characterize the expressions per Allele in ClinVar, we download the `hgvs4variation.txt.gz` output from ClinVar. More information can be found through [ClinVar's ftp README](https://ftp.ncbi.nlm.nih.gov/pub/clinvar/tab_delimited/README). Information on identifiers in ClinVar is [available through their documentation](https://www.ncbi.nlm.nih.gov/clinvar/docs/identifiers/).

This analysis currently uses the version released on 2026-15-15 (md5: f8c7db8021c384d613c91ea8d6257d11).

## Download data

To download from ClinVar and extract the file:

```bash
curl -O https://ftp.ncbi.nlm.nih.gov/pub/clinvar/tab_delimited/hgvs4variation.txt.gz
curl -O https://ftp.ncbi.nlm.nih.gov/pub/clinvar/tab_delimited/hgvs4variation.txt.gz.md5
gunzip -dk hgvs4variation.txt.gz
```

## Create visualization

The Jupyter notebook [expressions-per-allele.ipynb](./expressions-per-allele.ipynb) was written to generate a histogram of total HGVS expressions (both nucleotide and protein) per Allele ID. The x-axis was adjusted to use log-spaced bins for interpretability. The output figure was produced as both a .png and .svg: [clinvar-expressions-per-AlleleID.png](./clinvar-expressions-per-AlleleID.png) and [clinvar-expressions-per-AlleleID.svg](./clinvar-expressions-per-AlleleID.svg), respectively.
