# prove-it-works

Use when: after you complete a task, before you declare it done.

Verify every output against the real artifact, not a proxy, a self-report, or "it compiles". Run the feature, read the actual value, inspect the diff. Proxies (file mtimes, self-reports, cached output, "it compiles") do not count. When a check fails, suspect the observation method before the system.

Script the check when you can. A deterministic script that reruns the comparison beats a one-time look. Keep its output where the human can see it, and commit it only when the trail must be auditable later.

State which claims are measured, which are inferred, and which are unverified. Name any blocked check and the specific prerequisite. See `$ALEGRESTACK/skills/alegre-verify/SKILL.md`.

Adapted from PStack (Lauren Tan, MIT): skills/principle-prove-it-works. See LICENSES/pstack.txt.
