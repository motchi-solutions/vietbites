# Python

Covers `hashlib`, `cryptography` (`rsa.`, `ec.`, `dh.`, `X25519PrivateKey`), PyCryptodome (`RSA.generate`, `MD5.new`, `PKCS1_OAEP`), the `ssl` module, `requests` `verify=False`, `paramiko`, `passlib` and `bcrypt`/`argon2`. `PyJWT` is covered by the identity rules.

**Files read:** `*.py`

| Rule ID | Class | What it finds | Fix |
|---|---|---|---|
| `PY-RSA-KEY` | QUANTUM-VULNERABLE | RSA. RSA keys or signatures | Plan ML-DSA or hybrid for signatures, ML-KEM or hybrid for key exchange |
| `PY-RSA-OAEP` | QUANTUM-VULNERABLE | RSA-OAEP. RSA encryption | Plan hybrid or ML-KEM |
| `PY-EC-KEY` | QUANTUM-VULNERABLE | ECDSA. Elliptic curve signatures | Plan ML-DSA or hybrid for long-lived keys |
| `PY-ECDH` | QUANTUM-VULNERABLE | ECDH/X25519. Elliptic curve key exchange | Use hybrid X25519MLKEM768 where the stack allows |
| `PY-ED25519` | QUANTUM-VULNERABLE | Ed25519. Ed25519 signatures | Plan ML-DSA or hybrid for long-lived keys |
| `PY-DH` | QUANTUM-VULNERABLE | Diffie-Hellman. Finite-field Diffie-Hellman | Use X25519 now and hybrid ML-KEM when possible |
| `PY-HASH-MD5` | WEAK | MD5. MD5 hash | Use SHA-256 (or SHA-3) |
| `PY-HASH-SHA1` | WEAK | SHA-1. SHA-1 hash | Use SHA-256 (or SHA-3) |
| `PY-SSL-LEGACY` | WEAK | Legacy TLS method. Forces or allows an old TLS version | Use ssl.create_default_context() and set minimum_version to TLSv1_2 or higher |
| `PY-TLS-VERIFY-OFF` | WEAK | TLS certificate checks off. Server certificate checking is turned off | Remove it. Trust a private CA with a CA bundle instead |
| `PY-PARAMIKO` | QUANTUM-VULNERABLE | SSH key (paramiko). SSH key use | Use Ed25519 now. Plan hybrid PQ SSH key exchange on the server side |
| `PY-PARAMIKO-AUTOADD` | WEAK | SSH host keys not checked. Accepts any SSH host key | Use RejectPolicy and a known_hosts file |
| `PY-PW-BCRYPT` | SAFE | bcrypt. bcrypt password hashing | Keep. Plan Argon2id for new code |
| `PY-PW-ARGON2` | SAFE | Argon2. Argon2 password hashing | Keep |
| `PY-PW-PBKDF2` | SAFE | PBKDF2. PBKDF2 key derivation | Check hash and iteration count |
| `PY-PW-WEAKHASH` | WEAK | Weak password scheme. A weak password hashing scheme | Migrate to Argon2id with rehash-on-login |
| `PY-FERNET` | SAFE | Fernet (AES-128-CBC + HMAC). Authenticated symmetric encryption | Keep |

**Limits:** Dynamic names (`getattr(hashlib, name)`) are not followed.

Rule IDs here are checked against the scanner by `tests/run-tests`. To add a rule, see [CONTRIBUTING.md](../../../../CONTRIBUTING.md).
