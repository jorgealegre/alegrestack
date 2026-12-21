#!/bin/sh
set -eu

usage() {
  echo "Usage: worktree.sh new ABSOLUTE_PATH BRANCH [BASE] | list | remove ABSOLUTE_PATH" >&2
  exit 2
}

fail() {
  echo "worktree.sh: $*" >&2
  exit 1
}

case ${1-} in
  new)
    [ "$#" -eq 3 ] || [ "$#" -eq 4 ] || usage
    path=$2
    branch=$3
    case "$path" in /*) ;; *) usage ;; esac
    case "$branch" in -*) fail "Invalid branch: $branch" ;; esac
    git check-ref-format "refs/heads/$branch" || fail "Invalid branch: $branch"
    if [ -e "$path" ] || [ -L "$path" ]; then
      fail "Destination already exists: $path"
    fi
    if [ "$#" -eq 4 ]; then
      base=$(git rev-parse --verify --end-of-options "$4^{commit}") ||
        fail "Base does not resolve to a commit: $4"
      git worktree add --no-track -b "$branch" -- "$path" "$base"
    else
      git show-ref --verify --quiet "refs/heads/$branch" ||
        fail "Local branch does not exist. Supply a base to create it: $branch"
      git worktree add -- "$path" "$branch"
    fi
    ;;
  list)
    [ "$#" -eq 1 ] || usage
    git worktree list
    ;;
  remove)
    [ "$#" -eq 2 ] || usage
    case "$2" in /*) ;; *) usage ;; esac
    [ -d "$2" ] || fail "Worktree directory is missing: $2"
    git worktree remove -- "$2"
    ;;
  *)
    usage
    ;;
esac
