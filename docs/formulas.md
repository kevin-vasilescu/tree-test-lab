# Formulas

All examples use the small fixture in `tests/fixtures/small` (5 participants, tasks T1 and T2).

## Success
success = the answer is non-blank and is one of the task's correct nodes. An ancestor of a correct node does not count.
success_rate = successes / n. Example T1: 3 / 5 = 0.6.

## Direct
An attempt is direct when the answer is non-blank, the first click is top-level, each later click is a child of the previous click, and the answer is the last click.
Example: clicks `A;A1;B;B1` are indirect because the third click (B) is top-level, not a child of A1.
directness = (DIRECT_SUCCESS + DIRECT_FAIL) / n. T1: (1 + 2) / 5 = 0.6.
direct_success_rate = DIRECT_SUCCESS / n. T1: 1 / 5 = 0.2.

## Outcomes
Exactly one of DIRECT_SUCCESS, INDIRECT_SUCCESS, DIRECT_FAIL, INDIRECT_FAIL, SKIPPED (blank answer).

## First click
first_click_correct = at least one click and the first click is an ancestor-or-self of a correct node.
T1: P1 (B), P4 (B), P5 (B) are correct, so 3 / 5 = 0.6.

## Dead ends
A dead-end visit is a clicked node that is not an ancestor-or-self of a correct node, counted once per attempt.
T1: A is visited by P2 and P3, so A has 2 visits.

## Wilson score interval
z = inverse normal CDF of 1 - (1 - confidence) / 2 (1.959964 for 95%); p = k / n.
denom = 1 + z^2 / n; centre = (p + z^2 / (2n)) / denom; half = z * sqrt(p(1-p)/n + z^2/(4n^2)) / denom.
Example 3 of 5: z^2 = 3.841459, denom = 1.768292, centre = 0.556548, half = 0.325812, so the interval is [0.2307, 0.8824].
For 0 of 5 the upper bound is z^2 / (n + z^2) = 3.841459 / 8.841459 = 0.4345.

## Flags
A task is flagged when success_rate < threshold - 1e-9. T1 at exactly 0.6 is not flagged at the default threshold.

## Overall
Pooled success = total successes / total attempts (7 / 10 = 0.7). Mean task success is the unweighted mean of task rates ((0.6 + 0.8) / 2 = 0.7). Division by zero yields null.
