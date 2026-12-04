# Go

Covers `crypto/*` imports and calls (`rsa`, `ecdsa`, `ed25519`, `ecdh`, `md5`, `sha1`, `des`, `rc4`, `cipher`), `crypto/tls` settings, and `golang.org/x/crypto` packages (`bcrypt`, `argon2`, `scrypt`, `ssh`, and legacy ciphers). `MinVersion` is handled by `TLS-MIN-VERSION`.

**Files read:** `*.go`

| Rule ID | Class | What it finds | Fix |
|---|---|---|---|
| `GO-RSA-KEY` | QUANTUM-VULNERABLE | RSA. RSA keys or signatures | Plan ML-DSA or hybrid signatures |
| `GO-RSA-OAEP` | QUANTUM-VULNERABLE | RSA-OAEP. RSA encryption | Plan hybrid or ML-KEM |
| `GO-RSA-PKCS1-ENC` | WEAK | RSA PKCS#1 v1.5 encryption. PKCS#1 v1.5 encryption is open to padding oracle attacks | Use OAEP, then plan ML-KEM |
| `GO-ECDSA` | QUANTUM-VULNERABLE | ECDSA/Ed25519. Elliptic curve signatures | Plan ML-DSA or hybrid |
| `GO-ECDH` | QUANTUM-VULNERABLE | ECDH/X25519. Elliptic curve key exchange | Use hybrid X25519MLKEM768 where the stack allows |
| `GO-HASH-MD5` | WEAK | MD5. Imports crypto/md5 | Use SHA-256 (or SHA-3) |
| `GO-HASH-SHA1` | WEAK | SHA-1. Imports crypto/sha1 | Use SHA-256 (or SHA-3) |
| `GO-DES-RC4` | WEAK | DES/RC4. Imports crypto/des or crypto/rc4 | Use AES-256-GCM |
| `GO-TLS-VERIFY-OFF` | WEAK | TLS certificate checks off. Server certificate checking is turned off | Remove it. Add the private CA to RootCAs instead |
| `GO-TLS-WEAK-CIPHER` | WEAK | Weak TLS cipher suite. Allows RC4 or 3DES cipher suites | Remove the suite |
| `GO-AEAD-GCM` | SAFE | AES-GCM. Authenticated AES encryption | Keep. Check that nonces are never reused |
| `GO-CBC-CTR` | UNKNOWN | AES block mode without authentication. A block mode with no built-in authentication | Move to AES-GCM, or confirm a MAC is applied |
| `GO-XCRYPTO-PW` | SAFE | x/crypto password hashing. Password hashing library | Keep |
| `GO-XCRYPTO-OLD` | WEAK | Legacy x/crypto algorithm. Legacy algorithm | Use AES-256-GCM or SHA-256 |
| `GO-SSH-INSECURE` | WEAK | SSH host keys not checked. Accepts any SSH host key | Use a known_hosts callback |

**Limits:** Go has no stdlib DH. Key sizes in variables are not followed.

Rule IDs here are checked against the scanner by `tests/run-tests`. To add a rule, see [CONTRIBUTING.md](../../../../CONTRIBUTING.md).
