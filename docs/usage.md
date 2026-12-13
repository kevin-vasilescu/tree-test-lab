# Usage

```
treetest sample --out samples
treetest validate samples/shopmart
treetest tree samples/shopmart
treetest analyze samples/shopmart
treetest analyze samples/shopmart --format md --out report.md
treetest analyze samples/shopmart --out-dir reports --formats md,json,csv
treetest task samples/shopmart T1
```

Exit codes: 0 success, 1 data or validation error, 2 usage error, 3 pooled success below `--fail-below`.
See `docs/commands/` for the full help of each command.
