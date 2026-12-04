# Documentation claims

Reads `*.md`, `*.rst`, `*.txt`, `*.adoc`, `*.puml`, `*.mmd`, `*.dot` and `*.d2` for claims about crypto, at Medium confidence. After the scan, claims are compared with code and config findings. A disagreement is reported as `DOC-MISMATCH`.

**Files read:** `*.md`, `*.rst`, `*.txt`, `*.adoc`, `*.puml`, `*.mmd`, `*.dot`, `*.d2`

| Rule ID | Class | What it finds | Fix |
|---|---|---|---|
| `DOC-AES` | SAFE | Doc claims AES. The docs say AES is used | Check that the code matches |
| `DOC-RSA` | QUANTUM-VULNERABLE | Doc claims RSA. The docs say RSA is used | Check that the code matches |
| `DOC-EC` | QUANTUM-VULNERABLE | Doc claims elliptic curves. The docs say elliptic curves are used | Check that the code matches |
| `DOC-WEAKHASH` | WEAK | Doc mentions MD5/SHA-1. The docs mention a broken hash | Check where it is used |
| `DOC-PW` | SAFE | Doc claims a password hash. The docs name the password hash | Check that the code matches |
| `DOC-TLS` | WEAK | Doc claims a TLS version. The docs name a TLS version | Check that the config matches |
| `DOC-PQ` | PQ-READY | Doc claims post-quantum crypto. The docs claim post-quantum protection | Check that the code and config really do it |
| `DOC-MISMATCH` | UNKNOWN | Docs and code disagree. A doc claim does not match what the code or config does | Fix the doc or the code, whichever is wrong |

**Skipped files:** change logs and release notes (`CHANGELOG*`, `CHANGES*`, `HISTORY*`, `NEWS*`, `RELEASES*`, `release-notes*`), because they describe the past, not today. Doc claims are reported at priority `review` and never fail `--ci`.

**Limits:** Diagrams stored as images or compressed draw.io files cannot be read. Mismatch checks cover password hashing, TLS version, AES mode and post-quantum claims.

Rule IDs here are checked against the scanner by `tests/run-tests`. To add a rule, see [CONTRIBUTING.md](../../../../CONTRIBUTING.md).
