---
name: lean-squad
description: Reduce agent context and coordination costs, prepare bounded autonomous work, or audit Codex session token usage. Use for agent cost optimization or an explicitly quota-limited run; not ordinary code-performance optimization.
---

# Lean Squad

Preserve accepted scope and authorization. Follow destination rules for models,
commands, storage and review. Only the measurement helpers depend on Codex logs.

## Select the task

- **Optimize.** Identify observed cost drivers, changes worth testing, checks to
  preserve and how to measure savings. Implement only authorized changes.
- **Prepare work.** Define bounded assignments and a resumable checkpoint. For
  replacements, compare old and new behavior through an existing caller with the
  same representative input. Use the [project profile](assets/project-profile.example.md)
  for reusable handoffs.
- **Allowance budget.** Apply [allowance control](references/measurement.md#allowance-budget)
  only for an explicit budget request. Other work requires no quota telemetry.
- **Completed-session audit.** Report usage, coverage and cost drivers using
  [recorded events](references/measurement.md#session-audit). Never contact,
  resume or spawn agents to reconstruct a run.

## Bound context and coordination

Start with the checkpoint, contract and relevant source. Prefer final evidence.
Load history or expand output when it can change a decision. Capture verbose
output once and return the command status, actionable diagnostic and evidence
path. For repeated checks, see [evidence and review reuse](references/review-reuse.md).

Use one implementer for serial work. Delegate only authorized, independent work
that justifies coordination cost. Give each worker the objective, base, owned
paths, invariants, exclusions, checks, expected result and consumer. Preserve
other writers’ edits. Specify when to notify the consumer. Promptly send blockers,
findings that change ongoing work and evidence another owner needs to proceed.
Combine routine progress with handoff. Use automatic final delivery when it
reaches the consumer. Preserve required user updates.

Start agents with fresh context using the supported history option. Include
applicable instructions and decisions. Inherit history only when needed.
Same-scope follow-ups retain context. Reuse an agent for targeted fixes. Replace
a reviewer when changed requirements invalidate its assumptions, or an implementer
when stale or unrelated context impairs its next assignment. Before transferring
ownership, finish or safely stop active work, save a checkpoint and confirm the
previous writer has stopped.

Check capacity before delegation and verify actual model routing. Avoid duplicate
leads, routine polling of [long jobs](references/measurement.md#long-jobs) and
unchanged retries after capacity or missing-input failures. If required review
cannot start, checkpoint dependent work and preserve the model requirement.

## Preserve acceptance and continuity

Keep required checks and reviews. Run focused checks first. Before expanding
an expensive run, try the smallest case that could disprove the claim through
the real entry point. At a range boundary, check the adjacent
excluded case and whether the caller can continue. For recovery or delivery,
trigger the event early. For example, bring a dependency online after startup
and observe the caller recover. Confirm the intended case ran. Save results,
failures and exit codes. Rerun affected checks. Reuse evidence within its verified
scope. Add review only when risk and authority justify it.

At a checkpoint, link evidence of what the consumer can now do. If successive
fixes leave it blocked, use the latest caller diagnostic to distinguish causes
or choose a fix. For a recurring constraint, identify its source, enforcement,
protection and limiting resource. If it needs to change, propose an alternative
and a check that preserves its protection. Keep the rule until its owner changes it.

Continue ready authorized work within stopping conditions. Record the base,
pending paths or hashes, checks, review status, blockers, owner and next action.
At handoff, link accepted and rejected results and identify required behavior
without direct evidence. Carry budgets, resource limits and holds across transfers.
After interruption, verify live state and command results. Track unresolved
findings and checks under the project's defect procedure.

## Measure the result

Compare equivalent accepted outcomes using elapsed time, input, uncached input,
output, required checks, valid review findings and reopened defects. Keep token
usage, dated cost estimates and allowance separate. Label unmeasured savings
as hypotheses.
