# Git safety

These rules apply to **every mode that edits files**: `--migrate --guided`, `--migrate --auto` and `--migrate --live`. Read-only modes write only to `--out`.

`scripts/preflight <mode>` checks the first rules for you. It changes nothing.

## Before starting

1. **Check it is a git repository.** If not, stop and ask. Do not run `git init` yourself.
2. **Check the working tree is clean** (`git status --porcelain` prints nothing). If it is not, stop and ask the user what to do.
   - Never stash, reset, checkout over, or discard the user's changes.
3. **Create the audit branch** from the current HEAD: `encryption-audit/<YYYYMMDD>-<mode>`, for example `encryption-audit/20261203-auto`.
   - If that name exists, add a suffix (`-2`).
   - Never work on `main`, `master`, `trunk`, `develop`, `release/*`, or any branch the user says is protected. If HEAD is one of those, create the audit branch from it and switch to it before any edit.
   - If HEAD is detached, stop and ask.

## While working

4. **Small commits, one fix type each.** Example: one commit for "replace MD5 with SHA-256", another for "set TLS minimum to 1.2". Do not mix fix types.
5. **Clear messages that name the finding IDs.** Example:
   ```
   Replace MD5 with SHA-256 for file fingerprints

   Findings: F-0012, F-0013
   Playbook: references/migration/01-fix-weak-crypto.md
   ```
6. **Check the staged diff for secrets before every commit.** Run `python scripts/staged-secret-check` (it prints the kind and file, never the value). If it finds anything, **abort the commit**. Do not print the value in chat, reports or logs.
7. **Do not edit lockfiles by hand.** If a dependency must change, tell the user which package and version, and ask before running the package manager. Installs run third-party code.
8. Do not run package managers, build tools or test suites that download code without asking first.

## Things you must never do

- `git push`, with or without `--force`. The skill never pushes. It does not add remotes.
- `git rebase`, `git commit --amend`, `git reset --hard`, `git checkout -- <path>`, `git clean`, `git filter-branch`, or anything else that rewrites history or discards work.
- Delete branches.
- Change git config (including `user.name`, `user.email`, hooks paths or `core.*`).
- Bypass hooks: no `--no-verify`, no `--no-gpg-sign`. If a hook fails, show the output, fix the cause if it is in your change, and otherwise stop and ask.

## Audit output files

Reports map where keys live. That is useful to attackers.

- Write audit output to `--out` (default `.encryption-audit/`).
- **Ask before committing any report or findings file.** Explain why.
- Suggest adding the output folder to `.gitignore`. Add it only if the user agrees, and as its own small commit.

## At the end

List for the user:

1. The branch name and the commits (`git log --oneline <base>..HEAD`).
2. **How to review:** `git diff main...encryption-audit/<date>-<mode>` (use the real base branch name).
3. **How to undo:** switch back to the original branch, then delete the audit branch (`git switch <original>` then `git branch -D encryption-audit/<date>-<mode>`). Tell the user to run it themselves.
4. Anything not done and why (items left as human steps, tests that could not run, secrets found).

Confirm the original branch is unchanged and nothing was pushed.
