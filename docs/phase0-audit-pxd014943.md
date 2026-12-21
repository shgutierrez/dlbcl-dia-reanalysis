# Phase 0 audit — PXD014943 (WLYM cohort, Zhu et al. 2019)

> **Date:** 2026-12-21
> **Scope:** what the public deposit and the published supplementary tables allow us to
> analyse, before any outcome is examined. Only counts and structure are reported here; no
> protein–outcome association was looked at.

## Sources inspected

| Source | What it contains |
|---|---|
| PRIDE PXD014943 (file list via PRIDE API) | 113 SWATH runs (`.wiff` + `.wiff.scan`, ~221 GB), pan-human library `phl004_consensus.sptxt`, `SearchResults_WLYM.xlsx`, community SDRF |
| `PXD014943_community_annotated.sdrf.tsv` | 113 runs, one row each |
| Table S6 of Zhu et al. 2019 (`MOL2-13-2305-s007.xlsx`) | (a) 41 patients; (b) 113 run-to-sample map; (c) protein matrix, 5,769 proteins × 113 runs; (d, e) proteins up/down in PCNSL vs eDLBCL; (f) brain contaminants; (g) IPA drug targets |

Reference: Zhu Y, et al. Mol Oncol 2019;13(11):2305–2328. https://doi.org/10.1002/1878-0261.12570

## Findings

### 1. The SDRF cannot reconstruct the study design

The SDRF has no patient, cohort, tumour type, tissue region or preparation batch columns. Every
run is annotated as biological replicate 1 and technical replicate 1, and `organism part` is
`liver`, which does not match the samples. The design can only be recovered from Table S6 (b).
Acquisition dates are encoded in the run names (9 days, 2017-04-22 to 2017-05-11) and are usable
as an MS-acquisition batch variable.

### 2. PXD014943 holds one cohort, not two

Table S6 describes the Swiss WLYM cohort only: 41 patients (20 extracerebral DLBCL [eDLBCL],
19 primary CNS lymphoma [PCNSL], 2 intravascular lymphoma [IVL]). The independent Chinese
validation cohort is not part of this table; where its data live is still to be established.

### 3. Runs are multi-region samples, not technical duplicates

The 113 runs come from 1–4 tissue regions per tumour (31 patients with 3 regions, 7 with 2,
2 with 1, 1 with 4). The unit of analysis for any patient-level question is the patient
(n = 41), not the run (n = 113). Treating runs as independent would be pseudo-replication.
The repeated regions are an asset for estimating intra-tumour versus between-patient variance.

### 4. Survival information is insufficient for time-to-event analysis

| Type | Alive | Dead | No information |
|---|---|---|---|
| eDLBCL (n = 20) | 13 | 4 (3 lymphoma-related, 1 not) | 3 |
| PCNSL (n = 19) | 1 | 12 (10 lymphoma-related, 2 cause not given) | 6 |
| IVL (n = 2) | 0 | 2 (lymphoma-related) | 0 |

- There is **no date of last follow-up** for living patients, only date of diagnosis and date of
  death. Censoring times are therefore unknown, and Kaplan–Meier or Cox models cannot be fitted
  from the deposited data without additional information.
- eDLBCL, the subgroup the prognostic claims concern, has **4 deaths**. Even with complete
  follow-up, a Cox model with 4 events has negligible power.
- The IPI score is missing for 26 of 41 patients, so adjustment for the standard clinical
  prognostic index is not possible.

### 5. Preparation batch is confounded with tumour type

| PCT batch | eDLBCL runs | PCNSL runs | IVL runs |
|---|---|---|---|
| batch1 | 32 | 0 | 0 |
| batch2 | 28 | 4 | 0 |
| batch3 | 0 | 26 | 0 |
| batch4 | 0 | 19 | 4 |

Only batch2 contains both eDLBCL and PCNSL (10 and 2 patients, respectively). Any PCNSL versus
eDLBCL difference reported in Table S6 (d, e), including MPO and ZAP70, is partially aliased with
sample-preparation batch. MS acquisition days, in contrast, are spread across all four batches.

### 6. The published matrix has no missing values

The protein matrix (best-flier precursor per protein) contains no missing or zero values across
5,769 proteins and 113 runs. This is atypical for label-free proteomics and reflects the
re-extraction step of the original pipeline (DIA-expert). Values at or near the detection limit
are therefore filled-in signal, not measured absence; this matters for any comparison with a
reprocessed matrix.

All six candidate survival proteins (ZAP70, CRYAB, GOLM1, MPO, MAP1A, UCHL1) are present in the
matrix.

## Consequences for the project

- The survival question cannot be re-tested from PXD014943 alone. Options: locate the follow-up
  data (authors, Table S7 or other supplements), or reframe the survival part as an
  information/power audit of the original claim.
- The PCNSL versus eDLBCL comparison can be re-tested with patient as the unit of analysis and
  with an explicit treatment of the batch confounding (within-batch2 contrast, mixed models with
  patient as a random effect).
- The multi-region design supports an estimate of how reliable a single-biopsy measurement is
  for each candidate protein (intraclass correlation).
- These points will be turned into pre-registered decisions in `docs/decisions/` before any
  outcome is analysed.
