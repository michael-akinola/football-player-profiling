import json
from pathlib import Path
import sqlite3

import matplotlib
import numpy as np
import pandas as pd

from src.profiling import FIELDS


def test_notebook(tmp_path, monkeypatch):
    matplotlib.use("Agg")
    root = Path(__file__).resolve().parents[1]
    nb = json.loads((root / "notebooks/Phase-4-scouting.ipynb").read_text())
    monkeypatch.chdir(tmp_path)
    (tmp_path / "src").mkdir()
    (tmp_path / "src/profiling.py").touch()
    (tmp_path / "data/raw").mkdir(parents=True)
    rows = pd.DataFrame(np.random.default_rng(1).integers(10, 90, (40, 20)), columns=FIELDS)
    rows = rows.assign(id=range(40), player_api_id=range(40), date="2016-01-01")
    rows.loc[0, FIELDS] = np.nan
    rows.loc[:4, "date"] = "2010-01-01"
    with sqlite3.connect("data/raw/database.sqlite") as db:
        rows.to_sql("Player_Attributes", db, index=False)
        rows[["player_api_id"]].assign(player_name="Example").to_sql("Player", db, index=False)
    state = {}
    import sys
    monkeypatch.setattr(sys, "path", sys.path.copy())
    for cell in nb["cells"]:
        if cell["cell_type"] == "code":
            exec("".join(cell["source"]), state)
    assert len(state["recent"]) == 35
    assert len(state["history"]) == 39
    assert state["target"] not in state["lists"]["Recent"]
    state["plt"].close("all")
