# Evidence and review reuse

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

Where project rules permit, review a shared contract once when its assumptions,
invariants, authority, failure behavior and acceptance criteria match. Identify
variable commands and data. Check each instance's bindings, changes and execution
evidence through its required review path. Keep its evidence links.

Reuse results only for identical effective inputs within the original scope.
Preserve historical reviews with that scope. Review changed assumptions or
semantics before dependent work.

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
