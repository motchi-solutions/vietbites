# Ignore file (`.encryption-audit-ignore`)

Use it to say "we know about this and accept it for now". It is a JSON file in the root of the scanned folder (or pass `--ignore-file <path>`). Its format is in [../schemas/ignore.schema.json](../schemas/ignore.schema.json).

## Rules

1. **Every entry needs a reason, an owner and an expiry date.** An entry without all three is an error (exit code 2).
2. An entry names **one** target:
   - `id`: a finding **fingerprint** from `findings.json` (12 characters). Fingerprints stay the same when line numbers move. They change if the rule, the file or the algorithm changes.
   - `pattern`: a `rule_id` and/or a `file` glob. Use this for a whole class of findings, such as a test folder.
3. **Expired entries are not applied.** The findings come back as active findings, and the report lists the expired entry so someone renews or fixes it.
4. **Ignored findings are never dropped silently.** They are listed in their own report section ("Ignored items") with the reason, owner and expiry. In SARIF they carry a suppression.
5. Keep expiry dates short (months, not years). Do not ignore a finding because it is inconvenient: write the real reason.
6. The agent may **suggest** entries. It must not add them without the user's yes, and it must never invent an owner. Ask who owns it. See [First run: set your baseline](#first-run-set-your-baseline).

## Example

```json
{
  "version": 1,
  "entries": [
    {
      "id": "3fa91c0b72de",
      "reason": "MD5 is used only as a cache key for static assets, not for security.",
      "owner": "web-platform team",
      "expires": "2027-03-01"
    },
    {
      "pattern": { "rule_id": "COM-HARDCODED-KEY", "file": "tests/*" },
      "reason": "Dummy values in unit tests. No real secrets.",
      "owner": "quality team",
      "expires": "2027-06-30"
    }
  ]
}
```

## Handling

- The ignore file maps weak spots too, so treat it like a report: review it in pull requests (CODEOWNERS can require it).
- Ignore a possible incident (a private key in the repo) only after the key has been rotated and removed. Otherwise fix it.
- To find a fingerprint: open `findings.json` and copy the `fingerprint` of the finding.

## First run: set your baseline

Do this once, on the first scan of a project. It works like the baseline a secret scanner keeps: you look at what is there today, decide what you accept, and from then on only new problems get your attention.

1. Run `python3 scripts/scan <folder> --out <out> --suggest-ignore`. Add `--skip-secret-files` when an agent runs it.
2. Open `<out>/suggested-ignore.json`. It lists draft entries grouped by rule and file, with a count and example line numbers. Each draft has an empty `reason`, `owner` and `expires`, so nothing is ignored and the file cannot be used as an ignore file yet. Nothing is offered for a file that holds a private key: rotate and remove the key first.
3. Go through the drafts with the people who own the code. Fix real problems. For each one you accept, copy the entry into `.encryption-audit-ignore` and fill in `reason`, `owner` and `expires`. Delete the keys `count`, `class`, `priority`, `flags` and `example_lines` before you save.
4. Run the scan again. Commit the ignore file, and review changes to it in pull requests.
5. Save that run's `findings.json` as your baseline file, for the `--baseline` layer below.

**For agents.** Offer the first-run baseline when the project has no ignore file. Go through the drafts one at a time with the user. For each entry, ask who owns it (never invent an owner), write the reason from what you actually checked, and suggest a short expiry. Give a recommended answer and the other likely answers for each question (see [interactive.md](interactive.md)). Write nothing to the ignore file until the user says yes to that entry.

## How the layers stack

Each layer answers a different question. They apply in this order, and you can use any mix.

| Layer | Flags and files | Question it answers | Visible in the report? |
|---|---|---|---|
| 1. Scope | `--path`, `--skip-dir`, `--since`, `--skip-secret-files` | What do we look at? | Skipped files and folders are listed |
| 2. Ignore file | `.encryption-audit-ignore` | Which findings have a person reviewed and accepted, until when? | Listed under "Ignored items" with reason, owner and expiry. Expired entries come back as findings |
| 3. Baseline | `--baseline <findings.json>` | Which findings existed before, so only new ones count? | Counted as new, existing or fixed |
| 4. Gate | `--ci`, `--fail-on` | Which findings fail the build? | Exit code 1 |

Typical setups:
- **First run on a project:** layers 1 and 2 only. Fix what matters, accept the rest with owners.
- **CI on every pull request:** all four. `--baseline` holds the build to "no new problems" while old ones are worked down.
- **An agent working inside a limited area:** the agent may narrow scope with `--path` or `--skip-dir` when it knows an area is out of bounds, and must list what it skipped in its report. It must not hide findings: findings are only ignored through the ignore file, with the user's yes.
