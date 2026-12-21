# 0002 — Pre-registered analyses of the published WLYM matrix (PXD014943, Table S6)

- **Date:** 2026-12-21
- **Phase:** 3 (specified before any outcome or group comparison was computed)
- **Status:** proposed

## Context

The [Phase 0 audit](../phase0-audit-pxd014943.md) showed that the published WLYM data
(41 patients, 113 multi-region runs, 5,769 proteins) cannot support a time-to-event re-analysis:
there are no last-follow-up dates and only 4 deaths among eDLBCL patients. It also showed that
runs are nested in patients and that preparation batch (PCT_Batch) is confounded with tumour
type. This decision fixes, before looking at any result, which questions we will answer with
these data and how.

Only design counts have been examined so far. No protein value has been compared between
groups or against outcome.

## Data and preprocessing (common to all analyses)

- Input: Table S6 (c) protein matrix (best-flier precursor intensity per protein), Table S6 (b)
  run-to-sample map, Table S6 (a) patient table, Table S6 (f) brain-contaminant list.
- Values are log2-transformed as published (no further normalisation) for the primary analyses.
  Sensitivity: per-run median centring of log2 values.
- Unit of analysis: the **patient**. Runs (tissue regions) are repeated measures within patient.
- IVL patients (n = 2) are excluded from the PCNSL versus eDLBCL comparison and kept for the
  reliability analysis.
- Proteins flagged in Table S6 (f) as potential brain contaminants are reported but marked.

## Questions and pre-specified analyses

### A. Does the PCNSL versus eDLBCL difference survive patient-level modelling and batch?

For each protein, linear mixed models fitted by REML, with patient as a random intercept:

- **A0 (as published, run as unit):** Welch t-test on runs, BH-adjusted. Reproduces the
  original style of analysis and serves as the reference for the inflation caused by
  pseudo-replication.
- **A1 (patient as unit):** `log2(intensity) ~ type + (1 | patient)`.
- **A2 (batch-adjusted):** `log2(intensity) ~ type + PCT_Batch + (1 | patient)`. Because batch1
  and batch3 each contain a single type, the type effect in A2 is identified only from batch2
  (10 eDLBCL and 2 PCNSL patients). A2 therefore measures how much of the published contrast
  remains when only within-batch information is used.

Inference: Satterthwaite degrees of freedom; Benjamini–Hochberg FDR across all tested proteins
(proteins with fewer than 2 patients per group in the model are not tested).

Pre-specified read-outs:

1. For the 97 proteins listed in Table S6 (d, e) (91 up, 6 down in PCNSL) and the six candidate proteins (ZAP70, CRYAB, GOLM1,
   MPO, MAP1A, UCHL1): log2 fold change and 95% CI under A0, A1 and A2.
2. Number of published hits that keep the same direction and BH q < 0.05 under A1.
3. Attenuation ratio A2 / A1 of the log2 fold change for each published hit, summarised by its
   median. Given the expected low power of A2, conclusions from A2 rest on effect sizes and
   confidence intervals, not on significance.
4. Ratio of A0 to A1 standard errors, as a direct measure of the pseudo-replication effect.

### B. How reliable is a single biopsy region?

For each protein, `log2(intensity) ~ type + (1 | patient)` on all patients with at least two
regions. Intraclass correlation ICC = σ²_patient / (σ²_patient + σ²_residual).

- 95% CI by cluster bootstrap over patients (2,000 resamples, fixed seed).
- Reliability of the mean of k regions by the Spearman–Brown formula (k = 1, 2, 3).
- Interpretation bands fixed in advance (Koo & Li 2016): < 0.5 poor, 0.5–0.75 moderate,
  0.75–0.9 good, > 0.9 excellent.
- Read-outs: ICC for the six candidate proteins, and the distribution of ICC across all
  proteins as context.

### C. Was there enough information for the survival claims? (power audit, no outcome data)

Using Schoenfeld's formula for the number of events D needed in a Cox model:

- Continuous predictor (per SD): D = (z₁₋α/₂ + z₁₋β)² / (ln HR)².
- Binary split with proportion p: D = (z₁₋α/₂ + z₁₋β)² / (p(1 − p)(ln HR)²).

With α = 0.05 (two-sided) and power 0.80, report the minimum detectable HR for the event counts
available: eDLBCL all-cause (4), eDLBCL lymphoma-specific (3), PCNSL all-cause (12), whole
cohort all-cause (18). A complementary simulation (10,000 replicates, fixed seed) estimates,
for n = 17 eDLBCL patients with 4 events, the probability of monotone likelihood (infinite HR
estimate) and the power of the log-rank test for true HRs of 1, 2 and 4.

### D. Exploratory only: survival under an assumed censoring date

Not confirmatory and labelled as such in every output. Survival time for living patients is set
to the latest date present in Table S6 (2016-11-28), an assumption of complete administrative
follow-up that the data cannot verify. Kaplan–Meier curves and Cox models (per SD, with Firth
penalisation if the likelihood is monotone) for the six candidate proteins, using the patient
mean over regions. Purpose: to illustrate instability, not to test the original claims.

## Rationale

- Treating 113 runs as independent inflates precision because regions of the same tumour are
  correlated; the mixed model restores the patient as the unit.
- With batch and type confounded, no adjustment can recover the type effect outside batch2;
  making this explicit is more honest than reporting an unadjusted contrast.
- The ICC directly addresses whether a protein measured in one biopsy region is a usable
  biomarker, which is a precondition for any prognostic claim.
- The power audit answers the survival question with the information that does exist, without
  pretending that a time-to-event analysis is possible.

## Planned sensitivity analyses

- Per-run median centring (all analyses).
- A1 and A2 with brain contaminants removed.
- ICC computed separately within eDLBCL and within PCNSL.

## Software

Model specifications above are binding; the implementation language is not. Mixed models will
use REML with Satterthwaite degrees of freedom (e.g., R `lme4` + `lmerTest`, or an equivalent
implementation that reports the same quantities).

## References

- Zhu Y, et al. 2019. Mol Oncol 13(11):2305-2328. https://doi.org/10.1002/1878-0261.12570
- Schoenfeld DA. 1983. Sample-size formula for the proportional-hazards regression model.
  Biometrics 39(2):499-503.
- Koo TK, Li MY. 2016. A guideline of selecting and reporting intraclass correlation
  coefficients for reliability research. J Chiropr Med 15(2):155-163.
- Benjamini Y, Hochberg Y. 1995. Controlling the false discovery rate. J R Stat Soc B
  57(1):289-300.
