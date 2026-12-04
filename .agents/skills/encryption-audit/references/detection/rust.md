# Rust

Covers `ring`, `rustls`, RustCrypto crates (`rsa`, `p256`, `aes-gcm`, `sha1`, `md5`), `ed25519_dalek`, the `openssl` crate and `reqwest` certificate overrides.

**Files read:** `*.rs`

| Rule ID | Class | What it finds | Fix |
|---|---|---|---|
| `RS-RSA` | QUANTUM-VULNERABLE | RSA. RSA keys or signatures | Plan ML-DSA or hybrid |
| `RS-EC` | QUANTUM-VULNERABLE | ECDSA/Ed25519/X25519. Elliptic curve keys | Plan ML-DSA/ML-KEM or hybrid |
| `RS-HASH-WEAK` | WEAK | MD5/SHA-1. Broken hash | Use SHA-256 (or SHA-3) |
| `RS-AEAD` | SAFE | AEAD cipher. Authenticated encryption | Keep. Check that nonces are never reused |
| `RS-TLS-VERIFY-OFF` | WEAK | TLS certificate checks off. Certificate checks are turned off | Remove it. Add the private CA as a root instead |
| `RS-RUSTLS` | QUANTUM-VULNERABLE | rustls TLS. TLS via rustls (classical groups unless a PQ provider is set) | Enable a hybrid ML-KEM group in the crypto provider if your rustls version offers one |

**Limits:** Crate features that turn algorithms on or off in `Cargo.toml` are not read.

Rule IDs here are checked against the scanner by `tests/run-tests`. To add a rule, see [CONTRIBUTING.md](../../../../CONTRIBUTING.md).
