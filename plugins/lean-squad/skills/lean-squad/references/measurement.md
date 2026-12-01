# Measurement and allowance control

Read only the section needed for the requested task. Use the project's command
wrapper and persistent storage rules for the examples below. The bundled helpers
use Python 3 with the standard library and support the Codex schemas described here.

## Allowance budget

Only enable a quota stop when the user requests one. Confirm its unit from the
request. A drop of 10 percentage points from 80% remaining stops at 70%; 10% of
that remaining balance would stop at 72%. State the interpretation when needed.
The default consumption option is 10 points, but pass the user's amount explicitly.

Use the bundled `scripts/codex_quota.py` with Python 3. Resolve its path from the
skill directory, not the project's working directory. For example, from this
skill directory, initialize the authorized 10-point budget:

```sh
python3 scripts/codex_quota.py --budget-file /persistent/run/quota-budget.json --init-budget --consume-percent 10
```

At later milestones, including resume:

```sh
python3 scripts/codex_quota.py --budget-file /persistent/run/quota-budget.json
```

Replace the example file path with the project's persistent run path. The reader
uses CODEX_THREAD_ID, or explicit `--session` / `--log` with current lead identity.
It does not select the newest log. Override `--sessions-dir` when the installation
uses another log directory. Never initialize a future run's budget from a planning
session or reset a saved baseline to gain more allowance.
On resume, keep the same lead session identity and saved budget file. A new
session or budget file is a new round, not a continuation; initialize it only
with explicit authorization for that round and budget. Existing authorization
for that round remains valid; do not ask again.

Before preparing a continuation, identify the stop: quota exhaustion requires a
checkpoint; invalid telemetry requires diagnosis without rebasing; project resource
limits require the missing capacity; implementation failures require correction.
More allowance does not resolve the latter three. Reuse a valid budget that still
permits work unless the user explicitly authorizes a new round.

Initialization creates a schema-v1 JSON baseline exclusively, after fresh telemetry
validation. It saves the lead session, starting used/remaining percentage, observation
time, reset identity, consumption amount and derived remaining floor. Later checks
must use the same lead session and reset window. Other agents use the lead's fresh
budget decision; a child must not create its own budget or impersonate the lead.

Exit codes: 0 permits new work under the budget; 2 stops new work; 3 means unknown
or invalid telemetry/state. In budget mode, allow one bounded refresh for stale
telemetry, then checkpoint if unresolved. Never delete or rebase a mismatched file.
Reset timestamps may differ by up to 10 seconds from the immutable baseline;
tolerance never accumulates across observations or extends the saved window.
Larger changes, expired windows and usage rollback remain invalid.
The helper retains a legacy fixed-floor mode for compatibility; use `--budget-file`
for relative budgets and do not combine it with `--min-remaining-percent`.

The adapter supports fresh weekly primary-window telemetry (`window_minutes=10080`)
from local Codex JSONL logs. It rejects unsupported telemetry, changed windows,
identity mismatches and usage rollback. It is not a universal billing API or a
background process interrupter. If a destination uses another schema/window, report
that limitation and adapt/test the reader before relying on it.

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

Identify the exact root log and recursively discover descendant thread IDs from
recorded spawns. A fork can inherit counters without being a spawned worker. Do not treat every log in the same time range as a child.
Read logs without changing them or contacting their sessions. Keep derived files
outside the log directory. Record missing descendants or unsupported schema.

From the skill directory, supply the exact root ID and the active and archived
rollout directories. The cutoff includes records at the specified instant and
uses the outer event timestamp.

```sh
python3 scripts/usage_audit.py --root THREAD_ID --directory /persistent/sessions --directory /persistent/archived_sessions --cutoff 2026-01-01T12:00:00Z
python3 scripts/usage_audit.py --all-roots --directory /persistent/sessions --directory /persistent/archived_sessions
python3 scripts/usage_inventory.py --log /persistent/rollout.jsonl
```

Both readers stream JSONL and JSONL.zst using Python Zstandard support, the
`zstd` command or system `libzstd`. Named spawn acknowledgments need a matching
child under the recorded parent. Aborted dispatches create no child. All-root
mode shares one index and counts each thread once in environment totals. Inspect
archive-read issues separately from each family’s coverage.
It sums identified response usage across segments, including usage in compaction
metadata or `latest_token_usage_record`, and compares it with the last recorded
thread total. A difference equal to identified compaction usage is reported
separately from a verified inherited baseline or an unexplained difference. Inspect gaps,
conflicts and counter differences before using totals. Coverage counts known
thread IDs. Exit 2 indicates incomplete evidence. Inventory accepts repeated
`--log` arguments for per-file schema inspection.

Prefer per-response usage records. Deduplicate by `(thread_id, response_id)`;
report conflicting duplicates instead of silently choosing one. Attribute each
record to the latest actual model/effort context in that thread. Reconcile sums
against final cumulative thread and turn counters. Cumulative snapshots are checks,
not additional charges. If response records are missing, report the coverage gap;
any cumulative-delta fallback must subtract verified inherited offsets, handle resets and be labelled separately.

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
