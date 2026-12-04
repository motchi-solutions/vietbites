# Identity and tokens

Covers JWT/JWS algorithm names (`HS256`, `RS256`, `ES256`, `EdDSA`, `none`), disabled signature checks, JWKS and OIDC endpoints, SAML signature algorithms, WebAuthn credential parameters, webhook HMAC (`X-Hub-Signature`, `createHmac`), and session cookie flags.

**Files read:** `*.js`, `*.jsx`, `*.ts`, `*.tsx`, `*.mjs`, `*.cjs`, `*.py`, `*.go`, `*.java`, `*.kt`, `*.kts`, `*.scala`, `*.cs`, `*.vb`, `*.rs`, `*.c`, `*.h`, `*.cc`, `*.cpp`, `*.hpp`, `*.cxx`, `*.php`, `*.rb`, `*.swift`, `*.m`, `*.mm`, `*.dart`, `*.conf`, `*.cfg`, `*.cnf`, `*.ini`, `*.toml`, `*.properties`, `*.yaml`, `*.yml`, `*.json`, `*.hcl`, `*.env.example`, `caddyfile`, `haproxy.cfg` ...

| Rule ID | Class | What it finds | Fix |
|---|---|---|---|
| `ID-JWT-NONE` | WEAK | JWT alg=none. Accepts unsigned tokens | Reject alg=none. Pin the allowed algorithms |
| `ID-DJANGO-WEAK-HASHER` | WEAK | Django weak password hasher. A fast or unsalted password hasher is enabled | Use Argon2PasswordHasher (or PBKDF2 with the default iterations) and keep the old hasher last so old hashes upgrade on login |
| `ID-JWT-VERIFY-OFF` | WEAK | JWT signature not verified. Token signatures are not checked | Always verify the signature |
| `ID-JWT-HMAC` | SAFE | JWT HMAC (HS256/384/512). Shared-secret token signing | Keep. Use a long random secret. Use asymmetric keys if other parties verify |
| `ID-JWT-ASYM` | QUANTUM-VULNERABLE | JWT RSA/ECDSA/EdDSA. Asymmetric token signing | Short-lived tokens are low priority. Plan ML-DSA tokens when libraries support them |
| `ID-JWKS` | UNKNOWN | JWKS endpoint. Public keys for token checks are published here | Check that the key set holds two keys with kid values during rotation |
| `ID-OIDC` | UNKNOWN | OIDC provider. Sign-in with an OIDC provider. The provider controls the token keys | Check how the provider rotates keys and when it offers PQ signatures |
| `ID-SAML-SHA1` | WEAK | SAML SHA-1 signature. SAML signature or digest uses SHA-1 | Use rsa-sha256 or better |
| `ID-SAML-SHA2` | QUANTUM-VULNERABLE | SAML RSA/ECDSA signature. SAML signature with classical keys | Plan hybrid or PQ signatures when your IdP and SP support them |
| `ID-WEBAUTHN` | QUANTUM-VULNERABLE | WebAuthn / passkeys. Passkeys use ES256/EdDSA/RS256 credentials | Keep. Passkey signatures are per-login. Watch for PQ WebAuthn support |
| `ID-HMAC-SHA256` | SAFE | HMAC-SHA256. HMAC with SHA-256 (webhook or message signing) | Keep. Use per-client secrets and allow two secrets during rotation |
| `ID-HMAC-SHA1` | UNKNOWN | HMAC-SHA1. HMAC with SHA-1. Not known to be broken as an HMAC, but a legacy choice | Move to HMAC-SHA256 with an overlap period |
| `ID-HMAC-MD5` | WEAK | HMAC-MD5. HMAC with MD5 | Move to HMAC-SHA256 |
| `ID-COOKIE-INSECURE` | WEAK | Session cookie without Secure flag. Cookie can travel over plain HTTP | Set it to true |

**Limits:** Whether a JWKS has two keys with `kid` during rotation cannot be seen from code. The finding says what to check.

Rule IDs here are checked against the scanner by `tests/run-tests`. To add a rule, see [CONTRIBUTING.md](../../../../CONTRIBUTING.md).
