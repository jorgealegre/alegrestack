# build-the-lever

Use when: the work is not trivial (edits, migrations, analyses, checks), not only when it is bulk work.

When the work is not trivial, build the tool that does it or proves it (a codemod, script, generator, rerunnable check, or a skill your subagents follow) instead of doing it by hand. The tool is the artifact a reviewer can rerun. The bar is triviality, not repetition. Skip the tool only for a couple of obvious edits.

- Do the first unit by hand, then build the tool and prove it by rerunning it on that unit. Make it safe to rerun.
- A deterministic tool beats fan-out. When you do fan out, write the recipe, the verification contract, and the fences as one skill the delegates read and cannot edit.
- Applying this produces a file. No script, codemod, generator, or delegate skill in the diff means you did not apply it. Commit it when the work outlives the session.
- Build the smallest script that does or proves the job, never a framework.

Adapted from PStack (Lauren Tan, MIT): skills/principle-build-the-lever. See LICENSES/pstack.txt.
