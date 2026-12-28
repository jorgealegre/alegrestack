#!/bin/sh
# Exercise the exact committed revision, including detached checkout and PR merge refs.
set -eu
root=$(git rev-parse --show-toplevel)
scratch=$(mktemp -d)
trap 'rm -rf "$scratch"' EXIT
# Install links user-level agents: keep them in the scratch home, and Git's own settings as they are.
export GIT_CONFIG_GLOBAL="${GIT_CONFIG_GLOBAL:-$HOME/.gitconfig}"
export HOME="$scratch/home"
export XDG_CONFIG_HOME="$scratch/config"
# Git's background maintenance repacks a scratch repository while the next step clones it.
# Propagate's temporary worktree initializes the pin from the scratch master, a local path.
export GIT_CONFIG_COUNT=3 GIT_CONFIG_KEY_0=maintenance.auto GIT_CONFIG_VALUE_0=false \
    GIT_CONFIG_KEY_1=gc.auto GIT_CONFIG_VALUE_1=0 GIT_CONFIG_KEY_2=protocol.file.allow GIT_CONFIG_VALUE_2=always
export ALEGRESTACK_CODEX="$scratch/no-codex"
unset CODEX_HOME
git init -q --bare --initial-branch=main "$scratch/master"
git -C "$root" push -q "$scratch/master" HEAD:refs/heads/main
git init -q --initial-branch=main "$scratch/project"
cd "$scratch/project"
printf 'Project rules\n' > AGENTS.md
git add AGENTS.md
git -c user.name=Check -c user.email=check@localhost commit -q -m Start
"$root/bin/alegrestack" install . --url "$scratch/master"
test -f ALEGRESTACK.md
# Install keeps the project's rules and adds one block pointing at START.md.
test "$(head -n 1 AGENTS.md)" = 'Project rules'
test "$(grep -c -x -e '<!-- alegrestack:start -->' -e '<!-- alegrestack:end -->' AGENTS.md)" = 2
grep -q '\.alegrestack/START\.md' AGENTS.md
# Install links each helper definition from the clone that ran it into the user's agent folders.
linked_to_root() {
    for definition in "$root"/agents/claude/*.md "$root"/agents/codex/*.toml; do
        case "$definition" in
            */claude/*) folder=$HOME/.claude/agents ;;
            *) folder=$HOME/.codex/agents ;;
        esac
        test "$(readlink "$folder/$(basename "$definition")")" = "$definition"
    done
}
linked_to_root
printf "Work intake: no tracker\n" > ALEGRESTACK.md
git add ALEGRESTACK.md AGENTS.md .gitmodules .alegrestack .agents .claude
git -c user.name=Check -c user.email=check@localhost commit -qm Enroll
git -c protocol.file.allow=always clone -q --recurse-submodules . "$scratch/restored"
cd "$scratch/restored"
# A project's submodule never takes the links from the master clone that made them.
.alegrestack/bin/alegrestack sync . > "$scratch/sync.out"
linked_to_root
grep -q 'the master clone links them' "$scratch/sync.out"
.alegrestack/bin/alegrestack agents install
linked_to_root
test "$(cat ALEGRESTACK.md)" = "Work intake: no tracker"
# A refresh rewrites the block in place instead of adding a second one.
"$root/bin/alegrestack" sync .
test "$(grep -c -x -e '<!-- alegrestack:start -->' AGENTS.md)" = 1
test "$(head -n 1 AGENTS.md)" = 'Project rules'
test -f .agents/skills/next/SKILL.md
test ! -e .agents/skills/alegre-next
for entry in .alegrestack/skills/*/SKILL.md; do
    skill=$(basename "$(dirname "$entry")")
    for directory in .agents .claude; do
        test "$directory/skills/$skill/SKILL.md" -ef "$entry"
    done
done
python3 .alegrestack/checks/workflow.py
test -z "$(git status --porcelain)"

# Upgrade an enrolled project with the legacy name, a shared skills directory and a local next.
# Build the older release here: this revision with next under its legacy name alegre-next.
# The current tree then lands on top of it, so the upgrade advances from the pin.
git clone -q "$root" "$scratch/old-installer"
git -C "$scratch/old-installer" checkout -q --detach "$(git -C "$root" rev-parse HEAD)"
git -C "$scratch/old-installer" mv skills/next skills/alegre-next
sed -i.bak 's/^name: next$/name: alegre-next/' "$scratch/old-installer/skills/alegre-next/SKILL.md"
rm "$scratch/old-installer/skills/alegre-next/SKILL.md.bak"
git -C "$scratch/old-installer" add -A skills
git -C "$scratch/old-installer" -c user.name=Check -c user.email=check@localhost commit -qm 'Legacy skill name'
legacy=$(git -C "$scratch/old-installer" rev-parse HEAD)
current=$(git -C "$scratch/old-installer" -c user.name=Check -c user.email=check@localhost \
    commit-tree -p "$legacy" -m 'Current release' "$(git -C "$root" rev-parse 'HEAD^{tree}')")
git init -q --bare --initial-branch=main "$scratch/versions"
git -C "$scratch/old-installer" push -q "$scratch/versions" "$legacy:refs/heads/main"
git -C "$scratch/old-installer" remote set-url origin "$scratch/versions"
git init -q --initial-branch=main "$scratch/upgrade"
cd "$scratch/upgrade"
mkdir -p .agents/skills/next/scripts .claude
ln -s ../.agents/skills .claude/skills
printf '%s\n' 'local helper' > .agents/skills/next/scripts/helper
git add .agents .claude
git -c user.name=Check -c user.email=check@localhost commit -qm 'Existing project'
"$scratch/old-installer/bin/alegrestack" install .
git add .agents .gitmodules .alegrestack
git -c user.name=Check -c user.email=check@localhost commit -qm 'Pin the legacy skill'
old=$(git -C .alegrestack rev-parse HEAD)
test "$old" = "$legacy"
git -C "$scratch/old-installer" push -q "$scratch/versions" "$current:refs/heads/main"
cd "$scratch/upgrade"
if "$root/bin/alegrestack" sync .; then
    echo "sync replaced a local next" >&2
    exit 1
fi
test "$(git -C .alegrestack rev-parse HEAD)" = "$old"
test -f .agents/skills/alegre-next/SKILL.md
test "$(cat .agents/skills/next/scripts/helper)" = 'local helper'
# Model the onboarding agent relocating the still-used project helper.
mkdir -p tools
git mv .agents/skills/next/scripts/helper tools/helper
[ ! -d .agents/skills/next/scripts ] || rmdir .agents/skills/next/scripts
[ ! -d .agents/skills/next ] || rmdir .agents/skills/next
printf 'Tracker: none\n' > ALEGRESTACK.md
"$root/bin/alegrestack" sync .
test -f .claude/skills/next/SKILL.md
test ! -e .agents/skills/alegre-next
test ! -L .agents/skills/alegre-next
test "$(cat ALEGRESTACK.md)" = 'Tracker: none'
test "$(cat tools/helper)" = 'local helper'

# Run portable entry points inside an actual enrolled checkout.
python3 .alegrestack/skills/alegre-onboard/scripts/inventory.py . >/dev/null
python3 .alegrestack/skills/alegre-onboard/scripts/doctor.py . >/dev/null
for tool in .alegrestack/skills/alegre-verify/scripts/capture.py .alegrestack/skills/alegre-verify/scripts/android-drive.py; do
    python3 "$tool" --help >/dev/null
done
worktree=.alegrestack/skills/alegre-deliver/scripts/worktree.sh
"$worktree" new "$scratch/worktree" test-branch HEAD
"$worktree" list
"$worktree" remove "$scratch/worktree"

# Propagate: a new stack commit reaches an enrolled project's pin and its origin, from a master clone.
grep -q -x -F -e "$(cd -P "$scratch/project" && pwd -P)" "$XDG_CONFIG_HOME/alegrestack/projects"
git clone -q "$scratch/master" "$scratch/stack"
git init -q --bare --initial-branch=main "$scratch/shop.git"
git clone -q "$scratch/shop.git" "$scratch/shop" 2>/dev/null
cd "$scratch/shop"
printf 'Shop rules\n' > AGENTS.md
# The shop keeps its skills in skills/, which .agents/skills links to.
mkdir -p skills .agents
ln -s ../skills .agents/skills
git add AGENTS.md .agents
git -c user.name=Check -c user.email=check@localhost commit -q -m Start
"$scratch/stack/bin/alegrestack" install . --url "$scratch/master" > /dev/null
printf 'Tracker: none\n' > ALEGRESTACK.md
git add -A
git -c user.name=Check -c user.email=check@localhost commit -q -m Enroll
git push -q origin main
test -L skills/next
# The stack change adds a skill, so the move has a new link to commit.
git clone -q "$scratch/master" "$scratch/author"
mkdir "$scratch/author/skills/propagated"
printf -- '---\nname: propagated\ndescription: Added upstream.\n---\n' > "$scratch/author/skills/propagated/SKILL.md"
git -C "$scratch/author" add skills/propagated
git -C "$scratch/author" -c user.name=Check -c user.email=check@localhost commit -q -m 'A stack change'
git -C "$scratch/author" push -q origin main
new=$(git -C "$scratch/author" rev-parse HEAD)
printf 'unrelated work\n' > notes.txt
printf 'staged work\n' > staged.txt
git add staged.txt
# No project named: propagate reaches the shop through the registry (the other enrolled
# checkouts here have no origin to push to, so they are skipped).
GIT_AUTHOR_NAME=Check GIT_AUTHOR_EMAIL=check@localhost GIT_COMMITTER_NAME=Check GIT_COMMITTER_EMAIL=check@localhost \
    "$scratch/stack/bin/alegrestack" propagate > "$scratch/propagate.out" || true
grep -q "^$(cd -P "$scratch/shop" && pwd -P): moved .* and pushed\.$" "$scratch/propagate.out"
test "$(git -C "$scratch/stack" rev-parse HEAD)" = "$new"
test "$(git -C "$scratch/shop.git" rev-parse main:.alegrestack)" = "$new"
test "$(git -C "$scratch/shop" log -1 --format=%s)" = "Move AlegreStack to $(printf %.7s "$new")"
test "$(git -C "$scratch/shop.git" cat-file -p main:skills/propagated)" = ../.alegrestack/skills/propagated
git -C "$scratch/shop.git" cat-file -e main:.claude/skills/propagated
# The user's checkout caught up by a fast-forward, with the pin's checkout.
test "$(git -C "$scratch/shop" rev-parse HEAD)" = "$(git -C "$scratch/shop.git" rev-parse main)"
test "$(git -C "$scratch/shop/.alegrestack" rev-parse HEAD)" = "$new"
# The move ran in a temporary worktree: none is left, and sync registered the main checkout only.
test "$(git -C "$scratch/shop" worktree list --porcelain | grep -c '^worktree ')" = 1
if grep -q 'alegrestack-move-' "$XDG_CONFIG_HOME/alegrestack/projects"; then
    echo "propagate registered its temporary worktree" >&2
    exit 1
fi
# Someone's staged work stays theirs: out of the pushed commit, and still staged.
if git -C "$scratch/shop.git" cat-file -e main:staged.txt 2>/dev/null; then
    echo "propagate pushed staged work" >&2
    exit 1
fi
test "$(git -C "$scratch/shop" status --porcelain)" = "A  staged.txt
?? notes.txt"
# A stale helper link is refreshed by propagate itself, with no project to sync.
ln -sf /old/clone/agents/claude/alegre-worker.md "$HOME/.claude/agents/alegre-worker.md"
"$scratch/stack/bin/alegrestack" propagate "$scratch/shop" | grep -q "shop: current\.$"
test "$(readlink "$HOME/.claude/agents/alegre-worker.md")" = "$(cd -P "$scratch/stack" && pwd -P)/agents/claude/alegre-worker.md"
git reset -q -- staged.txt
rm staged.txt notes.txt

# The race fixtures' hooks live in a scratch folder named for this repository alone, so a global
# core.hooksPath is never written or deleted.
hooks=$scratch/shop-hooks
mkdir "$hooks"
git config core.hooksPath "$hooks"
git -C "$scratch/author" -c user.name=Check -c user.email=check@localhost commit -q --allow-empty -m 'Raced'
git -C "$scratch/author" push -q origin main
raced=$(git -C "$scratch/author" rev-parse HEAD)
published=$(git -C "$scratch/shop.git" rev-parse main)
# A session commits on main in the user's checkout while propagate runs: that unpushed commit
# never reaches the remote, and the checkout is left as it is.
printf '#!/bin/sh\n[ -n "${RACED:-}" ] || { unset GIT_DIR GIT_INDEX_FILE GIT_WORK_TREE GIT_PREFIX; RACED=1 git -C "%s" commit -q --allow-empty -m "Concurrent work"; }\n' \
    "$scratch/shop" > "$hooks/post-commit"
chmod +x "$hooks/post-commit"
GIT_AUTHOR_NAME=Check GIT_AUTHOR_EMAIL=check@localhost GIT_COMMITTER_NAME=Check GIT_COMMITTER_EMAIL=check@localhost \
    "$scratch/stack/bin/alegrestack" propagate "$scratch/shop" > "$scratch/propagate.out"
grep -q 'shop: moved .* and pushed; the local checkout was left as it is (main has commits origin/main lacks)' \
    "$scratch/propagate.out"
test "$(git -C "$scratch/shop.git" rev-parse main:.alegrestack)" = "$raced"
test "$(git -C "$scratch/shop.git" rev-parse main^)" = "$published"
if git -C "$scratch/shop.git" log --format=%s main | grep -q 'Concurrent work'; then
    echo "propagate pushed a concurrent commit" >&2
    exit 1
fi
test "$(git log -1 --format=%s)" = 'Concurrent work'
rm "$hooks/post-commit"
git reset -q --hard origin/main
git submodule update -q

# A dirty checkout still gets the pin pushed, and is left as it is.
git -C "$scratch/author" -c user.name=Check -c user.email=check@localhost commit -q --allow-empty -m 'Dirty'
git -C "$scratch/author" push -q origin main
dirty=$(git -C "$scratch/author" rev-parse HEAD)
printf 'stray\n' > .alegrestack/stray.txt
local_head=$(git rev-parse HEAD)
GIT_AUTHOR_NAME=Check GIT_AUTHOR_EMAIL=check@localhost GIT_COMMITTER_NAME=Check GIT_COMMITTER_EMAIL=check@localhost \
    "$scratch/stack/bin/alegrestack" propagate "$scratch/shop" > "$scratch/propagate.out"
grep -q 'shop: moved .* and pushed; the local checkout was left as it is (local changes in \.alegrestack)' \
    "$scratch/propagate.out"
test "$(git -C "$scratch/shop.git" rev-parse main:.alegrestack)" = "$dirty"
test "$(git rev-parse HEAD)" = "$local_head"
test "$(cat .alegrestack/stray.txt)" = stray
rm .alegrestack/stray.txt
# Once clean, the next run finds the project current and fast-forwards the checkout.
"$scratch/stack/bin/alegrestack" propagate "$scratch/shop" > "$scratch/propagate.out"
grep -q 'shop: current\.$' "$scratch/propagate.out"
test "$(git rev-parse HEAD)" = "$(git -C "$scratch/shop.git" rev-parse main)"
test "$(git -C .alegrestack rev-parse HEAD)" = "$dirty"

# A move whose push is refused (origin's main moved under it) fails, changes nothing in the
# user's checkout, untracked files anywhere included, and leaves no temporary worktree.
git -C "$scratch/author" -c user.name=Check -c user.email=check@localhost commit -q --allow-empty -m 'Refused'
git -C "$scratch/author" push -q origin main
refused=$(git -C "$scratch/author" rev-parse HEAD)
git clone -q "$scratch/shop.git" "$scratch/elsewhere"
mkdir "$scratch/no-hooks"
git -C "$scratch/elsewhere" config core.hooksPath "$scratch/no-hooks"
printf '#!/bin/sh\n[ -n "${RACED:-}" ] || { unset GIT_DIR GIT_INDEX_FILE GIT_WORK_TREE GIT_PREFIX; RACED=1 git -C "%s" commit -q --allow-empty -m "Elsewhere" && git -C "%s" push -q origin main; }\n' \
    "$scratch/elsewhere" "$scratch/elsewhere" > "$hooks/post-commit"
chmod +x "$hooks/post-commit"
mkdir -p deep/er
printf 'mine\n' > deep/er/untracked.txt
printf 'stray\n' > .claude/skills/stray.md
local_head=$(git rev-parse HEAD)
if GIT_AUTHOR_NAME=Check GIT_AUTHOR_EMAIL=check@localhost GIT_COMMITTER_NAME=Check GIT_COMMITTER_EMAIL=check@localhost \
    "$scratch/stack/bin/alegrestack" propagate "$scratch/shop" > "$scratch/propagate.out"; then
    echo "propagate passed when its push was refused" >&2
    exit 1
fi
grep -q 'shop: skipped, the push of the pointer commit was refused' "$scratch/propagate.out"
test "$(git -C "$scratch/shop.git" log -1 --format=%s main)" = Elsewhere
test "$(git -C "$scratch/shop.git" rev-parse main:.alegrestack)" = "$dirty"
test "$(git rev-parse HEAD)" = "$local_head"
test "$(cat deep/er/untracked.txt)" = mine
test "$(cat .claude/skills/stray.md)" = stray
test "$(git -C "$scratch/shop" worktree list --porcelain | grep -c '^worktree ')" = 1
rm "$hooks/post-commit"
GIT_AUTHOR_NAME=Check GIT_AUTHOR_EMAIL=check@localhost GIT_COMMITTER_NAME=Check GIT_COMMITTER_EMAIL=check@localhost \
    "$scratch/stack/bin/alegrestack" propagate "$scratch/shop" > "$scratch/propagate.out"
test "$(git -C "$scratch/shop.git" rev-parse main:.alegrestack)" = "$refused"
test "$(git -C "$scratch/shop.git" rev-parse main^)" = "$(git -C "$scratch/elsewhere" rev-parse HEAD)"
test "$(cat deep/er/untracked.txt)" = mine
rm -r deep .claude/skills/stray.md

# A master clone off main moves no project and refreshes nothing.
git -C "$scratch/author" -c user.name=Check -c user.email=check@localhost commit -q --allow-empty -m 'Off main'
git -C "$scratch/author" push -q origin main
git -C "$scratch/stack" checkout -q -b local-work
ln -sf /old/clone/agents/claude/alegre-worker.md "$HOME/.claude/agents/alegre-worker.md"
if "$scratch/stack/bin/alegrestack" propagate "$scratch/shop" > "$scratch/propagate.out"; then
    echo "propagate passed from a master clone off main" >&2
    exit 1
fi
grep -q 'No project moved and the user-level hooks and links were not refreshed' "$scratch/propagate.out"
test "$(readlink "$HOME/.claude/agents/alegre-worker.md")" = /old/clone/agents/claude/alegre-worker.md
test "$(git -C "$scratch/shop.git" rev-parse main:.alegrestack)" = "$refused"
git -C "$scratch/stack" checkout -q main
GIT_AUTHOR_NAME=Check GIT_AUTHOR_EMAIL=check@localhost GIT_COMMITTER_NAME=Check GIT_COMMITTER_EMAIL=check@localhost \
    "$scratch/stack/bin/alegrestack" propagate "$scratch/shop" > "$scratch/propagate.out"
test "$(git -C "$scratch/shop.git" rev-parse main:.alegrestack)" = "$(git -C "$scratch/author" rev-parse HEAD)"

# A hooks install that fails fails propagate, though every project is current.
cp "$HOME/.claude/settings.json" "$scratch/settings.json"
printf '{broken' > "$HOME/.claude/settings.json"
if "$scratch/stack/bin/alegrestack" propagate "$scratch/shop" > "$scratch/propagate.out"; then
    echo "propagate passed with a failed hooks install" >&2
    exit 1
fi
grep -q 'shop: current' "$scratch/propagate.out"
grep -q 'hooks install failed' "$scratch/propagate.out"
cp "$scratch/settings.json" "$HOME/.claude/settings.json"
# With nothing registered and nothing named, propagate says how to register and fails.
if XDG_CONFIG_HOME="$scratch/no-config" "$scratch/stack/bin/alegrestack" propagate > "$scratch/propagate.out"; then
    echo "propagate passed with no projects" >&2
    exit 1
fi
grep -q 'alegrestack sync' "$scratch/propagate.out"
# A pin from a history origin/main no longer has (the stack was republished) still syncs.
git -C "$scratch/author" checkout -q --orphan republished
git -C "$scratch/author" -c user.name=Check -c user.email=check@localhost commit -q -m 'Republish the stack'
git -C "$scratch/author" push -q --force origin HEAD:main
# A shallow submodule cannot prove that, so it is refused.
shallow=$(git -C "$scratch/shop/.alegrestack" rev-parse --absolute-git-dir)/shallow
git -C "$scratch/shop/.alegrestack" rev-parse HEAD > "$shallow"
if "$root/bin/alegrestack" sync "$scratch/shop" > "$scratch/sync.out" 2>&1; then
    echo "sync moved a shallow pin across histories" >&2
    exit 1
fi
grep -q 'must advance from the pinned revision' "$scratch/sync.out"
rm "$shallow"
if "$root/bin/alegrestack" sync "$scratch/shop" > "$scratch/sync.out" 2>&1; then :; else
    cat "$scratch/sync.out" >&2
    exit 1
fi
grep -q 'from a history origin/main no longer has' "$scratch/sync.out"
test "$(git -C "$scratch/shop/.alegrestack" rev-parse HEAD)" = "$(git -C "$scratch/author" rev-parse HEAD)"
