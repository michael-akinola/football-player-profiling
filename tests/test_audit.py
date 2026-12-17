from datetime import date
import sqlite3

import pandas as pd
import pytest

from src.audit import FIELDS, audit


def fixture(path, rating=85):
    data = [
        [1, 1, "2014-01-01", 77, 70, 55],
        [2, 1, "2016-01-01", 65, 70, rating],
        [3, 2, "2014-01-01", 80, 69, 45],
        [4, 3, "2016-07-01", 75, 70, 95],
        [5, 4, "bad", 72, 80, 60],
        [6, None, "2016-01-01", 80, 80, 60],
        [7, 5, "2016-02-01", 90, 90, None],
    ]
    frame = pd.DataFrame(data, columns=["id", "player_api_id", "date", "overall_rating",
                                        "potential", FIELDS[0]])
    frame[FIELDS[1:]] = 60
    with sqlite3.connect(path) as db:
        frame.to_sql("Player_Attributes", db, index=False)


def test_reconcile(tmp_path):
    path, out = tmp_path / "db", tmp_path / "out"
    fixture(path)
    cutoff = date(2016, 6, 30)
    summary = audit(path, cutoff, out)
    assert summary["snapshot_players"] == 3
    assert summary["older_than_365_days"] == summary["missing_cells"] == 1
    assert summary["source"] == dict(total=7, missing_id=1, invalid_date=1, future_rows=1, eligible=4)
    counts = pd.read_csv(out / "historical.csv", index_col=0)
    assert counts.loc["filtered", "observed"] == 1
    assert counts.loc["complete_players", "observed"] == 4
    assert pd.read_csv(out / "ratings.csv").iloc[0]["mean"] == 65
    assert (out / "coverage.png").stat().st_size > 1000
    with pytest.raises(FileExistsError):
        audit(path, cutoff, out)


def test_bad_rating_keeps_diagnostics(tmp_path):
    path, out = tmp_path / "db", tmp_path / "out"
    fixture(path, 101)
    with pytest.raises(ValueError, match="unusable"):
        audit(path, date(2016, 6, 30), out)
    assert pd.read_csv(out / "ratings.csv").iloc[0]["invalid"] == 1
