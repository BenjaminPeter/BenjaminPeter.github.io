# Supplementary Table 1 genotype access audit

The [annotated table](data/studies-access.csv) preserves the published study names and counts. The public AEA count comes from exact source labels in the later [Shastry, Musiani and Novembre deposit](https://zenodo.org/records/15007585). The file inventory records the exact acquisition links, byte counts, checksums and validation. The genotype files are stored in the local project under `data/downloads/`. The offline companion carries the audit and source links.

## Verified public AEA panel

The deposit contains 4,070 individuals and 19,954 markers with PLINK genotypes, provenance, coordinates and an outer polygon. It spans 21 of the 27 Table S1 source studies. The original AEA analysis reported 4,697 individuals and 19,972 markers. The public release is short by 627 individuals and 18 markers relative to those published totals. It is a processed panel and does not provide the seven original panel inputs. In particular, zero in the public AEA column describes this deposit. It does not establish that the study produced no public data. [Public dataset description](https://doi.org/10.5061/dryad.p8cz8wb18).

Each of the seven dataset files matches the size and MD5 listed in the Zenodo record. PLINK dimensions and coordinate row count were checked. All 4,070 individual IDs match between the FAM and the provenance table in row order. Ten family labels differ, so the audit uses the unique individual ID to verify row alignment. Study name dates and spelling are linked explicitly in `data/study-sources.tsv`.

## Original study releases and remaining gaps

- Eleven [Estonian Biocentre](https://evolbio.ut.ee/) PLINK releases were acquired. All eleven passed binary dimension checks, and the published source FAM files contain exact original-ID matches for every public AEA individual assigned to those studies. The separate 2015 combined file used by Peter et al. (`Data_for_Ben`) is still needed for a direct rerun. IDs alone cannot establish genotype identity.
- The [Reich Lab public Human Origins release](https://reich.hms.harvard.edu/publications) contains public EIGENSTRAT `vdata` files. The full release used by Peter et al. requires a signed access letter and the usage conditions described by [Lazaridis et al.](https://doi.org/10.1038/nature13673).
- The [Cardona GEO record](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE55586) lists a processed matrix and a separate raw array signal archive. The processed matrix is the genotype input audited here.
- [POPRES](https://www.ncbi.nlm.nih.gov/projects/gap/cgi-bin/study.cgi?study_id=phs000145) requires dbGaP approval. [Reich et al. 2011](https://ega-archive.org/datasets/EGAD00010002302) has an EGA request route with use restricted to population history. Peter et al. received the Tibetan inputs from Choongwon Jeong and Anna Di Rienzo with author permissions. The [public Jeong Dryad file](https://doi.org/10.5061/dryad.77v30) is listed for 53 individuals, but the download returned HTTP 403 during the audit.
- The BIOTEC PanSNP and historical Paschou and Xing links did not provide valid genotype files. The table records the available AEA counts and the alternate source pages. A copy of the original merged genotypes, the original panel and sample selections, and the analysis configuration would still be needed for an exact rerun. [Original merge archive and missing files](https://github.com/NovembreLab/eems-merge/tree/584b6a79c04bffe49d70eb9d05ad689853a78070).
- The University of Chicago archive for the later FEEMSmix paper was inspected and contained the supplementary PDF and TIFF files. The genotype data came from the separate Zenodo deposit. [UChicago archive](https://knowledge.uchicago.edu/records/hmb85-8q314).

From the project root, run `python analysis/audit_study_access.py` against the acquired files to regenerate the CSVs. The Cardona gzip validation reads the full stream. The audit script uses the Python standard library.
