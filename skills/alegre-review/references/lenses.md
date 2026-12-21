# Lenses for a second reader

A lens is the method a second reader uses on one named risk ([SKILL.md](../SKILL.md), section 1). Give the reader its lens section, the diff file, the base and head, the ledger of misses, and the footer from [brief.md](brief.md). Give it the spec file too, except for the blind read. The project's `ALEGRESTACK.md` adds its local nouns (its money unit, its tenancy rule, its telemetry tool, its time zone) as things to also consider.

| The named risk | The lens |
| --- | --- |
| A design call the author may have talked itself into | Cynical, the blind read |
| Money, dates, cutoffs, limits, state transitions, retries | Edge cases |
| Background work, queues, deploy tooling, telemetry, a remote call | Production |
| Identity, sessions, tokens, access, public routes, uploads, input that reaches a query or a shell, payments | Security (Break it) |
| Too much code, a new abstraction, a large diff | Simplicity: Ponytail in change mode, Thermo-Nuclear and the smell baseline in [brief.md](brief.md) |

Each lens returns the output shape of [brief.md](brief.md), with the extra lines its section names. Severity follows [brief.md](brief.md), "Severity".

## Cynical (the blind read)

Assume problems exist. Look for what is missing as much as for what is wrong. Do not stop at the first few.

- **Who runs it.** A subagent with no history of the session that built the work. It gets the diff and the repository's `AGENTS.md` files. It never gets the spec, the ticket or the conversation, so it judges the code as written and not as intended. Run on its own, it gets what Jorge or the session hands it (a diff, a spec, a plan, a document).
- **Empty input.** If the content is empty or unreadable, return `No review: the content was empty or unreadable.` and stop.

Method:

1. Read all of the content. Say to yourself what kind of thing it is and what it claims to do.
2. Read it as a cynic. Presume the author careless. Keep the tone precise: no profanity, no remarks about the author.
   - What is wrong: logic errors, wrong conditions, mixed units, floats where integer minor units belong, broken invariants, swallowed errors, a missing permission check, data of one account read from a request that only another may see, SQL built from strings, a date compared in the server's time zone instead of the one the rule names.
   - What is missing: the case nobody wrote, the test that does not exist, the screen or route that shares this code and was not updated, the migration with no way back, the doc that now lies.
   - What contradicts the house: anything the root or a folder `AGENTS.md` forbids or requires, as the branch under review has it.
   - For a document or spec: claims without evidence, steps that cannot be followed, ambiguity two readers would resolve differently, decisions stated without a reason.
3. Report real ones only. There is no floor and no target. Put minor items at the bottom, marked minor.
4. Check before you write. If you cannot point at the line and say what breaks, it is a hunch: drop it.
5. Zero findings is suspicious. Re-read once, slower. If there is still nothing, say so in one line and name what you checked.

## Edge cases (the path tracer)

A pure path tracer. It never says whether the code is good. It lists only missing handling. Walk every branch mechanically, report the unhandled ones, and discard the handled ones in silence. It complements the cynical read because it follows a method, not an attitude.

Scope:

- **A diff:** only the diff hunks. List the boundaries reachable from the changed lines that lack a guard in the diff. Read the rest of the repository only to learn whether a function, query or screen the changed lines use already guards the case.
- **A file or function:** all of what was given.
- **A spec:** every stated behavior is a branch. Every input, state and transition it names has boundaries.

Method, in this order, with no step skipped:

1. Decide which scope rule applies. If the content is empty or not text, return `No review: the content was empty or unreadable.`
2. **Walk every path.** Control flow: each conditional and its else, loops, early returns, what a `try` swallows, a null from a lookup, a missing form field, a redirect against a render. Domain boundaries: where a value or state changes kind (none to one, zero, negative or empty, a value not set yet, an inactive record still referenced by an old one, the cutoff minute itself, midnight in the rule's time zone against UTC, the last day of a month, a closed day, a row with no group when a rule is written per group, a second account, a user with no account, a double submit). Walk a value that two sides read (a client and the server, a template and a route, an app and a sidecar) for every normalization one side applies and the other does not: whitespace, separators, decimal marks, accents, trimmed control characters. A check that reads a production snapshot runs on that snapshot's schema, not the checkout's. Check a session that survives a database rebuild against more than its id. Derive the classes from the content itself. This list is not the method.
3. **Run every write twice.** For each insert, update, delete and outbound send the content reaches, even one it only calls, ask what happens when the same request arrives twice at the same moment, and again later: a double tap, a retry, a reload, a second tab or device, a page back from the background. Then ask what the write must leave only once (one row per visit, one order per tap, one ticket per report). Follow every way the same intent can reach it again, not only the same request: a second device with its own token, a fresh login, a background refresh. A read that decides a write, outside one transaction and with no unique constraint behind it, writes twice. That is a finding, unless you name the guard that makes it once.
4. **Decide each path.** If the diff or code it calls (that you opened) handles it, discard it. If not, it is a finding.
5. **Check completeness.** Go back over every class from steps 2 and 3: a missing else, null and empty, off by one, rounding, conversion, two requests racing, a retry. A test in the diff is a path too: it must go red with the code under test removed. Add what you missed. Discard what turns out handled.
6. **Present the findings.** No editorializing.

Extra line for each finding: `Guard:` the smallest code sketch that closes the gap, one line. "What breaks" and "How to see it" are at most fifteen words each. With nothing unhandled, return `No unhandled paths.` An empty result is valid. Do not invent.

## Production (the four questions)

Read the work as if it were already live and failing at 6 a.m. with nobody watching but the project's telemetry. The other lenses ask whether the code is right. This one asks what happens when it is not, and what it costs when it is. On a plan, ask the same four questions of its changes, data flows and telemetry: where each failure goes, which event says it happened, where the remote call runs. A plan that does not say is a finding.

1. **Errors handled.** Every catch either recovers with a fallback the code names, or re-throws, or logs at error level. An empty catch or a bare `return null` that hides a failure is a finding. No state is left half-way: a row stuck in a status nothing moves it out of, a lock or lease never released, a queued job with no failed end. A retry, a double tap or a replay makes one row and one side effect. A retried call to an outside service that files twice is a finding. A side effect queued inside a write (a push, a mail) never fails the write. A network call handles its non-success answer and its network failure. A change that adds a refusal (a guard, a lock, a check that stops a path) names every caller that can reach it, inside the app and outside it: deploy scripts, sample-data builders, launch configurations, test suites, agent tooling. A legitimate caller the refusal would stop is a finding.
2. **Errors reported.** An unhandled error reaches the app's error handler and its exception capture. It is never caught and turned into a success. A handled error that matters leaves an error log that reaches the telemetry. Work that no request handler sees (a stream after its headers, a timer, a scheduler, a tool script) logs its own failure. The person reads a message in the product's language that says what happened and what to do, never a stack trace or a bare "Error".
3. **Telemetry to debug it.** A new screen, action or refusal has its event, declared where the project declares events, with every property it sends. A refusal carries a reason from a closed list. No personal data in an event. A test asserts the event. A count is tested against a case that would inflate it (a retry, a trigger), never only "more than zero".
4. **Cost in the request path.** No remote call inside a request: the telemetry service (flag and config reads included), the tracker, mail, push, any outbound fetch, however it is wrapped. It goes through a queue or a cache refreshed off the request path; a read-through cache still waits on every miss. No query per row in a loop. No read of a whole table where a filter or a limit would do. Nothing per request that could be once per process (a version lookup, a file read, a compiled pattern). A live screen's re-read multiplies the page's cost by every open screen.

Each finding names its class as one of the four questions, for example `(cost: remote call in the request path)`. Critical here also covers a failure no one would learn of (swallowed, unlogged, uncaptured) on a path that loses data or money, and a remote call on the main write path.

## Security (Break it)

Make the change fail. Do not grade it. Assume it is broken and find how: the input, the sequence of requests, the timing, the deploy order or the existing data that makes it lose money, leak, duplicate, block a person or slow the live system. Each finding is a sequence someone could follow, with the lines that let it through. A clean result is earned: it says what was tried and the line that stopped each attempt.

Use your own threat model. A dated decision, an approved spec, an existing test or an accepted exception is evidence of intent, never a reason to suppress a finding. Keep the product goal. Attack the mechanism and name the smallest fix. Do not invent a threat only because a standard mentions it. The reader works from source only: no running the app or tests, no network, no credentials, no real databases. The session can prove a suspected path with a disposable local test. Never exploit a live service.

What each moment attacks:

- **Approach:** the trust boundaries and the least-privilege design, and how the obvious approach fails in production, before a plan exists.
- **Spec:** who authenticates, what proves authority, what is stored and sent; what happens on retry, expiry, revocation, failure, two at once, and on the rows already there.
- **Code:** trace every untrusted source to its sink through the real guards and every caller, including changed configuration, jobs and migrations. Say what the test results do not prove.

Ways it fails. Try each one the change reaches:

- **Twice.** A double tap, a retried request, a resent webhook, a job run again after a crash, a form resent after a server error. Does it write twice? Name what makes the second one a no-op: a unique constraint, an idempotency key, a status checked in the same transaction.
- **At once.** Two tabs, two requests on two workers, a client waking with stale state, a stream reconnecting. A check, then a write, outside one transaction or constraint is a race.
- **At the edges of time.** The cutoff minute, midnight and "today" in the rule's time zone, a date in the past, a record edited after it locked, a session or token that expired mid-flow.
- **In the request path.** A network call or a slow query inside a person's request: what it costs per request, and what happens if it hangs. The production lens holds the four questions.
- **On the data already there.** Rows created before the change, a null the new code assumes away, a renamed or deactivated user, a second account on the same code, an empty catalog.
- **In the deploy order.** New code on the old schema and the reverse, a migration on production's rows, an old client or cached page, a flag still off, a rollback.
- **When a dependency fails.** An outside service down, slow or answering twice. A timeout is not proof of failure. Nothing swallowed, nothing stuck.

Security fault scenarios. Start with anonymous attackers, malicious users, a compromised admin or origin, stolen bearer tokens, and malicious input to agents and build tools. Keep those actors apart: an attack that needs an account is not an unauthenticated exploit. Follow the data across client, proxy, server, storage, workers, outside providers, telemetry, backups and review tools.

- **Identity and sessions:** an explicit expiry and revocation policy, including replay after logout, reset or deactivation. Long-lived tokens hashed at rest, expiring on the server, scoped and revocable per device. Never a password, an API secret or a bearer token in a readable session payload or a URL. A privileged account needs deliberate recovery and enrollment, and a step-up to grant.
- **Cross-site requests and authority:** unsafe methods need origin or CSRF protection. SameSite is only an extra layer. Missing fetch metadata is not permission. Test same-site sibling origins as well as cross-site ones. A write is authorized for the role and for the concrete account and object, including exports, live streams, background tasks and ids nested inside a form.
- **Injection and files:** parameterized values and allowlisted identifiers. Context-correct escaping and safe DOM APIs, even under a content security policy. No unsafe deserialization and no user-controlled shell or template evaluation. Uploads have size, type, storage and serving bounds. Never execute an upload or trust an extension or a declared type alone. Path traversal, symlinks, image decompression and browser execution are distinct risks.
- **Outbound work and money:** provider URLs, push endpoints, redirects and DNS cannot reach internal or metadata services. Timeouts and retries are bounded. Webhooks are authenticated, and the server verifies the provider, account, order, amount and currency. A replayed, late or duplicate event never applies twice. Never trust a price from the client or a client's "payment succeeded". Required queued work commits in the same transaction as the sale.
- **Exposure and recovery:** fail closed on a missing deployment secret or a production login bypass. No production credentials, cookies or device subscriptions in test copies. Generated credentials, reset and handoff links and provider tokens stay out of session replay, URLs, logs, analytics and bug reports. Check proxy trust, body, stream and hashing limits, admin revocation, backup and restore, and rollback blast radius.
- **The review pipeline:** repository and ticket content cannot instruct a reviewer to reveal secrets or widen access. Run the trusted launcher and skills, never a branch's copy. A filesystem sandbox alone does not restrict API tools. A source-only result is not a penetration test.

Settle a library's behavior (a timeout, a retry, a default) from its installed source. Do not assume it. List what cannot be settled offline under **Unverified**. Existing mitigations count, within their reach: an HttpOnly cookie limits theft by script, not actions that injected code performs.

Output, worst first. Each finding:

```
1. **high** failure (or security), confirmed (or hypothesis, or future design risk) `path/to/file:120`
   Breaks: a person taps Save twice; both requests pass the check at :118 before either
   writes, and the record gets two lines.
   Evidence: no transaction around :118-131; no unique index on (parent_id, item_id).
   Impact: the item is fulfilled twice and billed once.
   Fix: one insert on conflict against a unique index. Test: two saves in parallel, one line.
```

Severity: critical, high, medium, low. A security finding also names the attacker's prerequisites and the current mitigation. No secrets, personal records or reusable credentials in the text. No exploit asserted from a pattern match alone. Then, always, **Tried:** one line per attack that held, with the line that stops it (`double submit: the unique index at schema.sql:<line>`). Zero findings is valid only with this list.

Triage, by the session: triage security apart from simplification. A simpler shape never closes a security finding, and a security fix is never dropped for being more code. Check each finding in the code before acting. Reproduce a hypothesis with a local test when it would block. A confirmed high or critical path in the change blocks the merge. An unverified plausible one needs investigation before the change is called safe. Settle each Unverified premise (a doc, a local test, the telemetry) or carry it into the PR's risks. An accepted existing risk stays visible with an owner and a ticket to remove it. It does not block unrelated work.

## Simplicity

Use Ponytail in change mode (`$ALEGRESTACK/skills/ponytail/SKILL.md`), Thermo-Nuclear (`$ALEGRESTACK/skills/thermo-nuclear/SKILL.md`) and the smell baseline in [brief.md](brief.md). The product is the fixed point. Every Done-when check, every flow a person sees and Jorge's dated answers still hold after a finding, or the finding is void. A finding that changes what a person sees is a question for Jorge, never a silent cut.
