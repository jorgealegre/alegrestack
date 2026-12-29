# AlegreStack project settings

Onboarding fills this file from the repository and the owner's answers. Keep it in the consuming repository alongside AGENTS.md. Replace the prompts below with confirmed values, including “none” where applicable. Link to existing commands and runbooks.

## Work intake
Which Git roots does this file cover? Where does an agent get its next task? For Linear, record the intended workspace, team, project or routing rule, and what the workflow states mean here. For another tracker or no tracker, describe the actual queue or how to take the user's brief and record progress.

## Run and verify
Give the working directory, setup, start, build, test and direct verification commands. Name supported surfaces, safe fixtures, app identifiers, capture targets and where evidence belongs. Reference any project-specific checks or platform skills. Where applicable, include simulator/device selection, supported SDK and build task, motion regions and tolerances, and the test-data export commands and schema used for sync comparison.

## Baseline
One line per item, in these words. The value is the command or file that proves it, in backticks, or missing with its ticket, or "not needed:" with the reason (alegre-onboard, "The baseline"). The first-prompt hook reads these lines and puts the gaps ahead of other work.

- Tests on every change: missing
- Linter: missing
- Comment check: missing
- Picture tests: missing
- Real-use check: missing
- Plan gate: missing

## Delivery and decisions
Name the source folders and files the stage gate holds until a ticket has recorded its stages, as one line that opens with `**Gate paths:**` and gives each path in backticks (never docs, plans or tests). Record direct push or PR, CI checks, parallel work rules, merge authority, intended delivery target, release triggers and decisions requiring a person. Link the controlling policy. The shared review workflow lives in AlegreStack.

## Local integrations
Record enabled tools, their purpose, configuration locations, and any verified limits. For physical iPhone use, name the approved test app and where the local adapter settings come from. For isolated worktrees or optional review artifacts, give the branch convention, workflow, artifact name and evidence destination. Keep credentials, private device identifiers and personal account details outside this file.
