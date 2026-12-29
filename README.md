# dlbcl-dia-reanalysis

**Integrative reanalysis of public DIA/SWATH proteomes of diffuse large B-cell lymphoma (DLBCL)**

> **Status:** starting (December 2026) · **Nature:** 100% computational reanalysis of public data · **Data:** PRIDE/ProteomeXchange, license per dataset ([see table](#data))

---

## The question

Do the candidate prognostic protein markers in DLBCL, described in small, independent cohorts, **replicate when the data are reanalyzed together under a single pipeline**?

The answer is informative either way. If they replicate, the markers gain multi-cohort support. If they do not, a methodological warning gets documented about signatures that are still being cited.

## Why this project

- **The data exist and have never been integrated.** There is no published meta-analysis or integration of public lymphoma proteomes; each deposit has only been analyzed by the group that generated it.
- **The DIA universe in lymphoma is small and tractable.** Of the lymphoma projects in PRIDE, only 19 are DIA/SWATH/diaPASEF.
- **The authors themselves point to statistical fragility.** In the largest study ([Zhu et al., 2019](https://doi.org/10.1002/1878-0261.12570)), six proteins showed a consistent trend of association with survival (ZAP70, CRYAB, GOLM1, MPO, MAP1A, UCHL1), but with modest p-values, attributed to cohort size (41 + 52 patients).

## Data

| Accession | Contents | Role in the project | License |
|---|---|---|---|
| [PXD014943](https://www.ebi.ac.uk/pride/archive/projects/PXD014943) | 113 PCT-SWATH maps of DLBCL in FFPE, Swiss cohort (41 patients). The Chinese cohort of the same study (52 patients) is not in this deposit | Core: the six candidate survival proteins | CC0 |
| [PXD012317](https://www.ebi.ac.uk/pride/archive/projects/PXD012317) | Cell-of-origin (COO) subtyping in FFPE, nanoLC-SWATH-MS | 8-protein COO signature ([Reinders et al., 2020](https://doi.org/10.1038/s41598-020-64212-z)) | CC0 |
| [PXD004936](https://www.ebi.ac.uk/pride/archive/projects/PXD004936) | Metaboproteomics of Burkitt and DLBCL (cell lines, cryosections, FFPE) | Context and protein overlap ([Schwarzfischer et al., 2017](https://doi.org/10.1021/acs.jproteome.6b00164)) | EBI terms of use |

The spectral library used in the pilot, the Pan-Human Library ([PXD000954](https://www.ebi.ac.uk/pride/archive/projects/PXD000954)), is also under the EBI terms of use.

Licenses as shown in each PRIDE record on 2026-12-29. "EBI terms of use" refers to the [EMBL-EBI terms](https://www.ebi.ac.uk/about/terms-of-use): EMBL-EBI adds no restrictions of its own, but the data may still be subject to the rights of the data owners.

Secondary candidates and details for each accession: [`data/metadata/accessions.tsv`](data/metadata/accessions.tsv).

## First results

**OpenSWATH pilot (December 2026).** One PXD014943 run was reprocessed from the raw file with open tools on Galaxy, giving 1,950 proteins at 1% FDR. Methods, quality-control plots and limits: [`results/openswath-pilot`](results/openswath-pilot/).

## Work plan

| Phase | Goal | Deliverable |
|---|---|---|
| **0. Reconnaissance** | Map what each deposit provides (processed matrix, raw files, spectral library, clinical annotation). Decide between integrating published matrices or reprocessing raw files. | Deposit inventory + decision `0001` |
| **1. Harmonization** | Unify identifiers (UniProt) and clinical annotations (subtype, COO, outcome, follow-up), logging every loss of samples and proteins. | Harmonized matrix + loss log |
| **2. QC and batch effects** | Characterize the cohort effect before any test; evaluate batch correction and the risk of removing biological signal when batch and clinical group are confounded. | QC report |
| **3. The question** | Pre-specified joint survival model for the six candidates; transferability of the COO signature across cohorts. | Verdict per protein |
| **4. Delivery** | Reproducible pipeline, report and figures. | This repository |

The full plan, with the rationale for each phase, is in [`docs/project-plan.md`](docs/project-plan.md).

## Statistical rigor: how we avoid fooling ourselves

1. **Analysis plan fixed before the result.** Every decision that can change the outcome is recorded in [`docs/decisions/`](docs/decisions/) in a dated commit, before we look at survival.
2. **Batch versus biology.** Confounding between cohort and clinical group is tested explicitly, not just mentioned.
3. **Missing values.** The imputation strategy (or the decision not to impute) is justified and tested in sensitivity analyses.
4. **Peptide aggregation rule.** The original study uses a single representative peptide ("best flier"); differences from that rule are reported as a finding, not hidden.
5. **Clinical annotation.** Availability of outcome and follow-up data is checked in Phase 0, before investing in the other phases.

## Repository structure

```
dlbcl-dia-reanalysis/
├── data/
│   ├── raw/          # PRIDE downloads, untouched (not versioned)
│   ├── interim/      # intermediate steps (not versioned)
│   ├── processed/    # final harmonized matrix (not versioned)
│   └── metadata/     # accession table and data dictionaries (versioned)
├── docs/
│   ├── project-plan.md
│   └── decisions/    # dated log of analytical decisions
├── notebooks/        # exploration, numbered by phase (e.g. 0.1-pride-inventory)
├── src/              # reusable code: download, harmonization, QC, models
├── results/
│   ├── figures/
│   └── tables/
└── reports/          # phase reports and final report
```

## How to reproduce

*Under construction.* Download scripts and the computational environment will be added in Phase 0. The goal is for a single command to rebuild `data/` from PRIDE and run the pipeline end to end.

## References

- Zhu Y, *et al.* (2019). High-throughput proteomic analysis of FFPE tissue samples facilitates tumor stratification. *Mol Oncol* 13(11):2305–2328. [doi:10.1002/1878-0261.12570](https://doi.org/10.1002/1878-0261.12570)
- Reinders J, *et al.* (2020). Platform independent protein-based cell-of-origin subtyping of diffuse large B-cell lymphoma in formalin-fixed paraffin-embedded tissue. *Sci Rep* 10(1):7876. [doi:10.1038/s41598-020-64212-z](https://doi.org/10.1038/s41598-020-64212-z)
- Schwarzfischer P, *et al.* (2017). Comprehensive metaboproteomics of Burkitt's and diffuse large B-cell lymphoma cell lines and primary tumor tissues. *J Proteome Res* 16(3):1105–1120. [doi:10.1021/acs.jproteome.6b00164](https://doi.org/10.1021/acs.jproteome.6b00164)

## Author

Sheila ([@shgutierrez](https://github.com/shgutierrez)) · independent researcher · bioinformatics applied to proteomics.
Data reused from PRIDE/ProteomeXchange under the license of each dataset ([see table](#data)); credit to the authors of the original studies.
