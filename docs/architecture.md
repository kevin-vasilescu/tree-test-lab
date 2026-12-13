# Architecture

- `loader.py` reads and validates the three CSV files and raises `StudyError` with line numbers.
- `tree.py` provides depth, ancestry, ordering and the tree summary.
- `attempts.py` classifies one attempt (outcome, first click, dead ends).
- `analysis.py` aggregates attempts into a JSON-serializable dictionary.
- `stats.py` holds the Wilson interval and safe division.
- `report/` renders the dictionary as text, Markdown, JSON and CSV.
- `cli.py` is the only module that does console and file output.
