"""ETL for the ZLYM (Chinese) cohort patient sheet of Zhu et al. 2019, Table S7.

Source: Supplementary Table S7 of Zhu et al., Mol Oncol 2019 (PMID 31495056),
file MOL2-13-2305-s008.xlsx, sheet "(a)patients". Place the file, unmodified,
in data/raw/ (data/raw is read-only and never versioned).

What this script does, and nothing more:
  1. Reads the sheet as published.
  2. Renames columns to snake_case.
  3. Harmonises cell-of-origin labels: the sheet spells the same class two ways
     ("non-GCB" and "nonGCB"); both become "non-GCB".
  4. Codes survival for time-to-event analysis: event = 1 (dead), 0 (alive),
     missing (no_information). Published follow-up time is kept as time_months.
  5. Adds quality flags instead of silently "fixing" values:
       - flag_ipi_not_integer: IPI is an integer score (0-5); any other value is flagged.
       - flag_time_date_mismatch: for deceased patients, |published time - time
         derived from dates| > 1 month (30.4375 days per month).
  6. Validates the output and writes data/interim/zlym_patients.csv.

It does not link patients to protein data and computes no association with outcome
(see docs/decisions/ on pre-registration).

Usage:
    python src/etl/zlym_patients.py \
        --input data/raw/MOL2-13-2305-s008.xlsx \
        --output data/interim/zlym_patients.csv
"""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

SHEET = "(a)patients"
DAYS_PER_MONTH = 30.4375
TIME_MISMATCH_MONTHS = 1.0

COLUMNS = {
    "Patient_ID": "patient_id",
    "Gender": "sex",
    "Age_at_Diagnosis": "age_at_diagnosis",
    "Biopsy_Location": "biopsy_location",
    "lym_status": "lym_status",
    "lym_status2": "lym_status2",
    "Lymphoma_type": "coo",
    "Survival_Status": "survival_status",
    "First_Diagnosis": "date_diagnosis",
    "Date_of_Death": "date_death",
    "Time(month)": "time_months",
    "IPI_Score": "ipi",
}

COO_MAP = {"GCB": "GCB", "non-GCB": "non-GCB", "nonGCB": "non-GCB"}
EVENT_MAP = {"dead": 1, "alive": 0, "no_information": pd.NA}


def transform(raw: pd.DataFrame) -> pd.DataFrame:
    """Return the harmonised patient table. Raises ValueError on unexpected values."""
    missing = set(COLUMNS) - set(raw.columns)
    if missing:
        raise ValueError(f"Columns missing from the sheet: {sorted(missing)}")
    df = raw.rename(columns=COLUMNS)[list(COLUMNS.values())].copy()

    df["patient_id"] = df["patient_id"].astype("string").str.strip()

    coo = df["coo"].astype("string").str.strip()
    unknown = set(coo.dropna()) - set(COO_MAP)
    if unknown:
        raise ValueError(f"Unexpected cell-of-origin labels: {sorted(unknown)}")
    df["coo"] = coo.map(COO_MAP).astype("string")

    status = df["survival_status"].astype("string").str.strip()
    unknown = set(status.dropna()) - set(EVENT_MAP)
    if unknown:
        raise ValueError(f"Unexpected survival status labels: {sorted(unknown)}")
    df["survival_status"] = status
    df["event"] = status.map(EVENT_MAP).astype("Int64")

    df["date_diagnosis"] = pd.to_datetime(df["date_diagnosis"])
    df["date_death"] = pd.to_datetime(df["date_death"])

    df["flag_ipi_not_integer"] = df["ipi"].notna() & (df["ipi"] % 1 != 0)

    derived = (df["date_death"] - df["date_diagnosis"]).dt.days / DAYS_PER_MONTH
    df["time_months_from_dates"] = derived.round(2)
    df["flag_time_date_mismatch"] = (
        (df["event"] == 1) & ((df["time_months"] - derived).abs() > TIME_MISMATCH_MONTHS)
    ).fillna(False).astype(bool)

    validate(df)
    return df


def validate(df: pd.DataFrame) -> None:
    """Checks that must hold for any analysis to start."""
    if not df["patient_id"].is_unique:
        raise ValueError("patient_id is not unique")
    if df["time_months"].isna().any():
        raise ValueError("time_months has missing values")
    if (df["time_months"] < 0).any():
        raise ValueError("time_months has negative values")
    dead = df["event"] == 1
    if df.loc[dead, "date_death"].isna().any():
        raise ValueError("a deceased patient has no date of death")
    if df.loc[~dead.fillna(False), "date_death"].notna().any():
        raise ValueError("a patient not coded as dead has a date of death")


def summarise(df: pd.DataFrame) -> str:
    lines = [
        f"patients: {len(df)}",
        f"events (dead): {int((df['event'] == 1).sum())}, "
        f"censored (alive): {int((df['event'] == 0).sum())}, "
        f"status missing: {int(df['event'].isna().sum())}",
        "cell of origin: " + ", ".join(
            f"{k} {v}" for k, v in df["coo"].value_counts(dropna=False).items()
        ),
        f"flag_ipi_not_integer: {int(df['flag_ipi_not_integer'].sum())} "
        f"({', '.join(df.loc[df['flag_ipi_not_integer'], 'patient_id'])})",
        f"flag_time_date_mismatch: {int(df['flag_time_date_mismatch'].sum())} "
        f"({', '.join(df.loc[df['flag_time_date_mismatch'], 'patient_id'])})",
    ]
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--input", type=Path, default=Path("data/raw/MOL2-13-2305-s008.xlsx"))
    parser.add_argument("--output", type=Path, default=Path("data/interim/zlym_patients.csv"))
    args = parser.parse_args()

    raw = pd.read_excel(args.input, sheet_name=SHEET)
    df = transform(raw)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(args.output, index=False, date_format="%Y-%m-%d")
    print(summarise(df))
    print(f"written: {args.output}")


if __name__ == "__main__":
    main()
