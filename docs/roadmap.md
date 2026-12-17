# Research roadmap

1. Foundation: preserve original artifacts, document scope and data, establish development environment.
2. Reproduction: acquire permitted data, inspect schema, reproduce historical findings and document discrepancies.
3. Modern baseline: deterministic as-of snapshots, feature selection, scaling, PCA comparison, K-means and stability analysis.
4. Similarity: nearest-neighbor ranking, role-aware filters where supported, sensitivity analysis and expert review.
5. Communication: publish verified figures, results and limitations; develop an optional interactive scouting prototype.

Acceptance criteria for the modern baseline: executable instructions, documented data provenance, fixed random seeds, unit tests, recorded environment and measured results. No recruitment claims until validated.

## Phase 2 implementation update

The modern baseline and similarity code from milestones 3 and 4 now run on synthetic data. Historical reproduction in milestone 2 remains open pending access to the source database. Before publishing results, compare source counts and exclusions with the original study, inspect cluster sizes and missingness, test across dates and position groups, and review candidate lists with scouts.
