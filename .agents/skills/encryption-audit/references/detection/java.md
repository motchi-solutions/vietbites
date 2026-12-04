# Java and Kotlin

Covers the JCA/JCE (`Cipher.getInstance`, `KeyPairGenerator`, `Signature`, `KeyAgreement`, `MessageDigest`), `SSLContext`, trust-all helpers, Spring Security password encoders and Spring Boot TLS properties, and the BouncyCastle provider. Kotlin and Scala use the same rules.

**Files read:** `*.java`, `*.kt`, `*.kts`, `*.scala`, `*.properties`, `*.yml`, `*.yaml`

| Rule ID | Class | What it finds | Fix |
|---|---|---|---|
| `JAVA-CIPHER-AES-DEFAULT` | WEAK | AES (default mode is ECB). Plain "AES" selects ECB mode in the JDK | Use AES/GCM/NoPadding |
| `JAVA-RSA-PKCS1` | WEAK | RSA PKCS#1 v1.5 encryption. PKCS#1 v1.5 encryption is open to padding oracle attacks (plain "RSA" uses it) | Use RSA/ECB/OAEPWithSHA-256AndMGF1Padding, then plan ML-KEM |
| `JAVA-RSA-OAEP` | QUANTUM-VULNERABLE | RSA-OAEP. RSA encryption | Plan hybrid or ML-KEM |
| `JAVA-KEYPAIRGEN` | QUANTUM-VULNERABLE | RSA/EC/DH key pair. Classical public-key pair | Plan ML-DSA or ML-KEM (or hybrid) |
| `JAVA-DSA` | WEAK | DSA. DSA is no longer approved for new signatures | Use ECDSA or Ed25519 now, ML-DSA later |
| `JAVA-SIG-WEAK` | WEAK | Signature with MD5/SHA-1. Signature uses a broken hash | Use SHA256withRSA, SHA256withECDSA or Ed25519 |
| `JAVA-SIG` | QUANTUM-VULNERABLE | RSA/ECDSA/EdDSA signature. Classical signature | Plan ML-DSA or hybrid |
| `JAVA-KEYAGREEMENT` | QUANTUM-VULNERABLE | DH/ECDH/X25519. Classical key agreement | Plan ML-KEM or hybrid |
| `JAVA-MD-WEAK` | WEAK | MD5/SHA-1. Broken hash | Use SHA-256 (or SHA-3) |
| `JAVA-TLS-LEGACY` | WEAK | Legacy TLS version. Allows an old TLS version | Use TLSv1.3 (or TLSv1.2 as a minimum) |
| `JAVA-TLS-VERIFY-OFF` | WEAK | TLS certificate checks off. Certificate or hostname checks are turned off | Remove it. Trust a private CA in a trust store instead |
| `JAVA-TRUSTALL-MANAGER` | WEAK | Trust-all TLS manager. A trust manager that accepts every certificate | Remove it. Trust a private CA in the trust store instead |
| `JAVA-SPRING-PW-SAFE` | SAFE | Spring password encoder. Strong password hashing | Keep. Plan Argon2id |
| `JAVA-SPRING-PW-WEAK` | WEAK | Weak Spring password encoder. Weak or plain password storage | Move to Argon2id with rehash-on-login |
| `JAVA-SPRING-TLS-PROPS` | WEAK | Spring TLS protocols. Spring Boot TLS protocol list | Allow only TLSv1.2 and TLSv1.3 |
| `JAVA-BOUNCYCASTLE` | UNKNOWN | BouncyCastle provider. BouncyCastle is registered. Algorithms are named in other findings | Keep BouncyCastle current. Use its ML-KEM/ML-DSA support for PQ work |

**Limits:** Transformation strings built at run time are not followed. Provider-specific names (BouncyCastle `PQC` classes) are caught by the common PQ rules.

Rule IDs here are checked against the scanner by `tests/run-tests`. To add a rule, see [CONTRIBUTING.md](../../../../CONTRIBUTING.md).
