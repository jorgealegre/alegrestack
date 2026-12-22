# Keep a local design history

Use a separate evidence directory for each project and capture context. Choose a private local location outside the project, Git checkouts, and synced folders. Use approved screenshots with fictional fixtures. Check the full frame and embedded metadata before saving it. Review pages embed the original PNGs.

Run the commands from the `design-direction` skill folder. Set `project` to the project directory and `evidence` to the directory for the capture context. Use the same evidence directory from linked Git worktrees.

```sh
project="$HOME/Developer/example-project"
history_root=$(python3 scripts/studio.py "$project" --surface main | python3 -c 'import json,sys; print(json.load(sys.stdin)["history_root"])') || exit 1
evidence="${history_root:?}/order-results-closed"
python3 scripts/history.py --project "$project" --evidence "$evidence" status
```

Use still, non-interlaced RGB or grayscale PNGs (8 or 16 bits per channel), up to 20 megapixels and 32 MiB. Review the actual decoded image. The tool compares the archived screenshot and review with their recorded digests at acceptance and baseline reuse to catch accidental replacement. Keep the whole folder intact. These are local files, not a tamper-proof audit log.

Prepare a local JSON file for each capture. Describe the actual starting state, fixture, and capture conditions. Include details such as browser controls or pixel density in the viewport or pose when they affect the result. Record the revision you actually captured.

```json
{
  "flow": "Find an order",
  "state": "Search results",
  "fixture": "fictional-orders-v1",
  "platform": "Safari on iPhone Duo",
  "viewport": "390 × 844 CSS px, browser controls visible",
  "pose": "closed portrait",
  "theme": "light",
  "text_scale": "default",
  "source_revision": "a1b2c3d"
}
```

Record the first observed capture. Choose a new ID with lowercase letters, digits, or hyphens. The first capture becomes the initial baseline.

```sh
python3 scripts/history.py --project "$project" --evidence "$evidence" \
  start first before.png --metadata before.json
```

Compare a candidate against the current baseline. Keep the same context fields and PNG pixel dimensions. Update `source_revision` for the candidate. Start a separate evidence directory when the context changes. Use a still PNG up to 32 MiB and 20 million pixels.

```sh
python3 scripts/history.py --project "$project" --evidence "$evidence" \
  compare tighter-results after.png --metadata after.json \
  --task 'Which view helps you find the right order?'
```

Open the printed `review.html` path locally. A shows the baseline and B shows the candidate. Save the reviewer's reason after they decide.

```sh
python3 scripts/history.py --project "$project" --evidence "$evidence" \
  decide tighter-results accept --decided-by owner --source "Design log entry 12" --reason 'The reviewer found the order number without opening the row.'
```

Use `accept` only after an explicit decision. Identify the actual decision maker and a verifiable local reference. The CLI records attribution without authenticating it. Never invent a verdict or copy sensitive messages. Use one sibling directory per context under `history_root`. The root itself is a container. Use `reject` for a declined candidate or `revise` for a candidate that needs another pass. Both retain the current baseline. Leave a comparison pending while evidence or a decision is missing. If someone accepts a different candidate first, create a new comparison against the updated baseline before accepting the original candidate.

Run `status` to see the current baseline and each capture's outcome. Each ID has its own directory with `screenshot.png` and `capture.json`. Comparisons also have `review.html` and gain `decision.json` when you record an outcome. Keep those files together. Use a new ID for each attempt so the first capture, older reviews, and earlier decisions stay available. A hidden `.pending-*` directory left by an interrupted command is outside the recorded history.

Run the checks with `python3 scripts/test_history.py`. They use synthetic images and temporary project directories.
