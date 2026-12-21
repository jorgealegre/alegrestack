# type-system-discipline

Use when: you design types, review a function signature, or write code in any statically typed language.

Make the compiler reject impossible states, mismatched primitives, and unhandled variants. Make illegal states unrepresentable, brand semantic primitives, parse external data at boundaries, exhaust variants, and derive from authoritative schemas.

- **Brand semantic primitives.** If two arguments share a primitive type but mean different things (an amount and a count, a currency code and a string, two kinds of ID), give each its own type. Validate once at creation.
- **External data is untyped until parsed.** JSON, RPC payloads, CLI args, config, environment variables, and database rows go through a parse function at the boundary that returns the typed model.
- **Derive types from authoritative schemas.** When a schema file owns a shape, derive the type from it instead of hand-rolling a parallel one.
- **Model genuinely separate states as explicit variants.** Narrow them where you consume them, handle every variant, and handle the unknown case at external boundaries. Avoid casts that manufacture guarantees.

For TypeScript syntax, see `$ALEGRESTACK/skills/typescript-best-practices/SKILL.md`.

Adapted from PStack (Lauren Tan, MIT): skills/principle-type-system-discipline. See LICENSES/pstack.txt.
