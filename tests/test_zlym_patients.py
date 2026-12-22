import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src" / "etl"))
from zlym_patients import transform  # noqa: E402


def raw_rows():
    return pd.DataFrame(
        {
            "Patient_ID": ["P1", "P2", "P3", "P4"],
            "Gender": ["M", "F", "M", "F"],
            "Age_at_Diagnosis": [60, 55, 70, 40],
            "Biopsy_Location": ["neck", "groin", "tonsil", "neck"],
            "lym_status": ["Y", "N", "Y", "B"],
            "lym_status2": ["Y", "N", "N", "B"],
            "Lymphoma_type": ["GCB", "non-GCB", "nonGCB", None],
            "Survival_Status": ["alive", "dead", "dead", "no_information"],
            "First_Diagnosis": pd.to_datetime(["2013-01-01"] * 4),
            "Date_of_Death": pd.to_datetime([None, "2014-01-01", "2014-01-01", None]),
            "Time(month)": [40.0, 12.0, 30.0, 20.0],
            "IPI_Score": [2.0, 0.5, 3.0, None],
        }
    )


def test_coo_labels_are_harmonised():
    out = transform(raw_rows())
    assert out["coo"].tolist()[:3] == ["GCB", "non-GCB", "non-GCB"]
    assert pd.isna(out["coo"].iloc[3])


def test_event_coding():
    out = transform(raw_rows())
    assert out["event"].tolist()[:3] == [0, 1, 1]
    assert pd.isna(out["event"].iloc[3])


def test_flags():
    out = transform(raw_rows())
    assert out["flag_ipi_not_integer"].tolist() == [False, True, False, False]
    # P2: 12 months published vs ~12 from dates -> ok; P3: 30 vs ~12 -> flagged
    assert out["flag_time_date_mismatch"].tolist() == [False, False, True, False]


def test_unknown_label_raises():
    raw = raw_rows()
    raw.loc[0, "Lymphoma_type"] = "ABC"
    with pytest.raises(ValueError, match="cell-of-origin"):
        transform(raw)


def test_death_date_without_event_raises():
    raw = raw_rows()
    raw.loc[0, "Date_of_Death"] = pd.Timestamp("2015-01-01")
    with pytest.raises(ValueError, match="date of death"):
        transform(raw)
