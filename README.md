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

Run the [Phase 3 audit](docs/audit.md) before clustering. It compares the original notebook counts with your local database and reports snapshot coverage, rating quality and correlations. Validation against the original source remains pending.

## Methodology

The [profiling pipeline](src/README.md) compares standardized ratings with a PCA representation, scores cluster separation and stability, and ranks candidates independently of cluster membership. Position validation remains open.

## Repository structure

```text
football-player-profiling/
├── notebooks/legacy/     # Preserved original research notebook
├── reports/             # Original academic report
├── data/README.md       # Data acquisition and provenance
├── src/README.md        # Pipeline methodology
├── tests/README.md      # Validation instructions
├── docs/roadmap.md      # Research milestones
├── requirements.txt    # Initial modern development dependencies
├── LICENSE
└── README.md
```

## Getting started

Clone the repository and create an isolated Python 3.11 environment:

```bash
git clone https://github.com/michael-akinola/football-player-profiling.git
cd football-player-profiling
python -m venv .venv
# macOS/Linux
source .venv/bin/activate
# Windows PowerShell (instead of the previous command):
# .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pytest -q
# After obtaining the database, use a new output directory for each run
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
