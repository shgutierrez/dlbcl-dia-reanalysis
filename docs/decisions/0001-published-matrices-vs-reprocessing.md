# 0001 — Published matrices as primary analysis; targeted reprocessing as sensitivity analysis

- **Date:** 2026-12-17
- **Phase:** 0
- **Status:** accepted

## Context

The project can integrate the DLBCL DIA/SWATH cohorts either from the protein matrices
published by each study or by reprocessing the raw files under a single pipeline. The choice
defines the effort of every later phase and the strength of the replication verdict.

What the deposits actually contain (PRIDE API, queried 2026-12-17):

| Accession | SWATH runs | Raw size (.wiff + .wiff.scan) | Processed files in PRIDE |
|---|---|---|---|
| PXD014943 | 113 | ~221 GB | Pan-human library `phl004_consensus.sptxt` (0.9 GB), `SearchResults_WLYM.xlsx` (5 MB), SDRF |
| PXD012317 | ~125 | ~234 GB | ProteinPilot DDA searches used to build the library (.group, .mzid, FDR .xlsx), SDRF |
| PXD004936 | ~69 | ~107 GB | ProteinPilot DDA searches (.group, .xml, FDR .xlsx) |

None of the deposits holds a ready SWATH quantification matrix. The published matrices live in
the articles' supplementary material (for PXD014943, Table S6 of Zhu et al. 2019), and each was
produced by a different pipeline. Zhu et al. 2019 used OpenSWATH 1.10 + DIA-expert, MS2 TIC
normalization, removal of precursors with technical-duplicate fold change >= 2, and a single
"best flier" peptide per protein.

Available compute:

- Cloud container used by the assistant: 4 vCPU, 15 GB RAM, ~60 GB free disk, ephemeral, and
  no access to the PRIDE file server under the current network policy.
- Local workstation: 4 cores / 8 threads, 8 GB RAM, ~240 GB free disk, 20 Mbit/s connection.
  Downloading all raw files would take ~62 h at line rate (3–4 days in practice); DIA-NN on all
  ~307 runs would take an estimated 1–3 weeks of machine time with tight memory.

## Options considered

1. **Published matrices** — negligible compute; reproduces the authors' numbers; but the
   pipeline effect is perfectly aliased with the study/cohort effect, and peptide-level
   sensitivity analyses are impossible.
2. **Full reprocessing with one pipeline (DIA-NN)** — removes the software component of the
   between-study effect and enables quantification sensitivity analyses; not feasible with the
   available compute.
3. **Published matrices as primary analysis + targeted local reprocessing of a subset of
   PXD014943 as a sensitivity analysis.**

## Decision

Option 3.

- The primary analysis uses the published protein matrices.
- Matrices are **never pooled** across studies. Survival models are fitted **within each
  cohort**, with each protein standardized within cohort (hazard ratio per SD), and the
  per-cohort estimates are combined by **random-effects meta-analysis** (REML estimator,
  Hartung-Knapp-Sidik-Jonkman confidence interval, reporting I², tau² and the prediction
  interval).
- Targeted reprocessing of PXD014943 with DIA-NN on the local workstation is a planned
  sensitivity analysis, scoped in [`../reprocessing-local-plan.md`](../reprocessing-local-plan.md)
  and conditional on the pilot confirming feasibility.

## Rationale

- Pooling matrices from different pipelines makes pipeline and cohort inseparable; no batch
  correction can disentangle effects that are perfectly confounded. Within-cohort modelling with
  per-SD standardization makes the effect estimate invariant to linear differences in scale
  between pipelines, and the meta-analysis turns residual between-study differences into an
  explicit, reported quantity (heterogeneity) instead of a hidden bias.
- With only two or three cohorts, tau² is poorly estimated; HKSJ intervals keep the coverage
  closer to nominal than the classic DerSimonian-Laird Wald interval in that setting.
- Reprocessing everything is not feasible with the available compute, but reprocessing part of
  the core dataset is, and it is enough to test the most specific methodological risk listed in
  the project plan: dependence of the results on "best flier" quantification.

## Planned sensitivity analysis

- Agreement between published values and DIA-NN reprocessed values (best flier and MaxLFQ) for
  the same samples, benchmarked against technical-duplicate reproducibility (see the
  reprocessing plan).
- Leave-one-cohort-out meta-analysis.
- Fixed-effect versus random-effects estimates reported side by side.

## References

- Zhu Y et al. 2019. Mol Oncol 13(11):2305-2328. https://doi.org/10.1002/1878-0261.12570
- IntHout J, Ioannidis JPA, Borm GF. 2014. The Hartung-Knapp-Sidik-Jonkman method for random
  effects meta-analysis is straightforward and considerably outperforms the standard
  DerSimonian-Laird method. BMC Med Res Methodol 14:25. https://doi.org/10.1186/1471-2288-14-25
