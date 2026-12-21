---
name: tdd
description: Fix a bug test-first: write a focused regression test, see it fail for the intended reason, fix, see it pass; use when the bug has an obvious cheap local test path or when Jorge asks for a failing test, and skip it when the test path is unclear, expensive or integration-heavy.
disable-model-invocation: true
---

# Test-first bug fix

When a bug has a clear, cheap test path, make the broken behavior executable before you change production code. The goal is a focused regression test that fails before the fix and passes after it.

Do not force a test when it is impractical. If the test would need broad harness setup, brittle mocks, slow end-to-end infrastructure, production-only state, vague reproduction steps, or a lot of unrelated fixture churn, do not add a new test. Use the closest useful check instead.

## Steps

1. **Understand the bug.** Name the intended behavior, the current behavior, the affected path and the smallest observable reproduction.
2. **Choose the narrowest executable check.** Prefer the closest unit, component, integration or regression test that the code path already uses. If no practical test path is obvious, do not build one from scratch only to satisfy this workflow.
3. **Write the failing test first.** Add the smallest focused test that would have caught the bug. The test encodes the intended behavior. It does not mirror the current implementation.
4. **Run the new test before the fix.** Confirm that it fails for the intended reason. If it passes, or fails for an unrelated reason, correct the test or the reproduction before you edit the implementation.
5. **Fix the bug.** Make the smallest production change that gives the intended behavior and keeps the nearby contracts.
6. **Rerun the regression test.** Confirm that it now passes. Then run the project's tests for the area you touched.

## If a failing test is impractical

Use the closest executable regression check instead: a targeted script, a reproduction command, UI or browser automation, a snapshot comparison, a log assertion, or a focused integration check.

Prefer no new test over a bad test. A bad test mostly tests mocks, has a mock that returns or raises what the real dependency never would (take a mock's behavior from a recorded response, the dependency's docs or types, or a contract test), encodes implementation details, depends on timing or unrelated global state, needs expensive infrastructure for a small fix, or would be deleted right after it proves the fix.

## Guardrails

- Do not change a test only to match a wrong implementation.
- Do not weaken an existing assertion unless the expected behavior really changed and the reason is clear.
- Keep the regression test on the bug. Avoid broad fixture churn and unrelated coverage.
- If the bug is flaky, make the test deterministic where possible, and say which signal the test locks down.
- If the bug exposes a wider class of failures, land the focused regression test first. Then consider tests for the sibling cases.
- Commit the failing test before the fix, so the history shows it red and then green (`$ALEGRESTACK/principles/sequence-verifiable-units.md`).

## Reply

Report the evidence, not only the outcome:

- Name the failing-before test or check, and the failure it produced.
- Name the passing-after run, and any nearby checks you ran.
- If you could not show a failing-before result, say why, and describe the closest regression check you used instead.

Adapted from PStack (Lauren Tan, MIT): skills/tdd, with the mock-drift rule from Matt Pocock's skills (MIT): skills/engineering/tdd. See LICENSES/pstack.txt and LICENSES/pocock.txt.
