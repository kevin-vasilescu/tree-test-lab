# Data format

UTF-8 CSV; a byte order mark and CRLF line endings are accepted. Line numbers in errors count the header as line 1.

- `tree.csv`: `id,parent,label`. Ids match `[A-Za-z0-9_.-]+` and are unique and case-sensitive. A blank parent means a top-level node.
- `tasks.csv`: `task,prompt,correct`. Several correct nodes are separated by `;`.
- `results.csv`: `participant,task,clicks,answer`. Clicks are node ids separated by `;` in click order, including backtracking. A blank answer means the participant gave up; a non-blank answer must be one of the clicks. Each participant and task pair appears at most once.

Participant values must be codes, never names. The study name is the directory name.
