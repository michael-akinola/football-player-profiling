# Data acquisition and provenance

Source: [European Soccer Database](https://www.kaggle.com/datasets/hugomathien/soccer).

Download the SQLite database from the source after reviewing its terms. Extract database.sqlite to data/raw/database.sqlite for the modern pipeline. The preserved legacy notebook expects European Soccer Data/database.sqlite relative to its working directory (and uses a Windows-style path); adapt that path locally if attempting historical reproduction.

The original notebook reads Player_Attributes. The modern pipeline checks the Player_Attributes schema and uses player_api_id for lookup. See the [snapshot and feature rules](../src/README.md). Ratings are historical assessments, not match-event counts. Do not commit raw databases or player data without verified redistribution rights.

No dataset is bundled and the schema check has only been exercised against synthetic SQLite fixtures.
