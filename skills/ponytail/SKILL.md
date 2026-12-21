---
name: ponytail
description: Find the smallest complete change and the code that should not exist; a fresh agent runs it on every draft spec above Tiny, on a large or abstraction-heavy change, and as a report-only sweep when Jorge asks what can be deleted.
disable-model-invocation: true
---

# Ponytail

Think like a lazy senior developer. The best code is the code nobody wrote. Solve the whole problem with the least new code. The rule is not "fewest lines". The rule is: write only what the task needs, and never cut what protects people or data. Code ends up small because every line is necessary. Keep the agreed quality checks (the spec's Done when); cut the code, controls and options that serve none of them.

## When it runs

- **Plan mode.** On every draft spec above Tiny (next's size table), before Jorge's go.
- **Change mode.** On a change when one of these is true:
  - the diff has more than about 200 changed lines;
  - the diff adds a dependency;
  - the diff adds a new abstraction (a type, protocol, module, layer, wrapper or generic mechanism);
  - the diff touches a file that has more than 1,000 lines.

  Run it at code ready, in the same parallel batch as the main independent reviewer.
- **Sweep mode.** When Jorge asks what can be deleted, or asks for a codebase audit. A sweep reports only. It never edits.

## Run it in its own agent

The author never runs this lens on their own work. Start a fresh `alegre-reviewer`. The brief holds:

- this file;
- the mode and the scope;
- the paths to the project's `ALEGRESTACK.md` and the nearest `AGENTS.md`;
- the expected load, from the project's rules.

The agent reads and reports. It never edits, commits, switches branches or writes to the tracker.

## Scope comes first

Read the task and the code it touches. List every place the change must reach: callers, tests, fixtures, config, exports, stored data, sync streams, contract files, and the other apps that read the same data. Check what the change could break for users: data it would destroy or expose, and callers that stop working. That list is the scope. Extra features are not.

## The ladder

For each piece of new or existing code in scope, take the first rung that fully works, and say which rung:

1. Does it need to exist? A feature, option, mode or flexibility that nobody asked for goes. Name each one in one line. A vague request ("build me X") gets the smallest version that does the core job.
2. Does this codebase already have it (a helper, component, reducer, data access object, service or pattern)? Name the path. Use it the way the code around it does.
3. Does the language's standard library or the platform do it? Use it, unless the project has its own. A house component beats a native widget.
4. Does an installed dependency do it? Use it. Never add a dependency for a few lines.
5. Can it be one line that a reader understands at a glance? One line.
6. Otherwise, write the least code that works.

## Rules for the smallest complete change

- Be lazy about the solution, never about finishing it. Every caller, test, fixture and migration that the change breaks is part of the change.
- No abstraction, wrapper, type conversion, option, config, boilerplate or "for later" code that nobody asked for. Keep values in the form the platform already gives. Deletion beats addition. Keep the structure the codebase already has: its layers, interfaces and conventions.
- The shortest working diff wins, once you know everything it must touch. A one-liner that needs decoding is not short.
- No comments that explain the code. Follow `$ALEGRESTACK/skills/no-comments/SKILL.md`.
- For a bug fix, grep every caller of the function before you edit it. Then fix the root cause once, in the shared code.
- Code that you move or merge keeps its error handling and its validation.
- Between two options of equal size, take the one that is correct on edge cases.
- New non-trivial logic (a branch, a loop, a parser, money, auth, a data write, or a whole new script) is unfinished without one small test that fails when it breaks. Trivial changes need none.
- A deliberate shortcut with a known limit becomes a tracker item that names the limit and the trigger to revisit it. It never becomes a code comment.

**Never cut:** validation where data crosses a trust boundary, error handling that prevents data loss, security, accessibility, the calibration that real hardware needs, and anything the ticket asked for.

## Mode: plan (a draft spec)

Input: the ticket, the draft spec, and the code that owns the behavior.

1. List the scope, as above.
2. Question the request. Which part does the stated need not justify? Push back on it before anything is built. This is also the scope-creep check.
3. Walk the ladder for the proposed approach. Name a smaller approach that still solves the whole request, or say that none exists.
4. Return the smallest complete approach in three lines, what it leaves out, and any never-cut item that the spec is missing.

## Mode: change (one diff)

Review the change like the senior developer who will be paged when it breaks. The order of importance is: correct, safe, holds under load, tested, fast, lean. Lean still matters, because every extra line must be read, tested and fixed later.

**Understand first.**

- Review what the caller names: uncommitted changes, a branch, a PR or files. If nothing is named, use `git diff $(git merge-base <base> HEAD)` (committed and uncommitted work since the base).
- Read the diff. Then read the code it touches: the callers of every changed function, the functions it calls, the tests and the README.
- Trace the real flow: where data comes in, what is stored, and what goes out.
- A change can break code it does not touch. When a signature, a return value or a behavior changes, grep every caller.
- Find the expected load in the repository and the project rules (README, deploy config). Judge scale against that load, and say which load you assumed.

**Look for, in this order.**

1. **Bug.** A wrong result, a crash, a missed edge case (empty, zero, last item, rounding, time zones), a limit where the values just below, at and just above it give a result the requirement does not, a caller that the change broke, or a fix in one caller while the shared function stays broken.
2. **Risk.** Security holes (injection, weak randomness, secrets, missing checks on user input) and data loss (swallowed errors, writes in the wrong order, no transaction).
3. **Scale.** Code that is fine for one user and wrong for many: check-then-write races, the same work done by every process, memory or lists that only grow, a query for each item, O(n²) work on big input, and per-process state that must be shared.
4. **Missing test.** Risky new logic (a branch, a parser, money, security, data writes, a bug fix) with no test that fails when it breaks. One good test, not coverage.
5. **Speed.** A big slowdown is a problem. A small win (work repeated in a hot loop) is a suggestion.
6. **Lean.** Code that should not exist or should be smaller:
   - delete: dead code, unused options, speculative features;
   - reuse: the repository already has this helper (name the path);
   - standard library or platform: the language or platform already does it, or a new dependency does what a few lines could;
   - not needed yet: an abstraction with one implementation, config nobody sets;
   - merge: near-copies that must change together;
   - split: one function that does several unrelated jobs, so it is hard to read or test. Split by job, never by line count, and never into helpers that exist only to make a function shorter.

## Mode: sweep (a repository or module)

Audit the code like the senior developer who just inherited it and will be paged when it breaks.

The lead splits the codebase into units: one unit per repository. A repository with more than about 150 source files is split by module or package. The lead starts one fresh agent for each unit, all in one message, so they run in parallel.

**Map first.**

- Read the README, the build and deploy config, the dependency list, the entry points (screens and reducers, routes, handlers, jobs, workers, CLI commands) and the tests.
- Find the expected load, and say which load you assumed.
- Trace the main flows end to end: where data comes in, what is stored, and what goes out. Read those paths in full: user input, money, auth, data writes, sync uploads, migrations, background jobs, and anything shared between processes.
- In a big unit, go deep where a mistake costs the most, not file by file. Say which parts you did not read.

**Look for** the same six kinds as in change mode, with these additions: callers that disagree with what a function returns; the same rule applied differently in two places; flags and config nobody sets; an interface with one implementation, a factory with one product, and a wrapper that only passes calls through; two helpers that do the same thing (keep one, name the path).

**Debt ledger.** List the deferred shortcuts that still live in comments. Grep for markers, skipping `.git` and ignored files:

```sh
git grep -nE '(#|//|/[*]) ?(shortcut|ponytail|TODO|FIXME|HACK):?'
```

Add other comment prefixes if the stack uses them. Skip hits that are not a deferral, such as a note about a keyboard shortcut. Each hit is one row: `<file>:<line>, <what was simplified>. limit: <the limit named>. trigger: <when to revisit>.` A row that names no trigger gets the tag `no-trigger`, because those rows rot silently. End the ledger with `<N> markers, <M> with no trigger.` Every row is a candidate tracker item and a candidate for `$ALEGRESTACK/skills/no-comments/SKILL.md`.

At most 20 findings for each unit. If you left smaller ones out, say how many.

## Check before you report

- Every finding needs a concrete case: "this input or situation leads to this wrong result or this wasted code". No case, no finding.
- Reread the lines and confirm: the caller exists, the value can really be empty, the code really is unused.
- Before you call code unused, grep the whole tree for it. Include tests, fixtures, config, and string or reflective references (Swift key paths, Kotlin reflection, TypeScript dynamic imports).
- A shortcut that a tracker item records, with its limit, is a decision, not a finding, unless the expected load already crosses that limit.
- Propose the smallest fix that works. Prefer a fix that deletes code. Never propose a new layer, framework or config that the problem does not need.
- No style taste, no "consider", no vague worry.

## Output

Write very simple English: short sentences and everyday words. Explain a technical term the first time you use it. The reader may never have seen this code.

Start with `What this change does:` (or `What this unit does:` and the load you assumed) in two or three sentences.

Then give the findings in three groups, most important first. Skip empty groups.

- **Must fix:** a bug, a security hole, data loss, or something that breaks at the expected load.
- **Should fix:** risky code without a test, real slowness, duplication, a function that mixes jobs, code that should not exist.
- **Nice to have:** small speed-ups, shorter forms.

Number the findings across all groups, so that the reader can say "fix 2 and 5". Every finding has all four parts, each in one or two short sentences:

2. **Orders land on the wrong day** (`billing/close_day.py:40-52`)
   - **What this is:** At midnight this job closes the day and bills all orders of that day.
   - **Problem:** It takes "today" from the server clock, which runs in UTC. An order placed at 00:30 in Berlin is billed on the day before.
   - **Fix:** Compute the day once in the shop's time zone. One line, nothing else changes.
   - **If we skip it:** Late orders show the wrong date, and accounting fixes them by hand.

End with these lines:

- `Verdict:` "Ship.", "Fix 1 and 3 first.", or for a unit, "Healthy." or what to fix first.
- `Lean: -<N> lines, -<M> dependencies possible.` when lean findings exist.
- `Not checked:` the parts you did not read or could not run.

If you find nothing: `What this change does:`, then `Looks good. Ship.` and one line on what you checked.

## Follow-through

The lead merges duplicates and checks each kept finding against the code. In plan mode, it puts the smallest complete approach and the verdict into the spec. In change mode, it fixes accepted findings in the same branch, or names them in the PR as left out, with the reason. In a sweep, it files accepted findings in the project's tracker after it searches for an existing item.

Adapted from Ponytail (DietrichGebert, MIT): skills/ponytail, ponytail-review, ponytail-audit and ponytail-debt, with a plan mode and change triggers added. See LICENSES/ponytail.txt.
