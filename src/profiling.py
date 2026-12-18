"""Historical player profiling and optional nearest-player search."""
import argparse
from contextlib import closing
from datetime import date
import json
from pathlib import Path
import platform
import sqlite3

import numpy as np
import pandas as pd
import sklearn
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import adjusted_rand_score, silhouette_score
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits

GROUPS = {
    "passing": ["short_passing", "long_passing", "vision"],
    "scoring": ["finishing", "shot_power", "long_shots"],
    "control": ["dribbling", "ball_control", "agility"],
    "pace": ["acceleration", "sprint_speed"],
    "defending": ["marking", "standing_tackle", "interceptions"],
    "physical": ["strength", "stamina", "jumping"],
    "goalkeeping": ["gk_diving", "gk_handling", "gk_reflexes"],
}
FIELDS = sum(GROUPS.values(), [])
SEED = 42


def snapshot(path, cutoff):
    """Keep the latest timestamp through the cutoff day, breaking ties by row ID."""
    with closing(sqlite3.connect(Path(path).resolve().as_uri() + "?mode=ro", uri=True)) as db:
        columns = {row[1] for row in db.execute("PRAGMA table_info(Player_Attributes)")}
        missing = set(FIELDS + ["id", "date", "player_api_id"]) - columns
        if missing:
            raise ValueError(f"Missing Player_Attributes columns: {sorted(missing)}")
        rows = pd.read_sql_query(f"""
            WITH ranked AS (
                SELECT player_api_id, date, {', '.join(FIELDS)},
                       ROW_NUMBER() OVER (
                           PARTITION BY player_api_id ORDER BY julianday(date) DESC, id DESC
                       ) AS rn
                FROM Player_Attributes
                WHERE date(date) <= ? AND player_api_id IS NOT NULL
            )
            SELECT * FROM ranked WHERE rn = 1 ORDER BY player_api_id
        """, db, params=[cutoff.isoformat()], index_col="player_api_id")
    if rows.empty:
        raise ValueError("No player records through cutoff")
    return rows.drop(columns="rn")


def cohort(rows, cutoff, max_age_days=None, roles=None, role=None):
    """Apply mutually exclusive exclusions before fitting any transformations."""
    if max_age_days is not None and max_age_days < 0:
        raise ValueError("Age limit must be nonnegative")
    ages = (pd.Timestamp(cutoff, tz="UTC") - pd.to_datetime(
        rows.date, format="mixed", utc=True).dt.normalize()).dt.days
    if ages.isna().any() or (ages < 0).any():
        raise ValueError("Expected valid snapshot dates through the cutoff")
    empty = rows[FIELDS].isna().all(axis=1)
    keep = ~empty
    report = dict(snapshot=len(rows), empty=int(empty.sum()), stale=0,
                  outside_role=0, max_age_days=max_age_days, role=role)
    if max_age_days is not None:
        stale = ages > max_age_days
        report["stale"] = int((keep & stale).sum())
        report["empty_and_stale"] = int((empty & stale).sum())
        keep &= ~stale
    if role is not None:
        if roles is None or not roles.index.is_unique or role not in ("GK", "OUT"):
            raise ValueError("Provide unique verified player roles and choose GK or OUT")
        matches = roles.reindex(rows.index).eq(role).fillna(False)
        report["outside_role"] = int((keep & ~matches).sum())
        keep &= matches
    if not keep.any():
        raise ValueError("No eligible players after exclusions")
    report["included"] = int(keep.sum())
    return rows.loc[keep].assign(age_days=ages[keep]), report


def features(rows):
    ratings = rows[FIELDS].apply(pd.to_numeric, errors="raise").astype(float)
    if ((ratings < 0) | (ratings > 100)).any().any():
        raise ValueError("Expected ratings between 0 and 100")
    if ratings.isna().all(axis=1).any():
        raise ValueError("A player has no usable ratings")
    if ratings.isna().all().any():
        raise ValueError("Cannot estimate a median for an entirely missing attribute")
    filled = ratings.fillna(ratings.median())
    axes = pd.DataFrame({key: filled[cols].mean(axis=1) for key, cols in GROUPS.items()})
    z = pd.DataFrame(StandardScaler().fit_transform(axes), index=axes.index, columns=axes.columns)
    return z, ratings.isna().sum().to_dict()


def compare(z, max_k, raw=None):
    """Compare partitions in a common feature space across repeated starts."""
    x = z.to_numpy()
    limit = min(max_k, len(x) - 1, len(np.unique(x, axis=0)))
    if limit < 2:
        raise ValueError("Need at least three players, two distinct profiles and max_k >= 2")
    pca = PCA(n_components=0.95, svd_solver="full")
    reduced = pca.fit_transform(x)
    scores, labels = [], {}
    spaces = [("full", x), ("pca", reduced)]
    if raw is not None:
        if not raw.index.equals(z.index):
            raise ValueError("Attribute rows must align with player profiles")
        numeric = raw[FIELDS].astype(float)
        spaces.append(("attributes", StandardScaler().fit_transform(numeric.fillna(numeric.median()))))
    for name, values in spaces:
        for k in range(2, min(limit, len(np.unique(values, axis=0))) + 1):
            runs = [KMeans(n_clusters=k, n_init=10, random_state=seed).fit_predict(values)
                    for seed in range(SEED, SEED + 4)]
            if any(len(np.unique(run)) != k for run in runs):
                continue
            stability = np.mean([adjusted_rand_score(a, b) for i, a in enumerate(runs)
                                 for b in runs[i + 1:]])
            silhouette = silhouette_score(x, runs[0], sample_size=2000, random_state=SEED)
            labels[name, k] = runs[0]
            scores.append(dict(space=name, k=k, dimensions=values.shape[1],
                               silhouette=silhouette, stability=stability))
    if not scores:
        raise ValueError("No valid clustering")
    table = pd.DataFrame(scores).sort_values(
        ["silhouette", "stability", "k", "space"], ascending=[False, False, True, True])
    best = table.iloc[0]
    return table, labels[best.space, best.k]


def nearest(z, player, count, eligible=None):
    if player not in z.index or count < 1:
        raise ValueError("Supply an available player ID and positive count")
    pool = z.drop(index=player)
    if eligible is not None:
        pool = pool[pool.index.isin(eligible)]
    distances = np.sqrt(((pool - z.loc[player]) ** 2).sum(axis=1))
    return distances.rename("distance").sort_index().sort_values(kind="stable").head(count)


def run(database, cutoff, output, max_k=8, player=None, count=10, eligible=None,
        max_age_days=None):
    rows, exclusions = cohort(snapshot(database, cutoff), cutoff, max_age_days)
    z, missing = features(rows)
    with threadpool_limits(limits=1):
        scores, labels = compare(z, max_k)
    profiles = z.groupby(labels).mean().rename_axis("cluster")
    profiles["strongest_axis"] = profiles.idxmax(axis=1)
    profiles["players"] = np.bincount(labels)
    matches = nearest(z, player, count, eligible) if player is not None else None
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    scores.to_csv(output / "comparison.csv", index=False)
    profiles.to_csv(output / "profiles.csv")
    rows[["date", "age_days"]].join(z).assign(cluster=labels).to_csv(output / "players.csv")
    if matches is not None:
        matches.to_csv(output / "candidates.csv")
    metadata = dict(cohort=exclusions, cutoff=cutoff.isoformat(), players=len(z), missing=missing,
                    seeds=list(range(SEED, SEED + 4)), max_k=max_k, target=player,
                    count=count, eligible=eligible, python=platform.python_version(),
                    numpy=np.__version__, pandas=pd.__version__, sklearn=sklearn.__version__)
    (output / "run.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", default="data/raw/database.sqlite")
    parser.add_argument("--cutoff", required=True, type=date.fromisoformat)
    parser.add_argument("--output", required=True)
    parser.add_argument("--max-k", type=int, default=8)
    parser.add_argument("--player", type=int)
    parser.add_argument("--count", type=int, default=10)
    parser.add_argument("--max-age-days", type=int)
    parser.add_argument("--eligible", nargs="+", type=int)
    args = parser.parse_args()
    if args.eligible and args.player is None:
        parser.error("--eligible requires --player")
    run(**vars(args))
