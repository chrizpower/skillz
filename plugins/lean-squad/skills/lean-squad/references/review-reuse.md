# Evidence and review reuse

Use when repeated evidence or equivalent task instances consume review context.
Project acceptance and review requirements govern any reuse.

## Compact evidence

For verbose commands, retain required stdout, stderr and the command exit status
together. Link the capture from the handoff with enough diagnostic context for
the next owner to act. Include size and digest when needed to identify the
artifact. Report short results directly.
Preserve required bodies and meaningful repeated occurrences; matching bytes alone
do not justify removing evidence.

Distinguish the command's exit status from capture or runner failure. Truncated
output is incomplete evidence; missing stderr or exit status is unknown. Do not
reconstruct lost historical output or claim a pass from a successful precheck.
Use cheap shape, hash and binding checks before expensive gates where useful;
they do not replace semantic review or acceptance tests.

## Equivalent task instances

Similar file shape does not establish equivalent behavior. Use a shared contract
only when assumptions, invariants, authority, failure behavior and acceptance are
unchanged; identify the variable command/data fields.

Where project rules permit, review that common contract once, then check each
exact instance's bindings, changes and execution evidence through the required
review path. Reuse evidence only for identical inputs and covered scope; retain
each instance's evidence links. A changed assumption or semantic rule requires
focused review before dependent work proceeds.

Preserve historical reviews as evidence of their original scope. Do not rewrite
them to imply coverage of a later contract. This procedure grants no authority
to omit required checks or reviews.

## Build and input identity

A decoder must recover after an interrupted import. A package test passed, but
the release build selects features during linking. Identify the effective
features and the executable the caller launched, then rerun the recovery check
with that build. The package result still covers its original configuration.

If only the fixture generator changes, identify how the decoder selects inputs.
For a directory scan, an added empty file changes membership even when every
previously listed hash matches. Verify membership, contents and any significant
order against the files the run will read, or bind the run to a verified immutable
snapshot. A note outside that set permits reuse review if all other material
dependencies match, including the executable, expected results, environment and
interruption point. If identity is uncertain or changed, rerun the affected
recovery check. Check the generator separately if its behavior is part of the claim.

## Reviewer handoff

Review consequential contract choices before implementation. Freeze routine
edits before final review. When reviewer context grows, weigh the cost of a
handoff against retaining that context. A fresh reviewer needs the contract,
delta, evidence and open questions. Compare time to a usable review, valid
findings and later defects, including handoff effort.
