# PHP

Covers `openssl_*` functions, `sodium_*`, `password_hash`, `md5()`/`sha1()`, the removed `mcrypt_*`, and cURL and stream TLS options.

**Files read:** `*.php`

| Rule ID | Class | What it finds | Fix |
|---|---|---|---|
| `PHP-OPENSSL-PKEY` | QUANTUM-VULNERABLE | RSA/EC (openssl_*). Classical public-key use | Plan ML-DSA/ML-KEM or hybrid |
| `PHP-PKCS1-ENC` | WEAK | RSA PKCS#1 v1.5 encryption. PKCS#1 v1.5 encryption is open to padding oracle attacks | Use OPENSSL_PKCS1_OAEP_PADDING, then plan ML-KEM |
| `PHP-HASH-WEAK` | WEAK | MD5/SHA-1. Broken hash | Use hash('sha256', ...) |
| `PHP-MCRYPT` | WEAK | mcrypt. The mcrypt extension is removed from PHP | Use sodium or openssl with AES-256-GCM |
| `PHP-PW-HASH` | SAFE | password_hash. PHP password hashing (bcrypt or Argon2) | Keep. Prefer PASSWORD_ARGON2ID |
| `PHP-SODIUM-PWHASH` | SAFE | Argon2 (sodium). Argon2 password hashing | Keep |
| `PHP-TLS-VERIFY-OFF` | WEAK | TLS certificate checks off. Certificate checks are turned off | Remove it |
| `PHP-TLS-LEGACY` | WEAK | Legacy TLS version. Allows an old TLS version | Use TLS 1.2 or 1.3 |

**Limits:** `openssl_encrypt` algorithm strings are matched by the common rules.

Rule IDs here are checked against the scanner by `tests/run-tests`. To add a rule, see [CONTRIBUTING.md](../../../../CONTRIBUTING.md).
