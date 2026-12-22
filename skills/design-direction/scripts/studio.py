#!/usr/bin/env python3
"""Find the design record for one authorized app without changing its checkout."""

import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

sys.dont_write_bytecode = True
from history import project_root

SOURCES = (
    'AGENTS.md', 'CLAUDE.md', 'ALEGRESTACK.md', 'DESIGN.md', 'PRODUCT.md',
    'DESIGN_SYSTEM.md', 'design-system.md', 'docs/design.md', 'docs/design',
    'docs/design-system.md', 'docs/brand.md', 'design', 'tokens', '.storybook',
    'README.md',
)

def publish(path, text):
    with TemporaryDirectory(dir=path.parent) as tmp:
        staged = Path(tmp) / 'new'
        staged.write_text(text, encoding='utf8')
        try:
            os.link(staged, path)
            return True
        except FileExistsError:
            if path.is_symlink() or not path.is_file():
                raise ValueError(f'Expected a regular file at {path}')
            return False


def inspect(project, surface, create):
    if not re.fullmatch('[a-z0-9][a-z0-9-]{0,63}', surface):
        raise ValueError('Use a stable lowercase surface name with digits or hyphens')
    project = project.resolve(strict=True)
    root = project_root(project)
    key = sha256(os.fsencode(root)).hexdigest()[:20]
    store = Path(os.environ.get('DESIGN_STUDIO_HOME', Path.home() / '.local' / 'share' / 'design-studio'))
    if not store.is_absolute() or any(os.path.lexists(parent / '.git') or parent.name == '.git'
                                      for parent in (store.resolve(), *store.resolve().parents)):
        raise ValueError('Set DESIGN_STUDIO_HOME to an absolute private directory outside Git')
    folder = store / key / surface
    if any(path.is_symlink() for path in (store, folder.parent, folder, folder / 'brief.md', folder / 'taste.md')):
        raise ValueError('Select a private local directory without redirected records')
    if any(folder.resolve().is_relative_to(p) for p in (root, project)):
        raise ValueError('The evidence directory must be outside the checkout')
    sources = [s for s in SOURCES if (project/s).exists() and (project/s).resolve().is_relative_to(project)]
    record = folder / 'brief.md'
    created = False
    if create:
        folder.mkdir(mode=0o700, parents=True, exist_ok=True)
        identity = folder / 'project.json'
        publish(identity, json.dumps(dict(project=str(root), surface=surface)))
        if json.loads(identity.read_text()) != dict(project=str(root), surface=surface):
            raise ValueError('Check the private project record before proceeding')
        created = publish(record, f"""# {surface} design brief

Private working record. Read current product decisions before using it.

## Product
- Who is here, what prompted this visit, and what must they leave with?
- What should feel unmistakable about this product?
- Which maintained files, components or canvas decide what is correct?

## Current journey
- Entry, meaningful choice, interruption, recovery and return
- Existing strength, most costly break, evidence and affected audience
- What must stay visible, stable or reversible?

## Decisions
Keep a few specific tradeoffs. Mark each observation, hypothesis or explicit owner decision.
Link the original evidence, the rejected alternative and the condition for revisiting it.
""")
        publish(folder / 'taste.md', """# Local design choices

Use approved local references or links to the maintained design log. Keep this an index if a log exists.
No choice is implied by an empty file. Skip general impressions without evidence.

For a consequential reaction record the date and task, compared frames or time, what worked,
what failed, suspected cause, tradeoff, how to disprove it and who chose.
Label each entry observed, hypothesis, accepted, rejected or superseded. Attach a source for
owner decisions. Retest with a different fixture before reusing the decision. Keep raw media local.
""")
    return dict(project=str(root), surface=surface, local_sources=sources, brief=str(record),
                taste=str(folder/'taste.md'),
                shared=str(Path(__file__).resolve().parents[1]/'references'/'shared.md'),
                state='created' if created else 'existing' if record.is_file() else 'uninitialized',
                history_root=str(folder/'history'))

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('project', type=Path)
    parser.add_argument('--surface', default='main')
    parser.add_argument('--init', action='store_true', help='Create a missing private brief once')
    args = parser.parse_args()
    try:
        os.umask(0o077)
        print(json.dumps(inspect(args.project, args.surface, args.init), ensure_ascii=False, indent=2))
    except (OSError, ValueError, RuntimeError) as e:
        parser.error(str(e))
