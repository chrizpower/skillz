# Measurement and allowance control

Read only the section needed for the requested task. Use the project's command
wrapper and persistent storage rules for the examples below. The bundled helpers
use Python 3 with the standard library and support the Codex schemas described here.

## Allowance budget

Confirm the requested unit. With 80% remaining, spending 10 percentage points
leaves 70%. Spending 10% of the balance leaves 72%. Pass the authorized amount
explicitly. From the skill directory, initialize the lead's budget at a
project-approved persistent path:

```sh
python3 scripts/codex_quota.py --budget-file /persistent/run/quota-budget.json --init-budget --consume-percent 10
```

At later milestones, including resume:

```sh
python3 scripts/codex_quota.py --budget-file /persistent/run/quota-budget.json
```

Use `CODEX_THREAD_ID` or an explicit `--session` or `--log` for the current
lead. Set `--sessions-dir` for a different log directory. Never select a log by
recency or initialize a future run from a planning session.

Initialization validates fresh telemetry and exclusively creates a schema-v1
baseline with lead identity, observation time, initial usage, reset window,
budget and remaining floor. Workers follow the lead's fresh decision. Resume
with the same lead, file and window. A new lead session or budget file starts
a new round. Use it only with authorization for that round and budget.

Diagnose the stop before proposing another round. Checkpoint at exhaustion,
diagnose invalid telemetry against the saved baseline, obtain missing project
capacity or fix the implementation defect. Continue under a valid budget while
allowance remains.

Exit codes: 0 permits new work under the budget; 2 stops new work; 3 means unknown
or invalid telemetry/state. In budget mode, allow one bounded refresh for stale
telemetry, then checkpoint if unresolved. Never delete or rebase a mismatched file.
Reset timestamps may differ by up to 10 seconds from the immutable baseline;
tolerance never accumulates across observations or extends the saved window.
Larger changes, expired windows and usage rollback remain invalid.
The helper retains a legacy fixed-floor mode for compatibility; use `--budget-file`
for relative budgets and do not combine it with `--min-remaining-percent`.

The reader supports fresh weekly primary-window telemetry (`window_minutes=10080`)
in local Codex JSONL logs. Check the destination schema and window before relying
on it. The lead must act on the result.

The lead checks before new assignments/slices/large gates and at natural milestones
about five minutes apart, combining adjacent fresh checks. At the limit, start no
new task or delegation; complete only the in-flight atomic step and minimal handoff.
Do not commit unvalidated work. If starting allowance is below the requested budget,
exhaustion is the upper bound. Concurrent account activity counts toward the measured
drop, and rounded/delayed snapshots can overshoot an approximate stop.

## Long jobs

If a project runner owns the job, use its progress and terminal events. Keep
required updates and stop checks active while waiting. After interruption, use
the job ID to retrieve status, raw output and the exit or timeout result. A start
event alone leaves the outcome unknown. Compare lead wakeups and failure-detection
delay before claiming that a different wait strategy saves work.

## Session audit

Read active and archived rollouts without changing them or contacting sessions.
Write derived files outside the log directories. Select an exact root ID or all
roots. Family membership follows recorded spawns. A planning fork can inherit
counters independently. The cutoff includes the specified outer event timestamp.

```sh
python3 scripts/usage_audit.py --root THREAD_ID --directory /persistent/sessions --directory /persistent/archived_sessions --cutoff 2026-01-01T12:00:00Z
python3 scripts/usage_audit.py --all-roots --directory /persistent/sessions --directory /persistent/archived_sessions
python3 scripts/usage_inventory.py --log /persistent/rollout.jsonl
```

Both readers stream JSONL and JSONL.zst using Python Zstandard support, the
`zstd` command or system `libzstd`. Use repeated `--log` arguments for
per-file schema inventory. Named spawn acknowledgments need a matching child
under the recorded parent. Aborted dispatches create no child. All-root mode
shares one index and counts each thread once in environment totals.

Deduplicate response usage across segments by thread and response ID, including
compaction metadata and `latest_token_usage_record`. Report conflicts. Attribute
usage to observed model and effort in that thread. Reconcile against final turn
and thread counters. Report differences matching compaction usage, verified
inherited baselines and unexplained differences separately. Use counters only
for reconciliation or a labelled fallback that handles resets and subtracts verified
inherited offsets. Report missing records and descendants. Coverage counts known thread
IDs. Inspect family gaps separately from archive-read issues. Exit 2 indicates
incomplete evidence.

Separate implementation, later audit/preparation and unrelated activity by explicit
time windows. State the time zone, event clock and whether the cutoff is inclusive.
Report full-family and cutoff totals separately. Include the implementation handoff; exclude the current audit's usage.
Assign each response to one phase. Check earlier reports against raw records and
retain the original alongside any correction.

Input includes cached input; output includes reasoning output. Total is input plus
output, not the sum of all four fields. Price uncached input, cached input and output
once using a dated, sourced rate table. Do not infer billing from assigned models,
credit balances, or allowance percentages. Leave unknown models/rates explicit.

Inspect top-level `compacted` records as well as nested events. Measure input growth
before and after compaction. For coordination estimates, tokens associated with
responses containing messaging/wait calls include useful context and other work;
they are not a direct measure of wasted message text.
Count sleeps separately from waits.
Separate `functions.wait` calls that retrieve a running cell/process from
`agents.wait_agent` calls that wait for another agent. Report counts and elapsed
time by tool; do not count cell retrieval as agent-capacity waiting. Report mean
or median input tokens per response separately from total tokens per response.
The former describes typical prompt/context size; the latter is aggregate usage.

Correlate usage with successful completed Git commands, including `git -c ... commit`
and recorded wrappers. Distinguish actual command events from scripts that merely
contain Git text. Allocate each response once by timestamp if using commit intervals,
and retain final handoff usage. Label these timeline allocations: concurrent reviews
and ahead implementation prevent interpreting them as isolated task charges.

Report usage by model, agent and phase, counter reconciliation and the evidence
for accepted behavior. For workflow trials, hold scope and required checks fixed.
Compare uncached input, output and elapsed time to acceptance. Track valid review
findings and defects reopened after handoff.

For capacity analysis, use recorded observations and spawn results only. A failed
spawn proves rejection at that time; completed-thread lists do not prove available
slots. Report missing evidence instead of making new spawn attempts.

## Maintenance

The packaged helpers and tests are canonical. After helper changes, run from the
skill directory:

```sh
python3 -B -m unittest discover -s scripts/tests -p 'test_*.py'
```

Verify the destination's log schema and account compatibility before relying on
helper results. No historical logs, rates or project secrets are bundled.
