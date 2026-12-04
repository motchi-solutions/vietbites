# Phase 1: Reconnaissance and the coverage ledger

Goal: know what the system protects, where its keys live, and which parts of the code touch crypto, before you hunt.

## Steps

1. **Setup.** Resolve: the target folder, the commit (and whether the tree is dirty), `--out` (run `check-out-dir`), the profile, `--scope` paths and the budget. Write `run-metadata.json` with `run_status: "in_progress"`.
2. **Inventory.** Run `python3 scripts/scan <target> --out <out> --skip-secret-files` and read `findings.json`. The scan is the starting map, not the answer.
3. **Map the crypto.** Read the code around the scan results and the entry points. Write `architecture.md` with these headings. Write "unknown" and what would settle it, never a guess:
   - **Assets**: what must stay secret or unforged (user data, credentials, tokens, backups, source, firmware, messages), and **for how long** (this drives the quantum risk).
   - **Attackers**: who can see or change data on each path (network observer, other tenant, stolen backup, leaked log, malicious client, insider with read access).
   - **Key lifecycle**: for each key or secret, where it is created, stored, used, rotated and destroyed, and who holds it. Names and places only, never values.
   - **Protocols and endpoints**: TLS terminators, mTLS, message formats, token types, webhooks, update channels, database and queue links, and their libraries and versions.
   - **Trust boundaries**: client to server, service to service, tenant to tenant, build to release, vendor-controlled parts.
   - **Third parties**: who controls the crypto of each vendor ([detection/third-parties.md](../detection/third-parties.md)).
   - **Selected attack classes**: from [attack-classes.md](attack-classes.md), and why any class was left out.
   - **Prior runs**: paths of earlier `coverage-ledger.json` and `audit-findings.json`, if any.
4. **Seed the ledger.**

```
python3 scripts/seed-ledger <out>/findings.json --repo <target> --profile <profile> [--scope <path> ...] [--prior <old-ledger>] --out <out>/coverage-ledger.json
python3 scripts/validate-coverage-ledger <out>/coverage-ledger.json
```

The seeding rules are fixed, so the same repo gives the same ledger. Read it and add units the script cannot see (for example a custom protocol, a vendored crypto library, a mobile client in another repo). Add them by hand with a derived `coverage_id`, then validate again.

## What a unit is

One unit is one **subsystem × attack class** (and a lifecycle step for key management in `deep`). It has a `coverage_id`, built from the canonical references:

`<subsystem>::<attack_class>[::<lifecycle>]`, each part percent-encoded as in RFC 3986 (the script does this).

Do not put a wave number, agent, verdict, severity or line number in a reference. Two units with the same identity are an error, never merged.

Every unit has a `status`. The state table is enforced by `validate-coverage-ledger`:

| Status | `agent_id` | `reviewed_paths` and `checks` | `result_fingerprints` | `unresolved` |
|---|---|---|---|---|
| `planned` | null | empty | empty | empty |
| `in_progress` | owner | empty | empty | empty |
| `covered` | owner | both non-empty | empty | empty |
| `candidate` | owner | both non-empty | non-empty | optional |
| `blocked` | owner | both non-empty (partial) | empty | non-empty blocker |
| `deferred`, `not_applicable`, `out_of_scope` | null | empty | empty | non-empty reason |

A check records: its own `agent_id`, the `reviewed_paths` it read, the `invariant` it tested (for example "AEAD nonces never repeat under one key"), the `method` (`source` or `local`), the `result`, and an `artifact` (null for `source`; for `local`, a file the parent promoted under `agents/<agent-id>/artifacts/`). The unit's `reviewed_paths` are exactly the union of its checks' paths.

**The ledger is the coverage claim.** A summary such as "auth reviewed" is not evidence.

## Scope and prior runs

- A scoped run (`--scope`) seeds only in-scope units. Everything else is `out_of_scope`, never `covered`.
- With `--prior`, each unit gets `prior_status`: `unchanged` (the starting files have the same hash), `changed`, or `new`. A prior `confirmed` record carries over only when the unit is `unchanged` and its evidence still meets this method; otherwise re-verify it. A prior `rejected` record suppresses only the same unchanged claim, never the coverage of the unit. A prior `quick` or scoped ledger never implies "the rest is fine".
- With no prior ledger, say so in the report.
