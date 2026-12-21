"""Verify that a fresh agent can follow the shared workflow from its entry points."""
import re
import sys
from pathlib import Path

root = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parents[1]
skills = root / "skills"
# Each edge expresses a handoff Jorge asked an agent to be able to make.
routes = {
    "next": ("alegre-linear", "alegre-build", "alegre-verify", "alegre-review", "alegre-deliver"),
    "alegre-build": ("alegre-verify",),
    "alegre-verify": ("alegre-phone",),
    "alegre-onboard": ("alegre-verify", "alegre-review", "alegre-deliver"),
}
errors = []
if (skills / "alegre-next").exists() or "name: next" not in (skills / "next/SKILL.md").read_text().split("---")[1].splitlines():
    errors.append("Expected a single shared next skill")

links = {}
for source in root.rglob("*.md"):
    if ".git" in source.relative_to(root).parts:
        continue
    body = source.read_text()
    targets = re.findall(r"\[[^\]]*\]\(([^ )]+)\)", body)
    targets.extend(re.findall(r"^\[[^\]]+\]:\s+(\S+)", body, re.MULTILINE))
    links[source] = set()
    for target in targets:
        path = target.split("#", 1)[0]
        if not path or "://" in path or path.startswith("mailto:"):
            continue
        destination = (source.parent / path).resolve()
        if not destination.is_file():
            errors.append(f"{source.relative_to(root)} links to missing {target}")
        links[source].add(destination)

for owner, targets in routes.items():
    folder = skills / owner
    entry = folder / "SKILL.md"
    if entry not in links:
        errors.append(f"Missing workflow step: {owner}")
        continue
    # A specialist may be reached through its parent's guide, e.g. devices -> phone.
    seen = set()
    pending = [entry]
    while pending:
        page = pending.pop()
        if page in seen:
            continue
        seen.add(page)
        pending.extend(p for p in links.get(page, ()) if folder in p.parents)
    destinations = set().union(*(links[p] for p in seen if p in links))
    for target in targets:
        if skills / target / "SKILL.md" not in destinations:
            errors.append(f"{owner} has no usable route to {target}")
# Every $ALEGRESTACK/<path> a stack file names must exist; <placeholders> and globs are skipped.
text_suffixes = {".md", ".py", ".sh", ".ts", ".json", ".txt", ""}
for source in root.rglob("*"):
    relative = source.relative_to(root)
    if not source.is_file() or ".git" in relative.parts or "node_modules" in relative.parts:
        continue
    if source.suffix not in text_suffixes:
        continue
    try:
        body = source.read_text()
    except UnicodeDecodeError:
        continue
    for cited in re.findall(r"\$ALEGRESTACK/([A-Za-z0-9_./<>*-]+)", body):
        cited = cited.rstrip(".,;:)")
        if "<" in cited or "*" in cited or not cited:
            continue
        if not (root / cited).exists():
            errors.append(f"{relative} names missing $ALEGRESTACK/{cited}")

# The crosswalk: each upstream item names the stack file that holds it and a phrase found there.
left_out = {"automate-me", "ketchup-video", "make-bot-ui", "poteto-help", "setup-pstack", "autopilot-full", "reframe"}
crosswalk = root / "docs/pstack-coverage.md"
pstack_items = 0
if not crosswalk.is_file():
    errors.append("Missing docs/pstack-coverage.md")
else:
    def flat(text):
        return " ".join(text.split())
    for number, line in enumerate(crosswalk.read_text().splitlines(), 1):
        if not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) != 4 or cells[0] in ("Source", "") or set(cells[0]) <= set("-: "):
            continue
        source_name, item, holder, phrase = cells
        item = item.strip("`")
        if source_name == "PStack":
            pstack_items += 1
        if holder.lower().startswith("left out:"):
            if item not in left_out:
                errors.append(f"pstack-coverage.md:{number} leaves out {item}, which the stack adopts")
            continue
        path = holder.strip("`")
        target = root / path
        if not target.is_file():
            errors.append(f"pstack-coverage.md:{number} cites missing {path}")
            continue
        quote = phrase.strip().strip('"').strip("\u201c\u201d")
        if not quote or flat(quote) not in flat(target.read_text()):
            errors.append(f"pstack-coverage.md:{number} phrase not in {path}: {quote[:60]}")
    if pstack_items != 86:
        errors.append(f"pstack-coverage.md maps {pstack_items} PStack items; expected 86")

if errors:
    sys.exit("\n".join(errors))
print("The shared workflow routes, $ALEGRESTACK paths, crosswalk phrases and local links resolve.")
