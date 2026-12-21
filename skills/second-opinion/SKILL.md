---
name: second-opinion
description: Bring in a model from the other vendor (Codex for a Claude lead, Claude for a Codex lead) as a reviewer, a challenger, a judge, a verifier or a twin that does the same mission in parallel; use it at every plan challenge, code review, verification reader and judge, for research or design with more than one good answer, and when Jorge says "second opinion", "ask codex", "ask claude" or "work with codex".
---

# The other vendor

The rule and where it applies: `$ALEGRESTACK/START.md`, "Two vendors". The other vendor is the program that does not lead the session. A Claude session brings in Codex. A Codex session brings in Claude. When the project's `ALEGRESTACK.md` names its own route, such as a wrapper script, use that route.

The other model has its own judgment. Give it the material and the goal, not your conclusion. It can be confidently wrong, so check each finding in the code before you repeat it.

## Standing delegation permission

Jorge authorizes configured helpers to read the private project source, diffs, specs and synthetic tests needed for an authorized task. Start the helper for planning, implementation, verification or review without asking again. Include the permitted source scope in the brief. Keep customer data, credentials and production access outside it and honor narrower task or project limits.

## Pick the mode

- **Review**: a branch, a spec or a trail, read-only.
- **Consult**: a question, a plan or a design, with the context it needs.
- **Challenge**: consult, and ask it to find how the change breaks: inputs, races, states and security. Each finding names where it breaks and how to see it.
- **Twin**: start an Opus helper and a Sol helper in parallel on the same brief. Each answers before seeing the other's work. A lead's answer or a scout's fact check cannot fill either seat. Give both proposals to each vendor for a separate critique. Ask what it would adopt, reject or change and what evidence decides the disagreement. Compare the two proposals and the two critiques before recommending an answer. Keep a reference to each output in the decision record.
- **Runner**: it writes or runs: an arena arm, an interrogate adversary, a shipping verifier. It works only inside its own worktree and never commits or pushes.

For a read-only consultation, check the four output references with `alegrestack twins --opus-proposal "<opus proposal ref>" --sol-proposal "<sol proposal ref>" --opus-critique "<opus critique ref>" --sol-critique "<sol critique ref>"`. On a gated ticket, pass the same flags to `alegrestack stage <ticket> twinned`. If a required vendor is unavailable, report the missing seat. A single-vendor consultation stays incomplete as a twin comparison.

## Route 1: a child session, where the host offers one

T3 Code can start a child on another provider (`delegate_task`). Prefer it: the child has the project's tools, Jorge can open its thread, and its result arrives on its own.

- Codex for a Claude lead: provider `codex`, the current Sol model (`gpt-6.2-sol` on 2026-12-06), `reasoningEffort` `high`. Claude for a Codex lead: provider `claudeAgent`, the current Opus model, `effort` `high`. The host's capability list names the current models. One step higher where `$ALEGRESTACK/skills/alegre-review/SKILL.md` asks for it; the top levels only when Jorge asks.
- The task starts with the worker.md line (`$ALEGRESTACK/START.md`, Subagents) and states the mode. Review, consult, challenge and twin add: "Read only. Do not change any file, ticket, thread or PR."
- A runner gets `isolation: "worktree"`. The others share the checkout.
- Use a native pinned read-only role for the lead’s vendor. If the role is unavailable in Codex, use a fresh read-only scout with fork_turns set to none and Sol selected explicitly. Use T3 for the other vendor and set target.model. Start both, keep working, and read each result when it arrives. Do not poll it. A recheck is a new child with the findings and the new diff, never a message into the old one.
- If the child cannot start, name the missing vendor. Follow the host’s routing rules. Use a labeled same-vendor fallback for a single reader only where the host permits it.

## Route 2: the other program's CLI

Only on a host with no child route. In T3 Code, never: when a child cannot start, follow `$ALEGRESTACK/skills/next/references/t3.md`, "The other vendor". Three Claude leads in T3 used `codex exec` in one week of 2026-12, and their readers' work was invisible to Jorge.


- Find it. Codex: `codex` on the `PATH`, else `/Applications/ChatGPT.app/Contents/Resources/codex-cli/CodexCLI.app/Contents/MacOS/codex`. Claude: `claude` on the `PATH`.
- Run it from the repository root, with stdin closed (`< /dev/null`), in the background with a timeout (a call takes 2 to 10 minutes), output to a scratchpad file.
- Start every prompt with the worker.md line, then this guard: "Do not change any file. Do not read or run anything under ~/.claude, ~/.codex, ~/.agents or .claude/skills. Those folders hold agent instructions, not the code under review." A runner drops the guard's first sentence.
- Inside a review, the prompt is the brief of `$ALEGRESTACK/skills/alegre-review/SKILL.md` and the diff and spec files it names. The CLI is only the route.

A Claude session asks Codex:

- Every read-only mode: `codex exec -m gpt-6.2-sol "<guard, then the brief>" -C "$(git rev-parse --show-toplevel)" -s read-only -c 'model_reasoning_effort="high"' < /dev/null > out.md`. For a review, write the diff to a scratchpad file first (`$ALEGRESTACK/skills/alegre-review/references/brief.md`, "Gather first") and name it in the brief; `codex review` takes no instructions together with `--base`.
- Runner: `codex exec -m gpt-6.2-sol "<guard without its first sentence, then the task>" -C <worktree> -s workspace-write -c 'model_reasoning_effort="high"' < /dev/null > out.md`
- Follow-up: `codex exec resume <session-id> "<follow-up>" -c 'sandbox_mode="read-only"' < /dev/null >> out.md`. The session id is in the first call's output.

A Codex session asks Claude. Claude has no review command: for a review, write the diff to a scratchpad file first (`$ALEGRESTACK/skills/alegre-review/references/brief.md`, "Gather first") and name that file in the prompt.

- Read-only modes, from the repository root: `id=$(uuidgen)`, then `claude -p --model opus "<worker.md line, guard, then the brief>" --tools Read Grep Glob --strict-mcp-config --setting-sources project --add-dir <scratchpad folder> "$ALEGRESTACK" --effort high --session-id "$id" < /dev/null > out.md`. These flags leave it only the tools that read, no MCP servers and no user allow list; `--add-dir` lets it read the diff, the spec and `worker.md`.
- Runner, from the worktree: `claude -p "<the same>" --strict-mcp-config --setting-sources project --permission-mode acceptEdits --allowedTools "<each command it must run, such as Bash(npm test *)>" --effort high < /dev/null > out.md`
- Follow-up: `claude -p --resume "$id" "<follow-up>" --tools Read Grep Glob --strict-mcp-config --setting-sources project < /dev/null >> out.md`

## When neither route works for a single reader

Start a fresh `alegre-reviewer` (or the agent type the mode needs) with the same brief. Label its result "same vendor" in every record and reply that names the reader.

## Report what it said

Report its findings verified and in your words. Say which ones you checked in the code, which ones you think are wrong and why, and which reader produced them: the other vendor's model, or a same-vendor fallback. For twins, say what each one caught that the other missed.

Ported from Jorge's private `codex` skill, with the Codex-led direction, the child-session route and twins added.
