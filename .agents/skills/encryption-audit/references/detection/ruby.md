# Ruby

Covers `OpenSSL::PKey`, `OpenSSL::Digest`, `Digest::MD5/SHA1`, `BCrypt::Password` and TLS verify modes.

**Files read:** `*.rb`

| Rule ID | Class | What it finds | Fix |
|---|---|---|---|
| `RB-PKEY` | QUANTUM-VULNERABLE | RSA/EC/DH. Classical public-key use | Plan ML-DSA/ML-KEM or hybrid |
| `RB-DSA` | WEAK | DSA. DSA is no longer approved for new signatures | Use ECDSA or Ed25519 now |
| `RB-HASH-WEAK` | WEAK | MD5/SHA-1. Broken hash | Use Digest::SHA256 |
| `RB-PW-BCRYPT` | SAFE | bcrypt. bcrypt password hashing | Keep. Plan Argon2id |
| `RB-TLS-VERIFY-OFF` | WEAK | TLS certificate checks off. Certificate checks are turned off | Use VERIFY_PEER |
| `RB-TLS-LEGACY` | WEAK | Legacy TLS version. Allows an old TLS version | Use min_version = TLS1_2_VERSION |

**Limits:** Rails encrypted credentials are not opened.

Rule IDs here are checked against the scanner by `tests/run-tests`. To add a rule, see [CONTRIBUTING.md](../../../../CONTRIBUTING.md).
