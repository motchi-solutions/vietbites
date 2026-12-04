# Full audit (`--audit`)

The scanner finds **where** crypto is. A full audit finds **where it is used wrongly**. That needs reading code, tracing data and, where it is safe, running a small check. This is the method.

## Two modes

| Mode | When | What you do | Files written |
|---|---|---|---|
| **Guidance** | A crypto question, a focused review of one file or design, "is this safe?" | Use only the parts that apply. Cite files and lines. | None |
| **Full audit** | The user says `--audit`, or clearly asks for a full, complete or end-to-end crypto audit, or asks for report files | All six phases below | Under `--out` |

Loading this skill does not authorize a full audit or writing files. If a request could mean either, ask one question first.

## Roles

If your platform can delegate, use separate agents. If it cannot, do the roles one after the other yourself, and **say in the report that independence was reduced**: a verifier must re-derive the claim from the code, without reusing the hunter's reasoning.

- **Parent**: runs the audit, owns every shared file, and is the only writer of them.
- **Hunter**: looks for candidate problems in assigned ledger units.
- **Verifier**: a fresh reviewer who tries to disprove one candidate. It did not hunt that candidate.
- **Coverage critic**: a fresh reviewer who looks for gaps in the ledger. It proposes coverage, never findings.

## The six phases

| # | Phase | File | Result |
|---|---|---|---|
| 1 | Reconnaissance and ledger | [reconnaissance.md](reconnaissance.md) | `architecture.md`, `coverage-ledger.json` |
| 2 | Hunting waves and critics | [hunting.md](hunting.md), [attack-classes.md](attack-classes.md) | Candidates, updated ledger |
| 3 | Candidate verification | [validation.md](validation.md) | Each candidate confirmed, needs validation, or rejected |
| 4 | Structured output | [validation.md](validation.md) | `audit-findings.json`, both validators pass |
| 5 | Final record verification | [validation.md](validation.md) | Fresh check of every kept record |
| 6 | Report | [validation.md](validation.md) | `AUDIT-REPORT.md` and the normal report |

Never stop between phases. A run ends in exactly one of two states: all outputs written and both validators pass (**complete**), or `run_status: "incomplete"` with the exact reason, disclosed in the report.

## Profiles

Set `--profile quick|standard|deep`. The default is `standard`. A profile changes breadth and repetition, **never the evidence bar**.

| Profile | Ledger | Hunting | Verification |
|---|---|---|---|
| `quick` | One unit per attack class for all in-scope code | One wave and one critic pass. Gaps the critic finds become `deferred` | One verifier per candidate does Phase 3 and Phase 5 together |
| `standard` | Subsystem × attack class | Waves until a critic pass and a separate final-clean critic pass both add nothing | Phase 3 and Phase 5 are separate |
| `deep` | As `standard`, plus key lifecycle (create, store, use, rotate, destroy) for key management | As `standard`, and units already covered in an earlier run get a second pass | As `standard` |

A `quick` or scoped run is **partial coverage**. Say so in the first section of the report.

## Budget

If the user sets a maximum number of agent calls (`--budget N`), record it in `run-metadata.json`. Before hunting, reserve calls for: reconnaissance, one critic after each wave, one final-clean critic (`standard`, `deep`) and at least one verifier per expected candidate (about 30% of what is left). If the reserves do not fit, hunt less, never skip verification. If candidates are left unverified, set `run_status: "incomplete"` with `incomplete_reason: "validation_budget_exhausted"` and do not list them as findings. Never exceed a budget without saying so.

## Output files (all under `--out`)

| File | Writer | Contents |
|---|---|---|
| `run-metadata.json` | parent | `run_id`, repo, commit, profile, `scope_paths`, budget or null, `run_status`, prior-run paths |
| `architecture.md` | parent | Output of reconnaissance |
| `coverage-ledger.json` | parent | One unit per (subsystem × attack class) |
| `hunter-result-<n>.json`, `candidates.json` | parent | Each hunter's raw result, and the merged candidates (see [hunting.md](hunting.md)) |
| `audit-findings.json` | parent | `confirmed`, `needs_validation`, `rejected` records |
| `AUDIT-REPORT.md` | parent | Human summary |
| `agents/<agent-id>/scratch/`, `agents/<agent-id>/artifacts/` | each agent | Scratch is untrusted. Only the parent promotes a file into `artifacts/` |

Agent IDs match `^[a-z0-9][a-z0-9_-]{0,63}$` and are not a Windows device name (`con`, `nul`, `com1` and so on). Hunters and verifiers never write shared files.

Before writing anything, run `python3 scripts/check-out-dir <repo> <out>`. If the output folder is inside the repo and not ignored by git, stop and ask: reports must never be committed by accident.

## Running target code (only in a sandbox)

Reading is always allowed. **Running the target's code, tests, build, or any binary it ships is allowed only inside an operating-system sandbox that gives all of these:**

- no network (a loopback-only namespace is fine when a check needs a local client and server);
- an empty environment plus a short allowlist of safe variables, with a scratch-only `HOME` and temp folder;
- the target and toolchain read-only, with writes only to the agent's `scratch/` folder;
- low limits for CPU, memory, processes, file size and wall-clock time.

Examples of what can give this: Linux `bwrap` or `unshare --net` with `ulimit`; a container with `--network none --read-only`; macOS `sandbox-exec` with a deny-network profile. **If you cannot enforce every control, do not run target code.** Record the missing control, mark the claim `needs_validation`, and give a safe plan. Never install dependencies or let a build download anything. Use only dummy keys, users and data generated at test time. Never touch a deployed system, a real account, a shared service or a paid API.

Files you wrote yourself (a small harness that imports a function and calls it with test vectors) still run in the sandbox, because they import the target.

## Honesty rules

- A missing best practice with no affected asset or attacker is **hardening**, not a finding.
- Only `confirmed` records carry severity. `needs_validation` has none.
- If a deployment fact decides the result (a CDN setting, a KMS key policy, a flag set at run time), do not guess either way. Use `needs_validation` and name the fact and who can observe it.
- One audit never proves the code is clean. Say what was and was not covered.
