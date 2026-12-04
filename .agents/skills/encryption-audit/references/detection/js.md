# JavaScript and TypeScript

Covers `node:crypto` (`createHash`, `createSign`, `createECDH`, `generateKeyPair`, `publicEncrypt`), WebCrypto (`name: 'ECDSA'`, `RSA-OAEP`), `node-forge` and `node-rsa` calls, `bcrypt` and `argon2` imports, `scrypt` and `pbkdf2`, TLS options (`rejectUnauthorized`, `secureProtocol`) and cookie flags. `jsonwebtoken` and `jose` algorithm names are covered by the identity rules. `tweetnacl` and `libsodium` are covered by the common sodium rules.

**Files read:** `*.js`, `*.jsx`, `*.ts`, `*.tsx`, `*.mjs`, `*.cjs`

| Rule ID | Class | What it finds | Fix |
|---|---|---|---|
| `JS-RSA-ENCRYPT` | QUANTUM-VULNERABLE | RSA (encryption). RSA encryption or key wrapping | Plan hybrid or ML-KEM based key exchange |
| `JS-RSA-PKCS1-ENC` | WEAK | RSA PKCS#1 v1.5 encryption. PKCS#1 v1.5 encryption is open to padding oracle attacks | Use RSA-OAEP, then plan ML-KEM |
| `JS-CREATECIPHER` | WEAK | createCipher (no IV, key from MD5). Deprecated Node.js call that derives the key with one round of MD5 and uses no IV (removed in Node 22) | Use createCipheriv with AES-256-GCM, a random 12-byte nonce and a key from a KDF |
| `JS-RSA-SIGN` | QUANTUM-VULNERABLE | RSA. RSA keys or signatures | Plan ML-DSA or hybrid signatures for long-lived keys |
| `JS-ECDH` | QUANTUM-VULNERABLE | ECDH/X25519. Elliptic curve key exchange | Use hybrid X25519MLKEM768 where the stack allows |
| `JS-ECDSA` | QUANTUM-VULNERABLE | ECDSA/Ed25519. Elliptic curve signatures | Plan ML-DSA or hybrid signatures for long-lived keys |
| `JS-DH` | QUANTUM-VULNERABLE | Diffie-Hellman. Finite-field Diffie-Hellman | Use X25519 now and hybrid ML-KEM when possible |
| `JS-HASH-MD5` | WEAK | MD5. MD5 hash | Use SHA-256 (or SHA-3) |
| `JS-HASH-SHA1` | WEAK | SHA-1. SHA-1 hash | Use SHA-256 (or SHA-3) |
| `JS-PW-BCRYPT` | SAFE | bcrypt. bcrypt password hashing | Keep. Plan Argon2id for new code |
| `JS-PW-ARGON2` | SAFE | Argon2. Argon2 password hashing | Keep |
| `JS-PW-SCRYPT` | SAFE | scrypt. scrypt key derivation | Keep. Check the cost parameters |
| `JS-PW-PBKDF2` | SAFE | PBKDF2. PBKDF2 key derivation | Check hash and iteration count |
| `JS-TLS-VERIFY-OFF` | WEAK | TLS certificate checks off. Server certificate checking is turned off | Remove it. Trust a private CA with the ca option instead |
| `JS-TLS-LEGACY-METHOD` | WEAK | Legacy TLS method. Forces an old TLS version | Remove secureProtocol and set minVersion to TLSv1.2 or higher |
| `JS-COOKIE-INSECURE` | WEAK | Session cookie without Secure flag. Cookie can travel over plain HTTP | Set secure: true |

**Limits:** Aliased imports (for example `const h = crypto.createHash; h('md5')`) are not followed. Library versions come from the supply-chain rules.

Rule IDs here are checked against the scanner by `tests/run-tests`. To add a rule, see [CONTRIBUTING.md](../../../../CONTRIBUTING.md).
