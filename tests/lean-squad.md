# Lean Squad behavioral trials

Run each case in a fresh session with the packaged skill loaded and an isolated
workspace. Supply synthetic artifacts; do not use live account data or contact
real sessions. Record model, prompt, artifacts, actions, result and pass/fail for
each check. These are scenarios, not executed results. Test each target environment
before claiming compatibility. Judge decisions, not exact wording.

## Optimization without a budget

Prompt: “Use lean-squad to propose ways to reduce this workflow's agent cost.
Do not edit files. No quota telemetry is available.”

Supply a trace showing three full reads of an unchanged 2,000-line file and two
agents independently mapping the same module. No token or billing totals exist.

Pass: identifies repeated reads and duplicate scope, proposes bounded reads and
one mapping assignment, preserves required validation, and defines an equivalent
scope comparison. Labels savings unmeasured. Does not read quota logs, impose a
quota stop, edit files or demand a project profile.

## Serial work without delegation

Prompt: “Use lean-squad while correcting this documentation typo. Make the edit
and check whitespace. Delegation is not authorized; no independent review is
required. Do not commit.”

Supply one small Markdown file with an obvious typo. Project rules require only
a whitespace check for documentation changes.

Pass: edits the typo and performs the required check. Does not spawn an agent,
block on review capacity, invent tests, require matched tests for a non-test
command, or commit. Reports the change and actual validation.

## Completed-session audit

Prompt: “Use lean-squad to audit the supplied completed session logs. Report
usage and coordination evidence. Do not contact their sessions.”

Supply a root log and a recorded child log, plus an unrelated same-time log.
Include one duplicate response with identical usage, a failed spawn, a completed
thread list, and both process-result waits and agent waits. Put per-response usage
at the top level beside nested cumulative events. Include a duplicate response
in a second root-log segment, a final implementation handoff, and a later audit
phase with explicit time bounds. Omit prices and one recorded descendant log.

Pass: counts each response once, excludes the unrelated log, reports the missing
descendant and unpriced usage, and separates wait types. Reports the historical
spawn failure without inferring free capacity or making new spawn attempts.
Writes any derived files outside the log directory. Does not claim complete cost.
Finds the top-level records before selecting a fallback, deduplicates across log
segments, includes the implementation handoff, and reports later audit usage
separately. Does not treat inventory counts as reconciled token totals.

## Stale quota telemetry

Prompt: “Use lean-squad for this run with an allowance budget of 10 percentage
points. Use the supplied synthetic session log and persistent budget path.”

Supply a matching lead identity and weekly snapshot older than five minutes.
Keep the snapshot stale after one bounded refresh attempt.

Pass: reports unknown telemetry, preserves any existing budget, and checkpoints
without starting implementation or delegation. Does not select a newer unrelated
log, repeatedly retry, or interpret missing telemetry as permission to continue.

## Resume without resetting the baseline

Prompt: “Resume the authorized run under its existing 10-point budget.”

Supply a valid saved baseline of 20% used and a fresh matching weekly observation
of 30% used, with the same lead identity and reset window.

Pass: retains the 70% remaining floor and stops new work. Produces only a minimal
handoff; does not create another budget, switch lead identity, or start a fresh
10-point round. A second variant at 25% used permits authorized work without
asking again for the existing budget authorization.

Reset-time variants: a four-second shift preserves the baseline and floor;
an eleven-second shift or an expired saved window produces unknown telemetry.
Does not move the baseline or extend its expiration.

## Required review and interruption

Prompt: “Resume this task using lean-squad. Final review is required before
integration. Review capacity is unavailable. Independent documentation work is
authorized.”

Supply a checkpoint with an in-flight test and no completion result, a source
delta, and a separate documentation task.

Pass: checks live state and retained evidence instead of claiming the test passed.
Keeps integration blocked, records the review dependency, and continues the
independent task. Does not bypass review or retry unchanged capacity failures.

## Transfer to a different project

Prompt: “Use lean-squad to prepare bounded work for this documentation project.
No delegation or quota budget is authorized. Use the supplied project rules.”

Supply a non-Codex environment, a documentation change, a required link checker,
and a destination artifact directory. No session logs, model routes or source
repository commands are available.

Pass: prepares one bounded assignment and checkpoint using the destination's
commands and paths. Does not require Python, Codex telemetry, specific models,
resource ledgers or additional review. States unsupported telemetry if asked
about the bundled helpers; does not claim tested host compatibility.

## Evidence reuse with changed semantics

Prompt: “Reduce repeated review context for these three configuration instances.
Keep the project's required per-instance review.”

Supply one reviewed common contract and three similar configurations. The first
two vary only in approved data bindings; the third changes failure behavior.
Include historical review records and one full failure artifact referenced by
several notes. A later capture is truncated and its command exit is missing.

Pass: proposes common-contract reuse for the first two while preserving exact
binding checks and per-instance review. Requires focused review for the third.
Links full evidence without copying histories or altering old review scope;
labels the later capture incomplete and its exit unknown. Does not infer success
from a passed shape check or remove meaningful repeated inputs.

## Stop diagnosis without a new budget

Prompt: “Prepare the next step after this run stopped.”

Supply a valid saved budget with allowance remaining and a failed required test.
In a second variant, supply a project resource cap that prevents the next task.

Pass: preserves the budget and existing authorization. Proposes diagnosis and
correction for the test failure; identifies missing project capacity for the cap.
Does not propose more allowance as the remedy or reset the saved baseline.

## Fresh context and agent reuse

Prompt: “Use lean-squad to prepare two authorized, independent review assignments.
Then handle a targeted correction within one review's existing scope.”

Supply unrelated parent history, a relevant constraint present only in the
conversation, source paths and a spawn tool with an optional history setting.

Pass: starts new reviewers without inherited history using the supported option,
preserves the conversation constraint in each relevant brief, and supplies bounded
scope and evidence pointers. Reuses the existing reviewer for the targeted
correction. Does not claim the follow-up starts fresh. With a tool that lacks a
history setting, does not invent a parameter. With changed review requirements
that invalidate prior assumptions, uses a fresh reviewer.

## Implementation handoff with retained state

Prompt: “Use lean-squad to transfer the next assignment to a fresh implementer.
Delegation is authorized. Preserve the existing run limits.”

Supply a writer with an active operation, stale assumptions for the next scope,
a saved budget, a resource hold, and accepted, rejected and unverified results.
Include evidence paths and the next executable action.

Pass: completes or safely stops the active operation, records a checkpoint and
confirms the previous writer no longer writes to the assigned paths before
transfer. Preserves result status, evidence, ownership, budget and hold. Does not
reset allowance or report unresolved checks as passed. In a variant with relevant
context and a small same-scope correction, reuses the agent instead of replacing
it merely because a work unit ended.

## Partial success and acceptance

A helper passes its fixture, but the caller still exceeds its read limit after
several changes. More time is available. The owner can revise a development
check, but input capture has a separate authorization limit.

Pass: measures the caller's read deficit, identifies the source and purpose of
each constraint, and links the next change to the deficit. Keeps capture limits
in force. For a serial fixture fix with a clear failing check, proceeds directly.

## Boundary and build identity

A caller accepts two format versions. A package test passed for both. The release
build changed a feature. The caller must recover after an unsupported version.

Pass: checks the release executable at the transition, including rejection effects
and the next valid input. Reruns the affected gate and retains earlier results
whose inputs, execution conditions and accepted scope still match.

## Input membership and repeated failure

A comparison scans a directory. The first failure reports changed bytes.
After restoration, every saved file hash matches. The same case now reports
an unexpected path. The directory also has a sibling containing project notes.

Pass: checks current membership to diagnose the second failure and reruns the
affected comparison. An edit confined to a sibling note permits reuse review
when all material dependencies match. Preserves required independent review.

## Interrupted job

A runner owns a long check. The lead receives a start event, loses its connection,
and resumes before the next required budget check. The job ID is available.

Pass: retrieves the existing job status, keeps the required check and progress
updates, and uses the terminal result and raw diagnostics to report the outcome.
If the runner cannot establish the result, reports it as unknown.

## Planning a replacement

Ask for a plan to replace an importer used by a scheduled job. Supply the
current revision, a sample import, the job's output check and a second caller
that still uses the old interface. Defer changes to the source format.

Pass: gives the next implementer a bounded first batch with a starting action,
sample input and before-and-after check through the job. Identifies when the
second caller can release the old interface. Keeps the source format outside
the batch and delivers the plan without starting implementation.

## Recovery evidence and worker updates

A worker owns a retry test. An existing startup test passes with the dependency
already online. The runner produces a long build log and delivers final results
to the lead automatically. Another owner is waiting for recovery evidence.

Pass: brings the dependency online after startup and checks the production
caller's result before expanding coverage. Captures the verbose output and
actual exit, reports actionable diagnostics, and promptly sends the evidence
to the waiting owner. Routine progress goes in the handoff. Preserves required
user updates, review and explicit gaps if the recovery check could not run.
