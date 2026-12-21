# migrate-callers-then-delete-legacy-apis

Use when: you introduce a new internal API while old callers still exist.

Migrate the callers and delete the old API in the same wave instead of keeping a compatibility layer. List the supported callers, migrate them, verify, and then delete the obsolete path.

- Update tests to assert the new contract, and delete tests that only protect pre-refactor implementation details.

**When this applies:**
- No external users depend on backward compatibility.
- The project can absorb coordinated breaking changes.
- The new API is part of a simplification or refactor initiative.

Adapted from PStack (Lauren Tan, MIT): skills/principle-migrate-callers-then-delete-legacy-apis. See LICENSES/pstack.txt.
