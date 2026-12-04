# Cross-language rules

These rules run on every supported code file (see the globs below). They look for algorithm names that mean the same thing in any language, such as `AES/ECB`, `RC4`, `ML-KEM`, or a key written in the source.

**Files read:** `*.js`, `*.jsx`, `*.ts`, `*.tsx`, `*.mjs`, `*.cjs`, `*.py`, `*.go`, `*.java`, `*.kt`, `*.kts`, `*.scala`, `*.cs`, `*.vb`, `*.rs`, `*.c`, `*.h`, `*.cc`, `*.cpp`, `*.hpp`, `*.cxx`, `*.php`, `*.rb`, `*.swift`, `*.m`, `*.mm`, `*.dart`, `*.tf`, `*.tf.json`, `*.bicep`, `*.template`, `*.yaml`, `*.yml`, `*.json`, `*.hcl`, `*.properties`, `*.conf`, `*.cfg`, `*.cnf`, `*.ini` ...

| Rule ID | Class | What it finds | Fix |
|---|---|---|---|
| `COM-AES-ECB` | WEAK | AES-ECB. Encrypts data with AES in ECB mode, which leaks patterns | Use AES-256-GCM or ChaCha20-Poly1305 |
| `COM-RC4` | WEAK | RC4. Uses the broken RC4 stream cipher | Use AES-256-GCM or ChaCha20-Poly1305 |
| `COM-RC2` | WEAK | RC2. Uses the obsolete RC2 cipher | Use AES-256-GCM |
| `COM-DES` | WEAK | DES/3DES. Uses DES or Triple-DES, which have small block or key sizes | Use AES-256-GCM |
| `COM-BLOWFISH` | WEAK | Blowfish. Blowfish has a 64-bit block size | Use AES-256-GCM |
| `COM-RSA-SMALL` | WEAK | RSA/DH/DSA (under 2048 bits). Key size under 2048 bits | Use RSA 3072+ or move to ECDSA/ML-DSA |
| `COM-HARDCODED-KEY` | WEAK | Hardcoded key or secret. A key or secret value is written in the source | Move it to a secret manager or KMS and rotate it |
| `COM-STATIC-IV` | WEAK | Static or zero IV/nonce. A fixed IV or nonce breaks the security of most modes | Generate a fresh random IV or nonce for every message |
| `COM-FASTHASH-PW` | WEAK | Fast hash used for passwords. Passwords hashed with a fast general-purpose hash | Use Argon2id, with rehash-on-login |
| `COM-PBKDF2-LOWITER` | WEAK | Low KDF iteration count. Password or key derivation with a low iteration count | Use Argon2id, or PBKDF2-HMAC-SHA256 with 600000+ iterations (OWASP, checked 2026-12-03) |
| `COM-CBC` | UNKNOWN | AES-CBC. AES in CBC mode is not authenticated by itself | Move to AES-256-GCM, or confirm a MAC is applied (encrypt-then-MAC) |
| `COM-GCM` | SAFE | AES-GCM. Authenticated AES encryption | Keep. Check that nonces are never reused |
| `COM-CHACHA` | SAFE | ChaCha20-Poly1305. Authenticated stream cipher | Keep. Check that nonces are never reused |
| `COM-SHA2` | SAFE | SHA-2. SHA-2 hash | Keep |
| `COM-PQ-KEM` | PQ-READY | ML-KEM (FIPS 203) or hybrid. Post-quantum key exchange | Keep. Make sure a classical hybrid partner stays in place |
| `COM-PQ-SIG` | PQ-READY | ML-DSA / SLH-DSA. Post-quantum signature | Keep. Prefer hybrid or composite certificates until clients support PQ-only |
| `COM-PQ-DRAFT` | UNKNOWN | Pre-standard Kyber/Dilithium/SPHINCS+. A pre-standard post-quantum name that is not the final NIST algorithm | Move to final ML-KEM / ML-DSA / SLH-DSA |
| `COM-SODIUM-BOX` | QUANTUM-VULNERABLE | X25519 + XSalsa20-Poly1305 (box). Public-key encryption using X25519 | Plan a hybrid or ML-KEM based design for long-lived data |
| `COM-SODIUM-SIGN` | QUANTUM-VULNERABLE | Ed25519. Ed25519 signatures | Plan ML-DSA or hybrid for long-lived keys |
| `COM-SODIUM-SECRET` | SAFE | XSalsa20/ChaCha20 AEAD. Authenticated symmetric encryption | Keep |

**Limits:** Names in comments and strings also match. A match in a comment is still reported, with the file and line, so a person can dismiss it. Pre-standard post-quantum names (Kyber, Dilithium) are reported as UNKNOWN, not PQ-READY.

Rule IDs here are checked against the scanner by `tests/run-tests`. To add a rule, see [CONTRIBUTING.md](../../../../CONTRIBUTING.md).
