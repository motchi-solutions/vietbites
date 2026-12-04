# Classification

Every finding gets one class, one priority and one confidence level.

## Classes

| Class | Meaning | Examples |
|---|---|---|
| WEAK | Broken or unsafe today. Fix now. | MD5 or SHA-1 for signatures, DES/3DES, RC4, AES-ECB, RSA under 2048 bits, TLS under 1.2, RSA PKCS#1 v1.5 encryption, static IVs or nonces, hardcoded keys, non-crypto random numbers used for security, turned-off certificate checks, a private key in the repo |
| QUANTUM-VULNERABLE | Fine against today's computers. A large quantum computer could break it. | RSA, DH, ECDH, X25519, ECDSA, Ed25519 |
| SAFE | No known problem, and no known quantum weakness. | AES-128/256 in authenticated modes (GCM), ChaCha20-Poly1305, SHA-2, SHA-3, HMAC-SHA2, Argon2id, scrypt, bcrypt, Shamir secret splitting |
| PQ-READY | Uses a final NIST post-quantum algorithm, or a hybrid that includes one. | ML-KEM, ML-DSA, SLH-DSA, X25519MLKEM768 |
| UNKNOWN | The files cannot settle it. Say what would. | AES-CBC (is there a MAC?), a library with no visible algorithm, a pre-standard name such as Kyber, a vendor setting not in files |

Notes:

- HMAC-SHA1 is **not** classed WEAK. It is not known to be broken as an HMAC. It is UNKNOWN with a fix: move to SHA-256 at the next change.
- AES-128 is SAFE. Grover's algorithm halves the effective strength, which leaves 64 bits of quantum work, a very large cost in practice. NIST expects AES to stay approved (see [standards-and-vendors.md](standards-and-vendors.md)). Do not replace AES-256 or SHA-2 just because of quantum computers.
- TLS 1.2 and 1.3 with classical key exchange are QUANTUM-VULNERABLE (key exchange), not WEAK.
- A claim in a document is recorded as a finding with confidence Medium and the flag `doc-claim`.

## What every finding records

| Field | Meaning |
|---|---|
| `file`, `line` | Where. Line 0 means the whole file. |
| `purpose` | What the code uses it for, in plain words. |
| `algorithm`, `key_size` | What and how big. `null` if not visible. |
| `class` | One of the five classes. |
| `kind` | key-exchange, signature, symmetric, hash, mac, password-hash, rng, tls-config, public-key (RSA or EC key whose use is not yet known), certificate, token, key-material, protocol, config, other |
| `data_protected` | What the algorithm guards. |
| `data_lifetime` | How long that data must stay secret. `unknown` until someone answers. |
| `controlled_by` | `user` (you choose it) or `vendor` (they do). |
| `exposure` | Can an attacker record this path: `public-internet`, `private-network`, `local`, or `unknown`. The scanner guesses from file names. Treat the guess as Low confidence. |
| `priority` | P1 to P4, `review`, or `none`. |
| `flags` | `possible-incident`, `needs-openssl`, `doc-claim`, `doc-mismatch`, `test-code` (the finding is in test code: reported, but it does not fail `--ci` unless `--include-tests` is given). |
| `confidence` | High: read from code or config. Medium: read from docs, or a pattern that may be a false hit. Low: inferred. |
| `fix` | The change to make. |

## Priority rules

Work in this order:

1. **P1: WEAK.** Fix first. A private key in the repo is always P1 and is flagged as a possible incident.
2. **P2: key exchange that protects data which must stay secret past about 2030.** This is "record now, decrypt later". An attacker can store traffic today and decrypt it when quantum computers arrive. Key exchange and RSA or EC keys whose use is unknown land here.
3. **P3: long-lived signing keys and CAs.** Root and intermediate CAs, code-signing keys, SSH host keys, firmware keys.
4. **P4: short-lived tokens and signatures.** JWTs that expire in minutes or hours, passkey logins. An attacker needs the quantum computer *before* the token expires, so these are lowest.

The scanner sets priority from class and kind. A person may move a finding up when the data lifetime or exposure says so. Say why in the report.

## Data-lifetime logic

Quantum risk depends on **how long the data must stay secret**, not only on the algorithm.

| Data lifetime | What to do |
|---|---|
| Must stay secret 10 years or more (health records, state secrets, long contracts, source code, backups) | P2. Plan hybrid key exchange now. |
| Must stay secret to about 2030 | P2 if the path is public. Otherwise plan with the next refresh. |
| Useless after minutes or days (session tokens, one-time codes) | Low risk from "record now, decrypt later". Treat key exchange for this data as P3 or P4 and say why. |
| Unknown | Keep P2 and ask the data owner. List it under "unknowns". |

Rule of thumb: if (years the data must stay secret) + (years to migrate) is greater than (years until a large quantum computer exists), the data is at risk. Nobody knows that last number. Use the government dates in [standards-and-vendors.md](standards-and-vendors.md) as planning anchors.

## Docs versus code

If the docs claim something the code does not do (for example "Argon2id" in the docs and MD5 in the code, or "post-quantum safe" with no PQ algorithm anywhere), record a `DOC-MISMATCH` finding. Do not decide which side is right. Say both, and ask.
