# Phases 3 to 6: verify, record, re-verify, report

## Phase 3: verify every candidate

Give each candidate to a fresh verifier that did not hunt it. The verifier tries to **disprove** it from the code:

1. Run `python3 scripts/check-trace <out>/candidates.json --repo <target>` and read every line it prints. Do they say what the hunter claims? (On a real trial run it caught three trace lines that pointed at a function header instead of the statement.)
2. Find the strongest preventing control (an outer layer, an allowlist, a different key path, a config default). Is it real?
3. Check the asset, the attacker and the result. Is the result concrete, and does it cross a trust boundary?
4. If a local check is needed and the sandbox is enforced, reproduce the result yourself with dummy keys. Otherwise stay with the source.
5. Check the fingerprint against other candidates and prior runs for the same root cause.

It returns exactly one JSON object: `{"decision":"confirmed|needs_validation|rejected","record":{...}}`. A malformed or prose-wrapped reply is discarded, never repaired; re-run with a fresh verifier if the budget allows.

`confirmed` needs: a complete trace, a stated asset and attacker, conditions, an observed result (source-settled or local), no visible preventing layer, a remediation, and severity from the anchors in [attack-classes.md](attack-classes.md). `needs_validation` needs: the exact blocker (the fact that is not in the files) and a plan that is **owner-observed** or a local fixture. Never a plan to probe a live system. `rejected` is kept, with the reason, so a later run does not repeat it.

## Phase 4: write `audit-findings.json`

The parent writes all records, sorted by fingerprint, then runs:

```
python3 scripts/check-trace <out>/audit-findings.json --repo <target>
python3 scripts/validate-audit-findings <out>/audit-findings.json
python3 scripts/validate-coverage-ledger <out>/coverage-ledger.json --findings <out>/audit-findings.json
```

Fix every error. Format: [../../schemas/audit-findings.schema.json](../../schemas/audit-findings.schema.json). The three record kinds use different fields, and the validator rejects a field on the wrong kind (for example a severity on `needs_validation`). Link each record to the scanner's findings with `scan_fingerprints` when it came from one, so the inventory and the audit agree. Validators prove format and consistency only, not that the audit was good.

## Phase 5: verify the final records

Another fresh verifier checks each `confirmed` and `needs_validation` record as written (in `quick`, merge this into Phase 3). For `confirmed`: every path and line, the input and conditions, the preventing layers, the asset and impact, that severity is not above impact, and that the remediation fixes the cause and does not just move trust. For `needs_validation`: the source path is real, each blocker really decides it, and the plan is exact and safe.

It returns `{"decision":"verified","fingerprint":"..."}` or `{"decision":"replace","reason":"...","record":{...}}`. A replacement that makes a record stronger (any move to `confirmed`) or changes its root cause, result or severity goes to **another** fresh verifier before it is applied. If independence or budget is missing, remove the disputed record, keep its unit as an unresolved candidate, and set `run_status: "incomplete"` with the reason. Wording fixes can be applied directly.

Set `run_status: "complete"` only when every candidate unit has a final disposition, every kept record passed Phase 5, and `validate-coverage-ledger --require-complete` passes (units still `deferred`, `blocked`, `planned` or `candidate` mean the run is not complete; say which).

## Phase 6: report

Write `AUDIT-REPORT.md` from the final records, plus the normal `report.md` ([report-template.md](../report-template.md)). The first section states: profile and scope, whether coverage is partial, whether the run is complete, the commit, and that independence was reduced if roles ran in one agent. Then:

- Confirmed findings by severity: title, class, where, what is protected, attacker, result, conditions, fix, and the check that proved it.
- Needs-validation items: the blocker, the exact fact to look at, who can observe it, and the plan.
- Rejected claims (short), and hardening notes.
- Coverage: counts of units by status, units not covered and why, files skipped, tools missing.
- Link each item to the scanner IDs, and keep the compliance line: "Guidance only. Not a compliance assessment or legal advice."

Write no instructions that probe a live system. Never put a secret, a full certificate or a private key in any file.
