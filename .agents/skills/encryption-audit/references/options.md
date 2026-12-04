# Options

Pass options as flags. With no options the skill runs `--scan --report`.

## Summary table

| Option | What it does | Edits source files? | Needs clean git tree? |
|---|---|---|---|
| `--scan` | Finds and classes every crypto use. | No | No |
| `--report` | Implications, exposure ranking, compliance mapping, migration plan. | No | No |
| `--test` | Proves what is really in use. | No (adds tests only together with `--migrate`) | Only with `--migrate` |
| `--migrate` (same as `--migrate --plan`) | Writes the migration plan and each change as a diff. | No | No |
| `--migrate --plan` | Same as above. | No | No |
| `--migrate --guided` | Applies each diff only after the user approves it. | Yes, on the audit branch | Yes |
| `--migrate --auto` | Applies code, config and test changes by itself. Live actions are written as human steps. | Yes, on the audit branch | Yes |
| `--migrate --live` (**experimental**) | Everything in `--auto`, plus live actions, each one confirmed (see [live-actions.md](live-actions.md)). Not yet tested against real systems. | Yes, plus live systems | Yes |
| `--audit` | Full crypto-misuse audit with a coverage ledger and independent verification (see [full-audit/README.md](full-audit/README.md)). | No | No |
| `--ci` | Non-interactive, read-only scan for pipelines (see [ci-mode.md](ci-mode.md)). | No | No |

Everything non-source (reports, findings) is written only to the output folder.

## Modifiers

| Modifier | Meaning | Default |
|---|---|---|
| `--path <dir>` | Limit the scope to one folder. Paths in the output stay relative to it. | the whole repo |
| `--out <dir>` | Where output goes. | `.encryption-audit/` |
| `--hosts <file>` | A text file of `host` or `host:port` lines. The only hosts live tests may touch. | none (live tests off) |
| `--since <git-ref>` | Scan only files changed since that ref. | all files |
| `--resume` | Continue a stopped run from `<out>/state.json` (see [large-repos.md](large-repos.md)). | off |
| `--baseline <file>` | Compare with an earlier `findings.json`. Each finding gets `status` new or existing. | none |
| `--fail-on <weak\|new-qv\|qv>` | The failure threshold for `--ci`. | `weak` |
| `--profile quick\|standard\|deep` | With `--audit`: how broad and repeated the hunt is. Never changes the evidence bar. | `standard` |
| `--budget <n>` | With `--audit`: maximum agent calls. | none |
| `--include-tests` | With `--ci`, also count findings in test code. | off |

The ignore file `.encryption-audit-ignore` is read automatically (see [ignore-file.md](ignore-file.md)).

## Outputs (all in `--out`)

| File | Made by | Contents |
|---|---|---|
| `findings.json` | `scripts/scan` | Findings, ignored items, skipped files, third parties, unknowns. Format: [../schemas/findings.schema.json](../schemas/findings.schema.json) |
| `cbom.json` | `scripts/scan` or `scripts/to-cbom` | CycloneDX 1.7 cryptographic bill of materials |
| `results.sarif` | `scripts/scan` or `scripts/to-sarif` | SARIF 2.1.0, for GitHub code scanning |
| `report.md` | `scripts/render-report`, then improved by the agent | 13-section human report ([report-template.md](report-template.md)) |
| `run-metadata.json`, `architecture.md`, `coverage-ledger.json`, `audit-findings.json`, `AUDIT-REPORT.md`, `agents/` | `--audit` | See [full-audit/README.md](full-audit/README.md). Validate with `scripts/validate-coverage-ledger` and `scripts/validate-audit-findings` |
| `state.json` | `scripts/scan` | Progress for `--resume` |
| `test-results.md` / `.json` | `--test` | Results labelled tested, reported (docs) or unknown |
| `migration-plan.md`, `diffs/*.patch` | `--migrate --plan` | The plan and each change |
| `migration-log.md` | `--migrate --guided/--auto/--live` | What was applied |
| `live-actions.log` | `--migrate --live` | One line per live action, no secrets |

## Rules for combining options

1. `--migrate` on its own means `--plan`.
2. `--migrate` runs `--scan` first, unless `findings.json` in `--out` is from the same commit (compare its `commit` with `git rev-parse HEAD`, and check the tree has no changes).
3. `--scan --report` is the default.
4. `--report` alone uses an existing `findings.json` for the same commit, or scans first.
5. `--test` can be combined with `--scan` and `--report`. With `--migrate`, it also adds unit tests (see [testing.md](testing.md)).
6. Only one of `--plan`, `--guided`, `--auto`, `--live` at a time. If more than one is given, stop and ask.
6a. `--audit` can be combined with `--report` and `--test`, not with an edit mode. Fix what it finds in a separate `--migrate` run, after the user has read the audit.
7. `--ci` cannot be combined with `--migrate`, `--test` or any edit mode. If it is, stop and say so.
8. `--live` also needs the user to name the environment for any change that touches production.
9. `--hosts` only matters for `--test`. Without it, no live test runs.
10. With `--path` or `--since`, say in the report that the rest of the repo was not covered.

## What to print before starting

Print: what will run, the safety level, and what will be written where. Safety levels:

| Level | Modes | Meaning |
|---|---|---|
| Read-only | `--scan`, `--report`, `--test` (static only), `--audit` (read-only unless the sandbox is enforced), `--ci` | Reads files. Writes only to the output folder. |
| Read-only plus live probes | `--test` with `--hosts` | Also connects to the hosts you listed, after you approve the exact commands. |
| Edits files on a new branch | `--migrate --guided`, `--migrate --auto` | Changes files on a new `encryption-audit/...` branch. Never pushes. |
| Edits files and live systems | `--migrate --live` | Also changes systems outside the repo, one approved action at a time. |

Example:

```
Plan: --scan --report --test
Safety level: read-only
Writes: findings.json, cbom.json, results.sarif, report.md, test-results.* in .encryption-audit/
Live probes: off (no --hosts file)
Fact check: 0 facts older than 180 days
```
