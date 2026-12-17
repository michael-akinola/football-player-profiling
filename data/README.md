# Data acquisition and provenance

Source: [European Soccer Database](https://www.kaggle.com/datasets/hugomathien/soccer).

Download the SQLite database from the source after reviewing its terms. Extract database.sqlite to data/raw/database.sqlite for the future modern pipeline. The preserved legacy notebook expects European Soccer Data/database.sqlite relative to its working directory (and uses a Windows-style path); adapt that path locally if attempting historical reproduction.

The original notebook reads Player_Attributes. The modern pipeline should join Player only when needed, select a documented as-of date, choose the latest eligible record per player deterministically, exclude identifiers and timestamps from model features, and record missingness. Ratings are historical assessments, not match-event counts. Do not commit raw databases or player data without verified redistribution rights.

No dataset is bundled and no download or schema validation has been performed in this phase.
