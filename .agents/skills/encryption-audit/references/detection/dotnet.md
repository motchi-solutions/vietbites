# C# and .NET

Covers `System.Security.Cryptography` (`RSA.Create`, `ECDsa.Create`, `ECDiffieHellman`, `MD5.Create`, `SHA1.Create`, `Aes.Create`, `AesGcm`), `ServicePointManager` and `SecurityProtocolType`, certificate-validation overrides, and password hashing helpers. .NET 10 has ML-KEM and ML-DSA (see standards-and-vendors.md).

**Files read:** `*.cs`, `*.vb`

| Rule ID | Class | What it finds | Fix |
|---|---|---|---|
| `CS-RSA` | QUANTUM-VULNERABLE | RSA. RSA keys | Plan ML-DSA/ML-KEM (ML-KEM and ML-DSA are in .NET 10, per a Microsoft blog) |
| `CS-RSA-PKCS1-ENC` | WEAK | RSA PKCS#1 v1.5 encryption. PKCS#1 v1.5 encryption is open to padding oracle attacks | Use OAEP, then plan ML-KEM |
| `CS-ECDSA` | QUANTUM-VULNERABLE | ECDSA. Elliptic curve signatures | Plan ML-DSA or hybrid |
| `CS-ECDH` | QUANTUM-VULNERABLE | ECDH. Elliptic curve key exchange | Plan ML-KEM or hybrid |
| `CS-HASH-MD5` | WEAK | MD5. MD5 hash | Use SHA-256 (or SHA-3) |
| `CS-HASH-SHA1` | WEAK | SHA-1. SHA-1 hash | Use SHA-256 (or SHA-3) |
| `CS-AES-DEFAULT` | UNKNOWN | AES (default mode is CBC). Default AES mode is CBC without authentication | Use AesGcm |
| `CS-TLS-LEGACY` | WEAK | Legacy TLS version. Allows an old TLS version | Use SecurityProtocolType.SystemDefault or Tls13 |
| `CS-TLS-VERIFY-OFF` | WEAK | TLS certificate checks off. Certificate checks are turned off or overridden | Remove it. Trust a private CA in the machine store instead |
| `CS-PW` | UNKNOWN | PBKDF2 / bcrypt / Argon2 (.NET). Password hashing library | Check the hash, iterations and salt. Prefer Argon2id |

**Limits:** Settings in `appsettings.json` are covered only by the generic TLS and database rules.

Rule IDs here are checked against the scanner by `tests/run-tests`. To add a rule, see [CONTRIBUTING.md](../../../../CONTRIBUTING.md).
