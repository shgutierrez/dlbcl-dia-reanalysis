# Data dictionary: `data/interim/zlym_patients.csv`

## Provenance of this step

This ETL exists because of an active review decision by the project lead (@shgutierrez),
made on 2026-12-22. After the ZLYM cohort was first described as suitable for a full
survival analysis, she requested a formal review of that claim. The review showed that
the claim rested on the columns available, not on an event count. She then asked for an
exact count of deaths, which gave 12 events among 52 patients (enough for a valid but
small Cox model) and exposed inconsistent cell-of-origin labels. She asked for this ETL
to fix them. The correction and the code were developed jointly with an AI assistant
(Claude, Anthropic), under her direction and review.

Built by [`src/etl/zlym_patients.py`](../../src/etl/zlym_patients.py) from Zhu et al. 2019,
Table S7 (`MOL2-13-2305-s008.xlsx`, sheet `(a)patients`), the ZLYM (Chinese) DLBCL cohort.
One row per patient (52 rows).

| Column | Type | Source column | Meaning |
|---|---|---|---|
| `patient_id` | string | `Patient_ID` | Patient code (P1–P52); links to protein sample columns (P1a, P1b, …) |
| `sex` | string | `Gender` | M / F |
| `age_at_diagnosis` | integer | `Age_at_Diagnosis` | Years |
| `biopsy_location` | string | `Biopsy_Location` | As published |
| `lym_status`, `lym_status2` | string | same | Y / N / B, as published; meaning not defined in the supplement |
| `coo` | string | `Lymphoma_type` | Cell of origin: `GCB` or `non-GCB` (published spellings `non-GCB` and `nonGCB` merged); empty if missing |
| `survival_status` | string | `Survival_Status` | alive / dead / no_information |
| `event` | integer | derived | 1 = dead, 0 = alive (censored), empty = no_information |
| `date_diagnosis` | date | `First_Diagnosis` | |
| `date_death` | date | `Date_of_Death` | Empty if not dead |
| `time_months` | number | `Time(month)` | Published follow-up time (months); used as the time-to-event variable |
| `ipi` | number | `IPI_Score` | International Prognostic Index, as published |
| `time_months_from_dates` | number | derived | (date_death − date_diagnosis) / 30.4375 days; deceased patients only |
| `flag_ipi_not_integer` | boolean | derived | IPI is an integer score; a non-integer value is flagged, not changed |
| `flag_time_date_mismatch` | boolean | derived | Deceased patient whose published time differs from the dates by more than 1 month |

## Known issues in the published sheet (run of 2026-12-22)

- **P19:** IPI = 0.5, which is not a valid IPI value. Kept as published and flagged.
- **P2:** dead; published time 1.6 months, dates give 11.1 months.
- **P6:** dead; published time 67.7 months, dates give 22.6 months.

Which value is right cannot be known from the supplement. How these cases are handled
(as published, from dates, or excluded as a sensitivity analysis) must be fixed in the
pre-registration of the ZLYM survival analysis, before outcomes are linked to proteins.
The cause of death is not reported, so only all-cause mortality is available.
