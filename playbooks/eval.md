# eval

Use when: you must compare variants of a skill, prompt, or workflow with candidates and a blind judge, such as when you change a skill.

You own the experiment design. Plan, blind, run, synthesize. Scale the design to the change: skip a full eval for a mechanical fix, and use only the controls that can change the decision. Copy these steps into your task list.

**Non-negotiables for blinding:**

- Use none of these words in any directory, file, or prompt the candidate sees: `eval`, `test`, `judge`, `experiment`, `rubric`, `score`, `compare`, `benchmark`, `candidate`, `arena`.
- The candidate prompt looks like an organic user request. State the goal, not the meta.
- Use no chain-eliciting cues. Do not ask the candidate to list which skills, principles, or files they applied. Ask for design notes generally, and grade chain-following from code shape, not self-report.
- Sanitize directory and slug names. Use project-shaped names a user might pick.
- Do not tell the candidate that other candidates exist.
- The judge can know it is judging but sees outputs by sanitized label only, never by model name.
- When you compare two variants, one judge scores both sets in a single pass on one scale, blind to which set each came from. For pairwise judging, swap the A and B order across two passes and count an order flip as a tie. Check whether the winners are simply longer.
- Give fresh readers identical inputs, access, and budget.

**Steps:**

1. **Frame and preregister.** Pick representative past tasks and a clean case. Before any run, freeze the variants, the tasks, the checks, the exclusion rule and the threshold that promotes a variant. Run the variant against an unchanged control arm on the same tasks and models. Add a task where the change should do nothing when it could over-trigger or bloat unrelated work. For a change with several parts, drop one part at a time so dead clauses do not ride along. Write deterministic checks first, and a rubric (3-6 concrete criteria) only for what a judge must score. Hold both back from candidates.
2. **Set up sanitized environments.** Make a per-candidate working directory with the variant in place. Plant any context an organic task would have: a project skeleton, the skills the candidate would naturally read.
3. **Author organic prompts.** Write what a user would type. Leak nothing about what is being measured. Run the control once first to rule out a task everyone passes or everyone fails.
4. **Spawn N parallel candidates**, on different models where the host offers them, per `$ALEGRESTACK/skills/arena/SKILL.md` (candidate phase). Each works in its own sanitized directory. Give the same prompt to each. Run at least two trials per task and model when chance could flip the verdict, and call a gap inside that spread inconclusive. An agent that only dispatches, polls, or packs results starts as an `alegre-verifier` (`$ALEGRESTACK/START.md`, Subagents).
5. **Grade with the deterministic checks first, then spawn one blinded judge** from the other vendor (`$ALEGRESTACK/skills/second-opinion/SKILL.md`), per `$ALEGRESTACK/skills/arena/SKILL.md` (judge phase). Skip the judge when the checks decide. The judge sees outputs by sanitized label and the rubric, never a model name. The same judge uses the same rubric on anonymized outputs.
6. **Verify the chain from transcripts, not self-report.** Read each candidate's local transcript for this workspace only. Do not glob across other projects' transcript folders. That crosses workspace boundaries and reads private chats from unrelated projects. Look at which files each candidate actually opened. Confirm the variant arm opened the variant and the control never read sibling variants, git history or other runs. When runs drop out, report totals over every assigned run first. Grade chain-following from the files it really read plus the shape of the code, never from the candidate's own claims.
7. **Read every candidate output yourself**, end to end. Where a judge ran, compare its verdict with yours: disagreement means a model is biased or the rubric is ambiguous. Check distinctive findings, misses, and false alarms against evidence, and check the result independently against the known outcome. When the output is prose or judgment, give Jorge blinded pairs of control and variant to read himself. Synthesize. Disclose the sample limits.

**Reply:** the variant under test, the checks and rubric, per-candidate notes, the judge's verdict (if one ran), blinded pairs where prose matters, your synthesis, and a recommendation: promote, trim or reject.

Adapted from PStack (Lauren Tan, MIT): skills/poteto-mode/playbooks/eval.md. See LICENSES/pstack.txt.
