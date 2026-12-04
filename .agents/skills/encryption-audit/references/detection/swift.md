# Swift, Objective-C and iOS

Covers CryptoKit (`Insecure.MD5`, `P256.Signing`, `AES.GCM`), CommonCrypto (`CC_MD5`, `kCCAlgorithmDES`), the Keychain and Security framework, ATS in `Info.plist`, and Keychain accessibility flags. `MLKEM`/`MLDSA` names are caught by the common PQ rules.

**Files read:** `*.swift`, `*.m`, `*.mm`, `info.plist`

| Rule ID | Class | What it finds | Fix |
|---|---|---|---|
| `SW-HASH-WEAK` | WEAK | MD5/SHA-1. Broken hash | Use SHA256 from CryptoKit |
| `SW-CIPHER-WEAK` | WEAK | DES/RC4/ECB (CommonCrypto). Weak cipher or mode | Use AES.GCM or ChaChaPoly from CryptoKit |
| `SW-CRYPTOKIT-PK` | QUANTUM-VULNERABLE | Curve25519/P-256/P-384/P-521. Elliptic curve keys | Plan MLKEM/MLDSA from CryptoKit (check the minimum OS version) |
| `SW-SECKEY` | QUANTUM-VULNERABLE | RSA/EC (Security framework). Classical Keychain keys | Plan migration when the OS offers post-quantum keys |
| `SW-AEAD` | SAFE | AES-GCM / ChaChaPoly. Authenticated encryption | Keep |
| `SW-KEYCHAIN-ALWAYS` | WEAK | Keychain item readable when locked. Data protection is weak for this item | Use kSecAttrAccessibleWhenUnlockedThisDeviceOnly |
| `SW-ATS-OFF` | WEAK | App Transport Security off. Allows plain HTTP connections | Remove it and use HTTPS only |
| `SW-TLS-LEGACY` | WEAK | Legacy TLS version. Allows an old TLS version | Use TLS 1.2 or higher |

**Limits:** Which OS version supports which algorithm is not checked.

Rule IDs here are checked against the scanner by `tests/run-tests`. To add a rule, see [CONTRIBUTING.md](../../../../CONTRIBUTING.md).
