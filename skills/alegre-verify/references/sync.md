# Verify sync, migration and data parity

Use two independently observable local or test endpoints. Record the authorized test environment and export commands in the project settings. Use separate test accounts when ownership, sharing or isolation is part of the claim. Seed a known change, interrupt or disconnect one side when relevant, reconnect, and wait on a measurable convergence condition with a deadline. Reopen both views and verify which records each account can see. An empty queue alone does not prove that the records agree.

For data parity, let the project's adapters read the expected and observed sources independently. They own schema mapping, canonical keys, date precision, numeric formats, tombstones and the set of shared columns. Produce JSON shaped like `{"entries": [{"id":"fixture-1","amount":25}]}` on each side. Compare the exports with the [shared comparator](../scripts/compare-rows.py). From the consuming root run:

    python3 .alegrestack/skills/alegre-verify/scripts/compare-rows.py expected.json actual.json

The comparator checks table membership, row identity and every exported value. Exit 0 means equal, 1 means different, and 2 means invalid input. Use `--key` for a different identity field. Check that a deliberately changed test value and a missing row both fail. Keep private snapshots outside version control. Keep fixture expectations for which tables or records must exist; matching partial exports can agree on the wrong result.
