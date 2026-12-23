# Football Player Profiling & Similarity Analytics

**Applied machine learning for player intelligence and scouting research**

## Overview

This research project investigates how unsupervised learning can reveal patterns in football player attributes. It builds on Michael Akinola's original 2020 academic study integrating principal component analysis (PCA) and K-means clustering.

The long-term objective is to develop reproducible, interpretable player profiles and similarity rankings that support scouting and recruitment discussions—not replace expert judgment.

## Research questions

- Which groups of players share similar technical and physical attributes?
- How sensitive are clusters to feature selection, scaling and the number of clusters?
- Can player similarity help identify candidates for further scouting?
- How stable and interpretable are profiles across positions and time periods?

## Current implementation

The preserved original notebook explores the European Soccer Database, removes incomplete and duplicate records, applies PCA and K-means, examines inertia across cluster counts and evaluates selected two-feature clusterings using silhouette scores. The original academic report is also preserved.

| Capability | Status |
| --- | --- |
| Historical PCA and K-means analysis | Original research available |
| Reproducible modern baseline | Tested on synthetic data |
| Cluster profiles and seed stability | Implemented |
| Player similarity | Implemented with optional ID shortlist |
| Interactive scouting application | Planned |

No modern benchmark results or validated scouting recommendations are claimed yet.

## Data

The original study uses the [European Soccer Database](https://www.kaggle.com/datasets/hugomathien/soccer), covering historical European football from 2008–2016. Player attributes are ratings rather than directly observed match-event performance. The SQLite database is not distributed here. See [data documentation](data/README.md) for acquisition and limitations.

## Historical validation and exploratory analysis

Run the [Phase 3 audit](docs/audit.md) before clustering. It compares the original notebook counts with your local database and reports snapshot coverage, rating quality and correlations. The June 2016 audit matched the four original count checkpoints.

## Explore player archetypes and similarity in VS Code

Open [Phase 4 scouting](notebooks/Phase-4-scouting.ipynb) with the project Python kernel and select **Run All**. The notebook reads the local [SQLite database](data/README.md), including the Player table for names. Restart the kernel after updating code. Outputs stay in memory until you save the notebook. Clear outputs before sharing player-level data.

The June 30, 2016 audit matched 183,978 source rows, 42 columns, 10,410 complete unique players and 974 players after historical rating thresholds. These counts reproduce the notebook's selection totals only. The modern snapshot contained 11,060 players, four with entirely missing ratings and 4,003 with ratings older than 365 days. Excluding empty rows leaves 11,056 historical profiles. The notebook calculates the exact overlap with stale ratings before reporting the recent population.

- Change **max_days** to test freshness. A player exactly at the cutoff age qualifies. The latest record is used even when empty, so older records cannot silently replace it.
- Leave **role** unset for all players. To compare verified groups separately, provide a local data/raw/roles.csv with unique player_api_id and role columns (GK or OUT as of the cutoff). Set role to either group and rerun. Unknowns are excluded for that comparison. Combined results can reflect differences between goalkeepers and outfield players.
- Inspect silhouette, seed stability and cluster size before interpreting group strengths. The notebook adds a 20-attribute model to the two CLI baselines. All three use the same seven-axis evaluation space. The best-scoring fit is exploratory.
- Enter part of a name in **search**, run that cell, then set **target_id** to a numeric ID and rerun the last code cell. Smaller distances mean closer ratings. Similarity cannot establish transfer suitability.

## Methodology

The [profiling pipeline](src/README.md) compares standardized ratings with a PCA representation, scores cluster separation and stability, and ranks candidates independently of cluster membership. Position validation remains open.

## Repository guide

| Goal | Start here |
| --- | --- |
| Explore the scouting workflow | [Phase 4 notebook](notebooks/Phase-4-scouting.ipynb) |
| Prepare the database and check coverage | [Data instructions](data/README.md) and [audit guide](docs/audit.md) |
| Understand the model | [Pipeline methodology](src/README.md) |
| Verify changes with synthetic data | [Test guide](tests/README.md) |
| Trace the original research | [Legacy notebook](notebooks/legacy/original_pca_kmeans.ipynb) and [report](reports/original_research_report.pdf) |
| Review planned work | [Research roadmap](docs/roadmap.md) |

## Getting started

### 1. Create the environment

Use Python 3.11. From a terminal, clone the project and create a virtual environment.

```sh
git clone https://github.com/michael-akinola/football-player-profiling.git
cd football-player-profiling
python -m venv .venv
```

| Terminal | Activation command |
| --- | --- |
| Windows PowerShell | `.\.venv\Scripts\Activate.ps1` |
| macOS or Linux (bash or zsh) | `source .venv/bin/activate` |

### 2. Run the tests without the football database

```sh
python -m pip install -r requirements.txt
python -m pip check
python -m pytest -q
```

The tests use temporary fixtures. Passing them verifies pipeline behavior on those examples. Evaluating the quality of real scouting recommendations requires separate evidence.

### 3. Run the historical analysis

Follow the [data instructions](data/README.md) and [audit guide](docs/audit.md) first. Choose a fresh output directory for each run.

```sh
python -m src.profiling --cutoff 2016-06-30 --output data/processed/baseline
```

Read [data/README.md](data/README.md) before running the historical notebook. Its original local paths and older library assumptions are intentionally preserved; it is not guaranteed to execute in the new environment. The full dependency range has not been tested.

## Research artifacts

- [Original PCA and K-means notebook](notebooks/legacy/original_pca_kmeans.ipynb)
- [Original academic report](reports/original_research_report.pdf)
- [Development roadmap](docs/roadmap.md)

## Limitations and responsible use

Historical ratings do not establish current ability, tactical fit, transfer value or future performance. Clusters are exploratory statistical groupings, not verified playing roles. Dataset coverage, rating methodology, missingness and temporal selection may introduce bias. Any recruitment use requires current evidence, contextual analysis and human scouting review.

## Author

Michael Akinola — Lead Data Scientist | Applied AI & Football Analytics

[GitHub profile](https://github.com/michael-akinola)

## License

Repository code is covered by the existing [MIT license](LICENSE). Third-party data and materials remain subject to their own terms; verify rights before redistribution.
