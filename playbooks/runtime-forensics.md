# runtime-forensics

Use when: a live process misbehaves (a spinning CPU, a leak, a visual glitch) and you must diagnose it. The deliverable is a cited diagnosis, not a fix.

You own the diagnosis. Instrument the live process. Do not theorize from source. Copy these steps into your task list.

1. Capture the live signal on the matching surface: a CPU profile for a spinning process, a heap snapshot for a leak, a trace for a visual glitch. Instrument the relevant process or request, and capture a bounded sample. Use a real artifact, not a guess.
2. Reduce the artifact to the smoking gun: the function on the hot path, the retainer chain from the leaked object to a GC root, the loop firing without input. Parse large artifacts in a subagent (`$ALEGRESTACK/principles/guard-the-context-window.md`), and keep the reduced finding in the main thread. Start each subagent as the agent type for its job (`$ALEGRESTACK/START.md`, Subagents).
3. Prove the mechanism before you believe it. Inject instrumentation into the running process (for a browser, through the DevTools protocol), or hotfix the live code without reloading, to confirm the hypothesis cheaply.
4. Map the finding back to source: file, symbol, and the line that allocates or schedules.
5. Keep the throughput checkpoint to one line: `throughput checkpoint: n/a, read-only forensics`.

**Reply:** the signal captured, the reduced finding, how you proved the mechanism, the source location, and the artifact paths. No fix unless asked. Hand back to `$ALEGRESTACK/playbooks/bug-fix.md` or `$ALEGRESTACK/playbooks/perf-issue.md` once the cause is known.

Adapted from PStack (Lauren Tan, MIT): skills/poteto-mode/playbooks/runtime-forensics.md. See LICENSES/pstack.txt.
