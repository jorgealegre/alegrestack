# Delivery helpers

## Worktrees

Use [worktree.sh](../scripts/worktree.sh) from the intended repository or submodule once its delivery rules allow a linked checkout. Inspect existing worktrees first. Fetch the project's authorized remote separately when the chosen base must be current.

```sh
"$worktree_helper" list
"$worktree_helper" new "$absolute_checkout_path" "$branch" "$chosen_base"
"$worktree_helper" new "$absolute_checkout_path" "$existing_local_branch"
"$worktree_helper" remove "$absolute_checkout_path"
```

Supply a base to create a new branch. Omit it to reattach an existing local branch. Run only the command that applies. Verify the branch and base in the new checkout and run any project-owned setup for dependencies or test isolation. Keep the branch, path, owner and last verified revision together in the handoff.

Before removal, run from a different checkout. Confirm the target belongs to this work, is idle, and any useful local work or ignored evidence is retained. Removal uses Git's normal clean-worktree check, leaves the branch in place, and does not touch other worktrees. If Git refuses a checkout with initialized submodules, follow the project's preservation and deinitialization procedure first. Use the project's own helpers for simulators, caches or local services. [Git worktree documentation](https://git-scm.com/docs/git-worktree)
