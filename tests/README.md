# Validation

Run `python -m pytest -q` from the repository root. Tests create temporary SQLite data, exercise cutoff and tie rules, missing ratings, invalid inputs, similarity filters, PCA comparison and seed stability, then compare repeated outputs byte for byte. The six-player fixture has two deliberately separated groups. Its scores do not measure real-world performance.
