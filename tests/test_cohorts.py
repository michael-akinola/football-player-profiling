from datetime import date
import sqlite3

import pandas as pd
import pytest

from src.profiling import FIELDS, cohort, run, snapshot

CUTOFF = date(2016, 6, 30)


def sample():
    rows = pd.DataFrame([[v] * len(FIELDS) for v in [None, None, 20, 30, 40, 80, 85, 90]],
                        columns=FIELDS)
    rows["date"] = ["2015-06-30", "2016-06-30", "2015-06-30", "2015-07-01"] + ["2016-06-30"] * 4
    return rows.rename_axis("player_api_id")


def test_age_boundary_and_overlap():
    rows = sample()
    assert len(cohort(rows, CUTOFF)[0]) == 6
    recent, info = cohort(rows, CUTOFF, 365)
    assert recent.index.tolist() == [3, 4, 5, 6, 7]
    assert recent.loc[3, "age_days"] == 365
    assert info["empty"] == 2 and info["stale"] == info["empty_and_stale"] == 1
    assert len(cohort(rows, CUTOFF, 0)[0]) == 4
    with pytest.raises(ValueError):
        cohort(rows, CUTOFF, -1)


def test_verified_roles_only():
    roles = pd.Series({3: "GK", 4: "OUT"})
    selected, info = cohort(sample(), CUTOFF, 365, roles, "GK")
    assert selected.index.tolist() == [3] and info["outside_role"] == 4
    with pytest.raises(ValueError):
        cohort(sample(), CUTOFF, role="GK")


def test_filtered_pipeline(tmp_path):
    db = tmp_path / "test.sqlite"
    with sqlite3.connect(db) as conn:
        sample().assign(id=range(8)).to_sql("Player_Attributes", conn)
    run(db, CUTOFF, tmp_path / "out", max_age_days=365, max_k=2)
    assert len(snapshot(db, CUTOFF)) == 8
    assert len(pd.read_csv(tmp_path / "out/players.csv")) == 5
