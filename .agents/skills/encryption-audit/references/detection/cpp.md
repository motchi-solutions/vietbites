# C and C++

Covers OpenSSL and BoringSSL (`RSA_*`, `EVP_*`, `EC_KEY_*`, `SSL_CTX_*`), libsodium (common rules), mbedTLS (`mbedtls_*`) and wolfSSL (`wc_*`, `wolfSSLv23`).

**Files read:** `*.c`, `*.h`, `*.cc`, `*.cpp`, `*.hpp`, `*.cxx`

| Rule ID | Class | What it finds | Fix |
|---|---|---|---|
| `C-OPENSSL-RSA` | QUANTUM-VULNERABLE | RSA. RSA keys | Plan ML-DSA/ML-KEM (OpenSSL 3.5+) or hybrid |
| `C-RSA-PKCS1-ENC` | WEAK | RSA PKCS#1 v1.5 encryption. PKCS#1 v1.5 encryption is open to padding oracle attacks | Use RSA_PKCS1_OAEP_PADDING, then plan ML-KEM |
| `C-OPENSSL-EC` | QUANTUM-VULNERABLE | ECDSA/ECDH/DH. Classical public-key use | Plan ML-KEM/ML-DSA or hybrid |
| `C-HASH-WEAK` | WEAK | MD5/SHA-1. Broken hash | Use SHA-256 (or SHA-3) |
| `C-MBEDTLS-WOLF-PK` | QUANTUM-VULNERABLE | RSA/ECC/DH (mbedTLS, wolfSSL). Classical public-key use | Plan ML-KEM/ML-DSA (check library version) |
| `C-TLS-LEGACY` | WEAK | Legacy TLS method. Selects an old TLS version | Use TLS_method() and set the minimum to TLS1_2_VERSION |
| `C-TLS-MINPROTO-LEGACY` | WEAK | Legacy TLS minimum. Allows an old TLS version | Set the minimum to TLS1_2_VERSION |
| `C-TLS-VERIFY-OFF` | WEAK | TLS certificate checks off. Certificate checks are turned off | Use SSL_VERIFY_PEER |

**Limits:** Macros that hide the real call are not expanded.

Rule IDs here are checked against the scanner by `tests/run-tests`. To add a rule, see [CONTRIBUTING.md](../../../../CONTRIBUTING.md).
