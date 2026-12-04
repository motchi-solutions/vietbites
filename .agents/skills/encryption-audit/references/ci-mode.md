# CI mode (`--ci`)

`--ci` runs the scanner in a pipeline. It works **without an AI agent**: the pipeline calls the script directly. If an agent is present, it may add judgement to the report, but **pass or fail comes from the script alone**.

## What it does

- Runs `scripts/scan` on the folder. Deterministic: same files in, same findings out.
- Read-only. No network, no prompts, no git writes. (It reads the git commit and, with `--since`, the list of changed files.)
- Writes to the output folder: `findings.json`, `results.sarif` (SARIF 2.1.0), `cbom.json`.
- Prints a short summary, ending with one `ci:` line.

## Command

```
python3 skills/encryption-audit/scripts/scan . --out .encryption-audit --ci [--fail-on weak|new-qv|qv] [--baseline FILE] [--since REF] [--ignore-file FILE]
```

## Exit codes

| Code | Meaning |
|---|---|
| 0 | Pass: nothing at or above the threshold |
| 1 | Findings at or above `--fail-on` |
| 2 | Error: bad option, folder not found, bad ignore file, unreadable baseline, unknown git ref |

## Thresholds (`--fail-on`)

| Value | Fails when there is |
|---|---|
| `weak` (default) | at least one WEAK finding |
| `new-qv` | at least one WEAK finding, or a QUANTUM-VULNERABLE finding that is new |
| `qv` | at least one WEAK or QUANTUM-VULNERABLE finding |

Only active findings count. Ignored findings do not (see [ignore-file.md](ignore-file.md)). **Claims found in docs** (`doc-claim`) and **findings in test code** (`test-code`: paths such as `tests/`, `testdata/`, `*_test.go`, `test_*.py`, `*.spec.js`) are reported but do not fail the build. Add `--include-tests` to count test code too. A private key in test data still counts, because it may be real. An **expired** ignore entry stops hiding its findings, so they count again.

With `--baseline <earlier findings.json>`, **only new findings count**. A finding is new when its `fingerprint` is not in the baseline. Without a baseline, `new-qv` behaves like `qv`.

## Typical pipeline

1. On the default branch, save `findings.json` as the baseline (an artifact or a file in a release).
2. On each pull request, run with `--baseline baseline.json --fail-on weak` (or `new-qv`).
3. Upload `results.sarif` to code scanning so findings show up on the pull request.

See `examples/ci-workflow.yml` for a complete GitHub Actions example, with every action pinned to a full commit SHA.

## Faster runs

`--since <git-ref>` scans only the files changed since that ref. Use it on pull requests for speed, and run a full scan on a schedule.

## Notes

- `results.sarif` marks ignored findings with a suppression, so they stay visible but dismissed.
- A SARIF result is only produced for WEAK, QUANTUM-VULNERABLE and UNKNOWN findings. SAFE and PQ-READY findings stay in `findings.json`.
- The scanner does not need any package to be installed. Python 3.7 or newer is enough. `openssl` is optional.
