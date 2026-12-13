# Decisions

Each entry has context, decision and consequence.

## 1. HTML reports, SVG charts and demo pages are not in v0.1.0
- Context: the priority list puts HTML, SVG, per-task HTML and demo pages in P1.
- Decision: v0.1.0 ships text, Markdown, JSON and CSV reports plus per-task Markdown pages.
- Consequence: `--format` accepts text, md, json and csv. `--svg` and html are on the roadmap.

## 2. Sample data lives inside the package
- Context: `treetest sample` must work from an installed wheel.
- Decision: the generated CSVs are committed in `src/tree_test_lab/data/samples/` and read with importlib.resources.
- Consequence: there is no separate top-level `data/` folder.

## 3. Independent check uses hand-calculated values
- Context: the worked examples must be recomputed without importing the package.
- Decision: `tools/independent_check.py` parses the fixture itself and compares to the hand-calculated values.
- Consequence: all Example 1 and Example 3 values matched; no example disagreed.

## 4. Wilson bounds at the extremes
- Context: floating point gives a lower bound of 2.8e-17 for 0 of n.
- Decision: the lower bound is exactly 0 when k is 0 and the upper bound exactly 1 when k equals n.
- Consequence: matches the closed forms.

## 5. Percent rounding in headlines
- Context: headlines show whole percentages.
- Decision: round half up on the proportion times 100.
- Consequence: 0.3968 shows as 40% and 0.8922 as 89%, matching the worked example.

## 6. Task ids sort as text
- Context: tasks are ordered by id.
- Decision: plain string order, so T10 comes before T2.
- Consequence: campus lists T10 first.
