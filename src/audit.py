"""Read-only historical reconciliation and as-of exploratory analysis."""
import argparse
from contextlib import closing
from datetime import date
import json
from pathlib import Path
import sqlite3

from matplotlib.figure import Figure
import pandas as pd

from .profiling import FIELDS, snapshot

REFERENCE = {"rows": 183978, "columns": 42, "complete_players": 10410, "filtered": 974}


def historical(db):
    # Mirror the notebook's unordered scan, including nulls in non-model columns.
    seen = set()
    filtered = total = 0
    for chunk in pd.read_sql_query("SELECT * FROM Player_Attributes", db, chunksize=20000):
        total += len(chunk)
        complete = chunk.dropna().drop_duplicates("player_api_id")
        first = complete[~complete.player_api_id.isin(seen)]
        seen.update(first.player_api_id)
        filtered += int(((first.overall_rating >= 77) & (first.potential >= 70)).sum())
    return dict(rows=total, columns=len(chunk.columns), complete_players=len(seen),
                filtered=filtered)


def audit(database, cutoff, output):
    rows = snapshot(database, cutoff)
    with closing(sqlite3.connect(Path(database).resolve().as_uri() + "?mode=ro", uri=True)) as db:
        columns = {r[1] for r in db.execute("PRAGMA table_info(Player_Attributes)")}
        if not {"overall_rating", "potential"} <= columns:
            raise ValueError("Historical comparison requires overall_rating and potential")
        actual = historical(db)
        coverage = pd.read_sql_query("""
            SELECT count(*) AS total,
                   count(*) FILTER (WHERE player_api_id IS NULL) AS missing_id,
                   count(*) FILTER (WHERE date(date) IS NULL) AS invalid_date,
                   count(*) FILTER (WHERE date(date) > ?) AS future_rows,
                   count(*) FILTER (WHERE player_api_id IS NOT NULL AND date(date) <= ?) AS eligible
            FROM Player_Attributes
        """, db, params=[cutoff.isoformat()] * 2).to_dict("records")[0]
        annual = pd.read_sql_query("""
            SELECT strftime('%Y', date) AS year, count(*) AS records,
                   count(DISTINCT player_api_id) AS players
            FROM Player_Attributes WHERE date(date) <= ? AND player_api_id IS NOT NULL
            GROUP BY year ORDER BY year
        """, db, params=[cutoff.isoformat()])

    raw = rows[FIELDS]
    numeric = raw.apply(pd.to_numeric, errors="coerce")
    invalid = raw.notna() & ~(numeric.ge(0) & numeric.le(100))
    clean = numeric.mask(invalid)
    stats = clean.describe().T
    stats["missing"] = raw.isna().sum()
    stats["invalid"] = invalid.sum()
    stats["unusable_pct"] = 100 * clean.isna().mean()
    ages = (pd.Timestamp(cutoff, tz="UTC") - pd.to_datetime(
        rows.date, utc=True, format="mixed").dt.normalize()).dt.days
    summary = dict(cutoff=cutoff.isoformat(), source=coverage, snapshot_players=len(rows),
                   older_than_365_days=int((ages > 365).sum()), median_age_days=float(ages.median()),
                   missing_cells=int(raw.isna().sum().sum()), invalid_cells=int(invalid.sum().sum()),
                   empty_profiles=int(clean.isna().all(axis=1).sum()),
                   empty_attributes=clean.columns[clean.isna().all()].tolist())
    comparison = pd.DataFrame({"notebook": REFERENCE, "observed": actual})
    comparison["difference"] = comparison.observed - comparison.notebook

    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    comparison.to_csv(output / "historical.csv", index_label="checkpoint")
    annual.to_csv(output / "coverage.csv", index=False)
    stats.to_csv(output / "ratings.csv", index_label="attribute")
    clean.corr(min_periods=3).to_csv(output / "correlations.csv", index_label="attribute")
    (output / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    fig = Figure(figsize=(11, 4), layout="constrained")
    left, right = fig.subplots(1, 2)
    left.bar(annual.year, annual.players, color="#087970")
    left.set_title("Distinct players with ratings by year")
    left.tick_params(axis="x", rotation=45)
    right.hist(ages, bins=15, color="#bd5627")
    right.set_title("Days since each player's latest rating")
    for ax in (left, right):
        ax.set_ylabel("Players")
        ax.spines[["top", "right"]].set_visible(False)
    fig.suptitle(f"Player coverage through {cutoff}  |  {len(rows):,} players", weight="bold")
    fig.savefig(output / "coverage.png", dpi=150)
    print(comparison.to_string())
    print(json.dumps(summary, indent=2))
    if summary["invalid_cells"] or summary["empty_profiles"] == len(rows) or summary["empty_attributes"]:
        raise ValueError("Review unusable ratings in the audit outputs before profiling")
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", default="data/raw/database.sqlite")
    parser.add_argument("--cutoff", required=True, type=date.fromisoformat)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    if not Path(args.database).is_file():
        parser.error(f"Missing {args.database}. See data/README.md for setup.")
    audit(**vars(args))
