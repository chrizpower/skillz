---
name: lean-squad
description: Reduce agent context and coordination costs, prepare bounded autonomous work, or audit Codex session token usage. Use for agent cost optimization or an explicitly quota-limited run; not ordinary code-performance optimization.
---

# Lean Squad

Reduce context and coordination cost while preserving accepted scope, required
validation and existing authorization. This skill grants no additional authority.
Use destination rules for models, commands, storage and review. The bundled
measurement helpers support Codex logs; optimization and preparation do not require them.

## Select the task and result

- **Optimize:** identify cost drivers from relevant evidence. Report recommended
  changes, required checks to preserve, and how to measure the result. Implement
  changes only within the authorized scope; label unmeasured savings as hypotheses.
- **Prepare work:** define bounded assignments and a resumable checkpoint. For a
  replacement, choose a first milestone that compares observable behavior through
  an existing caller using the same representative input. Use
  [the project profile](assets/project-profile.example.md) only when a reusable
  handoff is needed; fill applicable fields from destination rules.
- **Explicit allowance budget:** also follow
  [allowance control](references/measurement.md#allowance-budget). Without a budget
  request, do not introduce quota stops or require quota telemetry.
- **Completed-session audit:** follow
  [session audit](references/measurement.md#session-audit). Report usage, evidence
  coverage and cost drivers. Read recorded events only; never resume, contact or
  spawn agents to reconstruct an audited run.

## Bound context and coordination

Start with the checkpoint, contract and relevant source. Prefer final evidence.
Load history or expand output when it can change a decision. Capture verbose
output once and return the command status, actionable diagnostic and evidence
path. For repeated evidence or equivalent task instances, read
[evidence and review reuse](references/review-reuse.md).

Use one implementer for serial work. Delegate only authorized, independent work
that justifies coordination cost. Specify objective, base, owned paths, invariants,
checks, exclusions, result and consumer. Preserve other writers' edits.
Name the event that needs a message. Promptly share blockers, findings that
change ongoing work, and evidence that unblocks another owner. Combine routine
progress with handoff. Use automatic final delivery when it reaches the consumer.
Keep required user updates.

Start agents with fresh context by default using the supported history option.
Include applicable instructions and decisions. Inherit history only when needed.

Reuse agents for targeted fixes within the same scope. A follow-up retains
context. Use a fresh reviewer when changed requirements invalidate prior assumptions.

Replace an implementation agent when unrelated context or stale assumptions
would impair the next assignment. Before transfer, complete or safely stop
active operations, save a checkpoint, and confirm the previous agent no longer
writes to the assigned paths.

Confirm actual model routing; do not infer it from role names. Avoid duplicate leads, routine polling of
[long jobs](references/measurement.md#long-jobs), and unchanged retries after
capacity or missing-input failures. Check available capacity before delegation. If required review cannot
start, checkpoint before work that depends on it; do not silently substitute models.

## Preserve acceptance and continuity

Run focused checks first. Keep required checks and reviews. Before expanding an expensive run, try the smallest
case that could disprove the claim through the real entry point. At a range
boundary, check the adjacent excluded case and whether the caller can continue.
For recovery or delivery, trigger the event early. For example, bring a
dependency online after startup and observe the caller recover. Confirm the
intended case ran.
Save results, exits and failures. Rerun affected checks. Reuse evidence within
its verified scope. Add independent review only when risk and authority justify it.

At a checkpoint, state what the intended user or component can now do and link
the evidence. If successive fixes leave that outcome blocked, use the latest
caller diagnostic to choose a fix or a check that distinguishes possible causes. For a recurring constraint,
check its source, enforcement, protection and limiting resource. If a rule needs
to change, give its owner an alternative and a check that preserves the protection.
Keep the rule in force until its owner changes it.

Continue ready authorized work within scope and stopping conditions. Record
base, pending paths/hashes, validation, review status, blockers, current ownership
and next action in a checkpoint. At handoff, link accepted and rejected results and
name required behavior that still lacks direct evidence. Preserve existing budgets, resource
limits and holds when applicable; a fresh agent does not reset them. After
interruption, verify live state and command results. Keep findings and unresolved
checks open under the project's defect procedure.

## Measure the result

Compare elapsed time, input and uncached input for equivalent accepted outcomes.
Include output tokens, valid review findings, required checks and reopened defects. Keep tokens,
dated cost estimates and allowance separate. Verify savings against measured usage.
