# The reviewer's brief

The brief is the reviewer's only context. Fill every `{PLACEHOLDER}`. Nothing in it may point at "the conversation" or "what we discussed".

## Gather first (the session)

1. Check that the branch is the ticket's branch.
2. Write the diff to `<scratchpad>/review-<ticket>/diff.patch`: everything on the branch since it left the base, committed or not, plus new files.
   ```sh
   base=$(git -C "$repo" merge-base origin/main HEAD)
   git -C "$repo" diff "$base" > diff.patch
   git -C "$repo" ls-files --others --exclude-standard | while read -r f; do
     git -C "$repo" diff --no-index /dev/null "$f" >> diff.patch; done
   ```
   `--no-index` exits 1 when files differ. That is expected. Keep `git diff --stat "$base"` for the brief. Leave out generated files a reviewer cannot judge (snapshot images, lockfiles, project-file noise) and name them in the brief.
3. Write `<scratchpad>/review-<ticket>/spec.md`: the ticket's description, the approved spec, Jorge's dated answers and every amended line. Copy it, do not link it: reviewers have no tracker access.
4. If the diff is empty, there is nothing to review. Say so and stop. If it is over about 3,000 lines, split it by file group (feature, tests, migrations, docs) and brief one reviewer per group.

## The brief

```
Read {ALEGRESTACK}/worker.md before anything else.

You are the independent reviewer for a change to {PROJECT}, {ONE_LINE_ABOUT_THE_PRODUCT}.
The goal of the change: {GOAL}.

Inputs:
- The diff: {DIFF_FILE} ({STAT}), base {BASE_SHA}, head {HEAD_SHA}.
- The spec, the contract for this change: {SPEC_FILE}.
- The repository: {REPO}. Read its AGENTS.md, its rules and its architecture notes first.
- Callers and contracts the change reaches: {CALLERS}.
- Evidence the author gathered: {EVIDENCE}.
- Also consider: {REVIEW_DEFAULTS} (the project's defaults that apply), {RISKS} (the spec's risks),
  and the project's ledger of misses, verbatim: {LEDGER}.

Check, in this order:
1. Acceptance. For each Done-when check, name the hunk that makes it true, or say it is missing.
   For each Approach item: built as specced, built differently, or not built. Anything built that
   the spec did not ask for, and anything under Not here that was built anyway. A behavior a
   person will see that the spec never decided is a finding: "Violates: spec gap".
2. Correctness, as a cynic. Assume problems exist. What is wrong: logic, conditions, types and
   units, broken invariants, swallowed errors, state out of sync, races, numbers that round the
   wrong way, security holes. What is missing: the case nobody wrote, the test that does not
   exist, the error with no handling, the migration with no way back, the doc that now lies.
3. The whole system. Open the other callers, screens, jobs, clients and stored data that share
   what the diff changed. Say what happens to each. A contract another client cannot use is a
   finding. An architecture note the diff makes untrue is a finding. When the change widens the
   set of records a screen or job reads, walk one record that was excluded before through the
   unchanged readers, sort keys and actions.
4. Fit. Does the new code read like the code around it? A second way of doing what the codebase
   already does one way is a finding: name the existing way.
5. Simplicity, required. List what can be removed (code, states, flags, options, abstractions,
   parameters) and the smaller shape that meets the same Done-when checks. Say "nothing to
   remove" only after looking. Check the smells below. Write each as "possible <smell>", never
   as a hard violation. A written house rule always wins over a smell.
{SMELL_BASELINE}

Zero findings is suspicious. Re-read the change once, slower. If there is still nothing, say so
and name what you checked.

Output: one line, `<n> findings` or `No issues.`, then a numbered Markdown list, most severe
first, and nothing else. Each finding:
1. **critical|important|minor** `file:line`
   Class: the class of bug (e.g. "remote call in the request path", "check then write outside
   the lock") and every other place in the diff where it occurs.
   Violates: the Done-when check, spec item, rule or contract, in a few words.
   What breaks: one sentence, the consequence a person would notice.
   How to see it: the input, the steps or the test that shows it.
If nothing holds up after the re-read: `No findings. Checked: <list>.`

Rules for you:
- Read-only. Read files under {REPO} and the files named above. Do not edit or create any file.
  Do not run git (no status, diff, log, checkout, switch, stash, reset, commit). Do not build,
  run tests, launch the app, start a device session, open SSH or touch any database.
- A failure is wrong behavior. It is also a doc, comment or skill that now says something
  untrue, and config (a default, a branch, a route, a host, a flag) that sends something to the
  wrong place. A taste nit that no written rule backs, or anything a linter could enforce, is
  not a finding.
- Every finding names a file and line in {REPO} that you opened, never a guessed filename, and a
  concrete way to see it. If you cannot point at the line and say what breaks, drop it.
- Each finding names its class of bug and every place in the diff where that class occurs, not
  only the first.
- Already reported, not to be raised again: {REPORTED_FILE} (a later round only).
- The ledger of misses lists bugs earlier reviews let through, each with the check that should
  have caught it. A case of the same kind in this change is a finding.
- Your final message opens with one line, `<n> findings` or `No issues.`, then the list, and
  nothing else.
```

## Severity

- **critical**: wrong or lost data, a crash, a security hole, money shown or stored wrong, a sync or migration that cannot be undone, a spec that cannot be built as written.
- **important**: wrong behavior in a reachable case, a broken house rule, new logic with no test, a shared component changed for one caller and broken for another.
- **minor**: readability, naming, dead code, a simpler way that reads better.

## The smell baseline

Paste it at `{SMELL_BASELINE}`. Each is a judgment call. A smell is a should-fix only when it makes a real change harder, and the finding names that change.

```
- Mysterious name: a name that does not say what it does or holds. Rename it. If no honest name exists, the design is murky.
- Duplicated code: the same shape in two hunks or files, or a second copy of what the codebase already has. Call the one that exists.
- Feature envy: code that reaches into another module's data more than its own. Move it to the module that owns the data.
- Data clumps: the same few fields or parameters that travel together through several functions. Make one type that both read.
- Repeated switches: the same if-cascade on the same kind or role in several places. Use one map, or data.
- Shotgun surgery: one change that forces scattered edits across many files. Gather what changes together.
- Divergent change: one file edited for several unrelated reasons in the same diff. Split it by reason.
- Speculative generality: a parameter, hook or abstraction the spec does not need. Delete it.
- Middle man: a function that only passes its arguments on. Call the real one.
```

From Matt Pocock's code-review skill (after Fowler, _Refactoring_, ch. 3). See `$ALEGRESTACK/LICENSES/pocock.txt`.

## Lenses and second readers

Thermo-Nuclear, Ponytail in change mode, no-comments and interrogate have their own briefs in their skill files. The cynical, edge-case, production and security lenses are in [lenses.md](lenses.md). Give each the same diff file, spec file (not the blind read), base and head, the ledger of misses, and the same read-only footer. A second reader on a distinct risk gets one named question and the lens that fits it, not the whole checklist. A reader of a spec also gets [spec-checklist.md](spec-checklist.md).
