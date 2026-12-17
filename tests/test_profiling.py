import json
import sqlite3
from datetime import date

import pandas as pd
import pytest

from src.profiling import FIELDS, features, nearest, run, snapshot


def test_pipeline(tmp_path):
    db = tmp_path / "test.sqlite"
    cutoff = date(2015, 1, 1)
    rows = [[i, i, "2015-01-01 19:00:00", *([v] * len(FIELDS))]
            for i, v in enumerate([20, 21, 22, 80, 81, 82], 1)]
    rows += [[7, 1, rows[0][2], *([19] * len(FIELDS))],
             [8, 1, "2015-01-02", *([100] * len(FIELDS))]]
    rows[3][3] = None
    with sqlite3.connect(db) as conn:
        pd.DataFrame(rows, columns=["id", "player_api_id", "date", *FIELDS]).to_sql(
            "Player_Attributes", conn, index=False)
    frame = snapshot(db, cutoff)
    assert len(frame) == 6 and frame.loc[1, FIELDS[0]] == 19
    z, missing = features(frame)
    assert missing[FIELDS[0]] == 1 and not z.isna().any().any()
    assert "id" not in z and "date" not in z
    assert nearest(z, 1, 2).index.tolist() == [2, 3]
    assert nearest(z, 1, 2, [1, 5]).index.tolist() == [5]
    with pytest.raises(ValueError):
        nearest(z, 999, 2)
    for folder in ["a", "b"]:
        run(db, cutoff, tmp_path / folder, max_k=3, player=1)
    for path in (tmp_path / "a").iterdir():
        assert path.read_bytes() == (tmp_path / "b" / path.name).read_bytes()
    scores = pd.read_csv(tmp_path / "a/comparison.csv")
    assert set(scores.space) == {"full", "pca"}
    assert scores.iloc[0].k == 2 and scores.iloc[0].stability == 1
    assert json.loads((tmp_path / "a/run.json").read_text())["players"] == 6


def test_missing_schema(tmp_path):
    db = tmp_path / "empty.sqlite"
    db.touch()
    with pytest.raises(ValueError, match="Missing"):
        snapshot(db, date.today())


def test_ties_and_empty_pool():
    z = pd.DataFrame({"pace": [0, -1, 1]}, index=[9, 5, 3])
    assert nearest(z, 9, 2).index.tolist() == [3, 5]
    assert nearest(z, 9, 2, [9]).empty


def test_unusable_player():
    rows = pd.DataFrame([[None] * len(FIELDS)], columns=FIELDS)
    with pytest.raises(ValueError, match="no usable ratings"):
        features(rows)
