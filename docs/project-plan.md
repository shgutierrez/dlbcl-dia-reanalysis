# dlbcl-dia-reanalysis — project plan

**Integrative reanalysis of public DIA/SWATH proteomes of diffuse large B-cell lymphoma**

> **Status:** active — project starting (December 2026)
> **Nature:** reanalysis of public data, 100% computational
> **Sister project:** `lnc-orf-lymphoma` (paused, planned to follow this one)

---

## In one sentence

Harmonize the label-free DLBCL proteomes already deposited in public repositories and test whether the prognostic signatures published from them survive a joint analysis with greater statistical power.

## The question

Do the candidate prognostic protein markers in DLBCL, described in small, independent cohorts, replicate when the data are reanalyzed together under a single pipeline?

The question is informative either way. If they replicate, the markers become stronger and gain multi-cohort support. If they do not, a methodological warning the field needs to hear gets documented, because these signatures are still being cited.

## Why this is a real gap

Three pieces of evidence, gathered in December 2026:

**1. The data exist and have never been integrated.** A PubMed search for meta-analyses or integration of public lymphoma proteomics datasets returns zero articles. Each deposit has only been analyzed by the group that generated it.

**2. The DIA collection in lymphoma is small and therefore tractable.** In PRIDE, of the 345 projects matching the search "lymphoma" (214 with an annotated lymphoid disease), only 19 belong to the DIA universe: 11 annotated as data-independent acquisition, 6 as SWATH and 2 as diaPASEF. That is less than 10% of the lymphoid collection, which means the complete set of integrable data fits in a one-person project.

**3. The authors themselves flag statistical fragility.** In the largest of these studies, a survival analysis of 16 proteins in two extracerebral DLBCL cohorts found six proteins with a consistent trend (ZAP70, CRYAB, GOLM1, MPO, MAP1A and UCHL1), but the text notes that the p-values are, in most cases, not very significant, attributing this to the small size of the cohorts available for a rare disease. The numbers confirm it: the 113 SWATH maps come from only 41 Swiss patients, with validation in 52 Chinese patients ([Zhu 2019](https://doi.org/10.1002/1878-0261.12570)).

These are therefore suggestive, underpowered signatures that have been published, deposited and never jointly re-evaluated.

## The data

| Accession | What it is | Material | Relevance |
|---|---|---|---|
| **PXD014943** | 113 SWATH maps of DLBCL in FFPE, PCT-SWATH workflow; Swiss cohort (41 patients, follow-up up to 125 months). The Chinese cohort of the same study (52 patients, up to 100 months) is not in this deposit | FFPE, lymph node / tissue | Core of the project. Source of the six candidate survival proteins |
| **PXD012317** | Cell-of-origin (COO) classification in FFPE by label-free nanoLC-SWATH-MS | FFPE, primary B cells | 8-protein signature derived from 780 proteins quantified in 42 training cases, with r = 0.873 between predicted and true GCB scores; validated in cohorts of 42 and 31 cases ([Reinders 2020](https://doi.org/10.1038/s41598-020-64212-z)) |
| **PXD004936** | Metaboproteomics comparing Burkitt and DLBCL | Cell lines + cryosections + FFPE | 2315 proteins quantified by nanoLC-SWATH-MS in cultured cells and cryosections ([Schwarzfischer 2017](https://doi.org/10.1021/acs.jproteome.6b00164)) *(not read in full)* |

Secondary candidates, to assess later: **PXD025756** (primary CLL), **PXD051795** (single-cell-type spatial proteomics in lymph node), **PXD036735** (plasma extracellular vesicle proteome in DLBCL).

All are CC0 in PRIDE, except **PXD004936**, which is under the [EBI terms of use](https://www.ebi.ac.uk/about/terms-of-use) (checked on 2026-12-29).

## Work plan

**Phase 0 — reconnaissance.** Download the full metadata and quantification matrices for the three accessions. Map what each deposit actually provides: processed matrix, raw files, spectral library, clinical annotation. Decide up front whether integration will happen at the level of the published matrices or by reprocessing the raw files. These are two projects of very different effort, and the choice defines everything else.

**Phase 1 — harmonization.** Unify protein identifiers (UniProt as reference, with an explicit record of what does not map). Reconcile clinical annotations: subtype, COO, outcome, follow-up time. Document every loss of samples and proteins, with the reason.

**Phase 2 — quality control and batch effects.** Characterize the cohort effect before any test. Instrument, laboratory and preparation workflow are expected to dominate the variance, because the cohorts were generated on different platforms and in different countries. Evaluate batch correction and, just as important, evaluate the risk that correction removes biological signal when batch and clinical group are partially confounded.

**Phase 3 — the question.** Joint survival modeling for the six candidate proteins, with the model specified before looking at the result. Compare with what was originally reported. In parallel, test the transferability of the 8-protein COO signature across cohorts.

**Phase 4 — delivery.** Reproducible repository, report, figures.

## Methodological risks to declare

- **Confounding between batch and biology.** If the cohorts differ in subtype or treatment pattern, correcting for batch may erase the effect of interest. This needs to be made explicit and tested, not just mentioned.
- **Missing values.** Even in DIA, protein overlap between studies will be partial. The imputation strategy, or the decision not to impute, changes the result and must be justified and tested in sensitivity analyses.
- **"Best flier peptide" quantification.** The largest study represents each protein's abundance by a single representative peptide. If the reanalysis uses a different aggregation rule, the values will not be directly comparable to the published ones, and that alone is a finding worth reporting.
- **Incomplete clinical annotation.** Survival reanalysis depends on metadata that is not always deposited with the data. Check this in Phase 0, before investing in the other phases.
- **Confirmation bias.** A "did not replicate" outcome is as publishable as the opposite, but only if the analysis plan was fixed beforehand. Record analytical decisions in dated commits (see [`decisions/`](decisions/)).

## Definition of done

A reproducible repository covering download, harmonization, QC and modeling; a report with the verdict on the six candidate proteins; and a harmonized matrix of DLBCL proteomes made available as a reusable resource, which is in itself a contribution to the field and the technical foundation of the sister project.

## References

Read in full:

- [Zhu 2019](https://doi.org/10.1002/1878-0261.12570) — *High-throughput proteomic analysis of FFPE tissue samples facilitates tumor stratification.* Mol Oncol 13(11):2305-2328. Source of PXD014943; MPO and the other survival candidates. Free at [PMC6822243](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC6822243/)
- [Reinders 2020](https://doi.org/10.1038/s41598-020-64212-z) — *Platform independent protein-based cell-of-origin subtyping of diffuse large B-cell lymphoma in formalin-fixed paraffin-embedded tissue.* Sci Rep 10(1):7876. Source of PXD012317; 8-protein COO signature. Free at [PMC7217957](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7217957/)

Consulted via abstract:

- [Schwarzfischer 2017](https://doi.org/10.1021/acs.jproteome.6b00164) — *Comprehensive Metaboproteomics of Burkitt's and Diffuse Large B-Cell Lymphoma Cell Lines and Primary Tumor Tissues.* J Proteome Res 16(3):1105-1120. Source of PXD004936 *(not read in full)*

Data: PRIDE / ProteomeXchange (EMBL-EBI), under the license of each dataset (see "The data"). Literature survey via PubMed.
