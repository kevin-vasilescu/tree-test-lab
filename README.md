# tree-test-lab

Analyze tree tests: task success, directness, first clicks, popular wrong destinations, and dead-end branches, with shareable reports in one command.

[![CI](https://github.com/kevin-vasilescu/tree-test-lab/actions/workflows/ci.yml/badge.svg)](https://github.com/kevin-vasilescu/tree-test-lab/actions/workflows/ci.yml)
[![CodeQL](https://github.com/kevin-vasilescu/tree-test-lab/actions/workflows/codeql.yml/badge.svg)](https://github.com/kevin-vasilescu/tree-test-lab/actions/workflows/codeql.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)

> Results describe one tree, one set of task wordings and one sample. They are inputs to design judgment, not proof that a structure is good or bad. Small samples are unstable. Participant ids must be codes, never names. The sample studies are fictional and synthetic.

## Why this exists
Tree-test analysis is usually a pivot table plus guesswork, and definitions such as "direct" differ between tools. Here every definition is explicit (see [docs/formulas.md](docs/formulas.md)) and the analysis is scriptable.

## Install
```
pip install git+https://github.com/kevin-vasilescu/tree-test-lab.git
```
Zero runtime dependencies; Python 3.11 or newer.

## Quickstart
```
treetest sample --out samples
treetest validate samples/shopmart
treetest analyze samples/shopmart
```
Real output of `treetest analyze` on the shopmart sample:

```text
60 participants, 8 tasks. Overall success 68% (95% CI 63% to 72%), directness 81%, first click correct 79%. 3 tasks below the 60% threshold: T1, T3, T7.
```

Other studies: clinic: `50 participants, 6 tasks. Overall success 61% (95% CI 55% to 66%), directness 80%, first click correct 76%. 3 tasks below the 60% threshold: T2, T4, T6.`
campus: `80 participants, 10 tasks. Overall success 64% (95% CI 61% to 67%), directness 78%, first click correct 73%. 5 tasks below the 60% threshold: T10, T3, T4, T7, T8.`

## Input formats
Three UTF-8 CSV files per study: `tree.csv` (`id,parent,label`), `tasks.csv` (`task,prompt,correct`), `results.csv` (`participant,task,clicks,answer`). See [docs/data-format.md](docs/data-format.md).

## Reading the results
- Success: the final answer is a correct node.
- Directness: no backtracking at all.
- First click: the first click lies on a path to a correct node.
- Destinations: where people ended up, with wrong ones marked.
- Dead ends: visited nodes that lead away from every correct answer.
- Flags: tasks whose success is below the threshold (default 60%).

## Running a study
Export your tool's results into the three CSV files (one row per participant and task, clicks joined with `;`), run `treetest validate`, then `treetest analyze`.

## CI gate
```
treetest analyze study/ --fail-below 0.7
```
Exits with 3 when pooled success is below 70%.

## Python API
```python
from pathlib import Path
from tree_test_lab import Config, analyze, load_study

study = load_study(Path("samples/shopmart"))
result = analyze(study, Config(threshold=0.6))
print(result["overall"]["success_rate"])
```

## Commands
| Command | Purpose |
|---|---|
| `treetest analyze STUDY` | Reports (text, md, json, csv), tables, per-task pages |
| `treetest task STUDY TASK` | Drill-down for one task |
| `treetest tree PATH` | Indented tree and summary |
| `treetest validate STUDY` | Problems with line numbers |
| `treetest sample --out DIR` | Write the fictional samples |

Exit codes: 0 success, 1 data error, 2 usage error, 3 below `--fail-below`.

## Repository map
`src/` package, `tests/` tests and fixtures, `tools/` generators and checks, `docs/` documentation, `.github/` workflows and templates.

## Limitations
- Success depends heavily on task wording.
- "Direct" is strict (no backtracking at all); other tools define it differently.
- The first-click rule counts any ancestor-or-self of a correct node.
- Multiple correct answers are treated as equivalent.
- Time, confidence ratings and think-aloud data are not modeled.
- Wilson intervals assume independent participants and similar task difficulty.
- The 50-participant figure is a convention.
- A tree test says nothing about visual design, search or labels in context.
- Sample data is synthetic.
- HTML reports and SVG charts are not in v0.1.0.

## Privacy
No network access, no telemetry, participant codes only.

## Roadmap
Compare two trees, time on task, HTML reports with SVG charts, pietree export, card-sort integration.

## License
MIT
