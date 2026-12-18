# Player profiling

Run the command in the [main README](../README.md) from the project root. Add `--player 123 --count 5 --eligible 456 789` to search a shortlist, substituting actual player_api_id values. Omit --eligible to search all other players. Use a fresh destination under data/processed to avoid mixing runs.

## Snapshot and features

Read Player_Attributes in read-only mode. For each non-null player ID take the latest valid timestamp through the cutoff day, then the highest record ID on ties. Older snapshots may be stale. Inspect dates before interpreting results.

The GROUPS constant in profiling.py defines seven equally weighted dimensions. Average the listed ratings within each group after filling missing attributes with snapshot medians. Exclude empty player profiles before imputation. Reject out-of-range values and fully missing retained attributes. Standardize each dimension across players. Median filling can make incomplete profiles look unusually average.

## Reading the outputs

- comparison.csv ranks K-means fits from 2 through --max-k (default 8), limited by sample size and unique profiles. Compare all dimensions against PCA retaining at least 95% variance. Rank by seed 42 silhouette on the same standardized features for both methods, using up to 2,000 sampled players. Break ties by higher mean pairwise adjusted Rand index across seeds 42–45, then smaller k and full space. Each seed uses ten initializations. Stability measures sensitivity to initialization only.
- players.csv contains the selected first row model's seed 42 assignments, snapshot dates and standardized dimensions. Cluster IDs are arbitrary.
- profiles.csv shows cluster sizes and mean standardized dimensions. A passing score of 1 means one population standard deviation above average. The highest dimension may still be below average. Read the full profile before assigning an archetype.
- candidates.csv ranks other players by Euclidean distance across all seven standardized dimensions, breaking ties by lower ID. Smaller distances mean closer ratings. Supply a role-screened shortlist for replacement research. The database ratings alone cannot establish positional or tactical fit.
- run.json records the cutoff, missing counts before imputation, search parameters, seeds and software versions.

## Eligibility

The CLI includes every nonempty profile by default. Add `--max-age-days 365` to restrict the analysis to records at most 365 calendar days old. The cohort entry in run.json counts exclusions before scaling. Empty profiles are excluded before stale records. The empty_and_stale count is informational and must not be subtracted again. The notebook also accepts a verified role mapping and compares an additional attribute-level model.
