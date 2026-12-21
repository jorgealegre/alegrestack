# trace-forensics

Use when: a capture already exists (a cpuprofile, a `.json.gz` trace, a heapsnapshot, a spindump) and you must diagnose from it.

You own the diagnosis from the artifact. This differs from `runtime-forensics`, which instruments the live process. Here the artifact is a fixed dataset. Read it. Do not re-run it. Keep the tooling generic: a DevTools or trace parser for cpuprofile and `.json.gz`, a text editor for a spindump, your heap tooling for a heapsnapshot. Preserve the artifact, the build or version, the clock, and the symbols. Copy these steps into your task list.

1. Identify the format and load it with the right tool. Parse large artifacts in a subagent (`$ALEGRESTACK/principles/guard-the-context-window.md`) and keep the reduced finding in the main thread. Start each subagent as the agent type for its job (`$ALEGRESTACK/START.md`, Subagents).
2. Transform the raw artifact into a form you can query. Dump the trace or heap snapshot into sqlite, one row per sample, frame, or node. Reach the queryable shape before you read.
3. Narrow to the cause. Query for the frames that hold the most time and walk the call tree to the hot path. Track work to its callers and its input. For a leak, follow the retainer chain from the leaked object to a GC root. For a spindump, find the thread stuck on-CPU or blocked and its wait reason.
4. Attribute to source. Map the hot frame to file, symbol, and line via the artifact's own symbols. A frame with no source mapping is not yet a diagnosis. Resolve the symbols, or say plainly that the artifact does not carry them. State what the trace alone cannot distinguish.
5. If you have a paired capture, diff the before and after artifacts to confirm. Otherwise, mark the finding as the strongest hypothesis the artifact supports, not a confirmed cause.
6. Hand back a cited diagnosis, with no fix unless asked. A request to explain a captured trace authorizes analysis only. Route to `$ALEGRESTACK/playbooks/bug-fix.md` or `$ALEGRESTACK/playbooks/perf-issue.md` once the cause is known. Keep the throughput checkpoint to one line: `throughput checkpoint: n/a, read-only forensics`.

**Reply:** the artifact and format, the reduced finding, the source location, the artifact paths, and whether a paired capture confirmed it.

Adapted from PStack (Lauren Tan, MIT): skills/poteto-mode/playbooks/trace-forensics.md. See LICENSES/pstack.txt.
