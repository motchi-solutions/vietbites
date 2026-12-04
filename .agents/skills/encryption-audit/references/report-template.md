# Report template

`scripts/render-report findings.json --out report.md` writes a first draft in this layout. Read it, correct it, add what you know, and fill in the owners.

Use plain, short sentences. Name the file and line for every claim. Do not print secrets, key material or full certificates.

```
# Encryption audit report

Scan of <folder>. Commit: <hash>. Date: <date>. Tool: encryption-audit <version>.

## 1. Summary
- Total findings and counts by class.
- The three things to do first, in one sentence each.
- Possible incidents (private keys, keystores, secret files) named by path.
- What was not covered (for example `--path`, missing tools).

## 2. Inventory
Table: area (language, IaC, web server, ...) by class. Then the list of crypto libraries and versions.

## 3. WEAK: fix now
Table: ID, where, what, confidence, fix. Under it, a short impact note for each (see references/implications.md).

## 4. Quantum-vulnerable, by priority
### P2: key exchange for data that must stay secret past about 2030
### P3: long-lived signing keys and CAs
### P4: short-lived tokens and signatures
Each: a table (ID, where, what, exposure, fix) and an impact note.

## 5. Docs versus code
Each doc claim that code or config does not back up, with both locations.

## 6. Crypto-agility check
Questions and answers: Are algorithms set in config? Can two keys be live at once (JWKS with kid)? Do ciphertexts carry a version header? Can the system trust two CAs during rotation? Is there any PQ-capable library or policy present?

## 7. Data lifetime
For key-exchange findings: how long must the data stay secret? Who said so? If unknown, say so, and who to ask.

## 8. Third parties
Host, who controls the crypto, what the vendor offers for post-quantum (date-stamped, with source, or VERIFY).

## 9. Exposure ranking
Public-internet paths first. Say which exposure values are guesses.

## 10. Compliance mapping
References that may apply, grouped by reference ID with finding IDs. Always print: "Guidance only. Not a compliance assessment or legal advice." Source: compliance-mapping.md.

## 11. Ignored items
Findings hidden by the ignore file, with reason, owner and expiry. Expired entries and skipped files and folders are listed here too. Nothing is dropped silently.

## 12. Unknowns
What is unknown and what would settle it.

## 13. Plan
Table: step, priority, findings, target date, owner. Dates count from the scan date. Owners are people or teams. Leave "unassigned" if unknown. Do not invent owners.
```

## Style rules

- Every table row has an ID that matches `findings.json`.
- Say "could be broken later" for QUANTUM-VULNERABLE and "broken" only for WEAK.
- Every vendor or standard claim has a date and a source link, or the word VERIFY.
- Group repeated findings (for example 30 identical SHA-1 uses) and list the files.
- End with the commands to review and undo any branch the run created (see [git-safety.md](git-safety.md)).
