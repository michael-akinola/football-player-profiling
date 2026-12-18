# Historical validation and exploratory analysis

From the repository root with football-profiling active, follow [data setup](../data/README.md) and run

```powershell
python -m src.audit --cutoff 2016-06-30 --output data/processed/audit-2016
```

Use a new output directory for each run. SQLite access is read-only. Keep the database and outputs local. The example cutoff matches the profiling README.

## Reconcile the historical cohort

The [saved notebook](../notebooks/legacy/original_pca_kmeans.ipynb) shows 183,978 rows and 42 columns. Dropping rows with any null and retaining the first row per player left 10,410 players. Requiring overall rating ≥ 77 and potential ≥ 70 left 974. These are archived outputs. Compare observed counts and signed differences in historical.csv. This check scans the entire table regardless of cutoff. The original query had no ORDER BY, so the selected record and final count can depend on scan order. Investigate differences in source version, schema and order before interpreting them. Matching totals alone cannot verify individual records or model scores.

## Inspect the modern cohort

- summary.json reports source counts, eligible rows, selected players, missing values and rating age. Source issues can overlap. Check how many players have ratings older than 365 days before using the snapshot for comparisons.
- coverage.csv and coverage.png show yearly coverage through the cutoff and the chart also shows rating age. A player can appear in multiple years. The final year may be partial.
- ratings.csv summarizes the latest eligible row per player before imputation. Values outside 0–100 and nonnumeric entries are flagged and excluded from summaries. The audit reports empty profiles and profiling excludes them. Invalid cells, an entirely empty cohort or empty attributes stop the audit after diagnostics are written.
- correlations.csv uses pairwise Pearson correlations with at least three valid observations. Blank entries can reflect insufficient data or constant ratings. Examine closely related dimensions for double counting.

The modern snapshot uses the Phase 2 timestamp and ID tie-break rules without historical rating thresholds. Its size is expected to differ from the original filtered cohort. Compare multiple cutoffs before drawing conclusions about trends. Synthetic tests exercise the workflow only.
