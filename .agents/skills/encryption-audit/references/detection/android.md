# Android

Covers the Android Keystore (`KeyProperties.KEY_ALGORITHM_*`, `BLOCK_MODE_ECB`), Google Tink key templates, and cleartext-traffic flags in `AndroidManifest.xml` and `network_security_config.xml`. These run on Java and Kotlin files and the two XML files.

**Files read:** `*.java`, `*.kt`, `*.kts`, `*.scala`, `androidmanifest.xml`, `network_security_config*.xml`

| Rule ID | Class | What it finds | Fix |
|---|---|---|---|
| `ANDROID-KEYSTORE-KEY` | QUANTUM-VULNERABLE | RSA/EC (Android Keystore). Hardware-backed classical key | Plan migration when Keystore supports PQ |
| `ANDROID-ECB` | WEAK | ECB mode (Android Keystore). ECB mode leaks patterns | Use BLOCK_MODE_GCM |
| `ANDROID-TINK-AEAD` | SAFE | Tink AEAD. Authenticated encryption via Tink | Keep |
| `ANDROID-TINK-SIGN` | QUANTUM-VULNERABLE | Tink classical public-key. Classical signatures or ECIES | Plan PQ templates when Tink supports them |
| `ANDROID-CLEARTEXT` | WEAK | Cleartext traffic allowed. App allows plain HTTP | Set it to false |

**Limits:** Tink keyset files (JSON) are not read.

Rule IDs here are checked against the scanner by `tests/run-tests`. To add a rule, see [CONTRIBUTING.md](../../../../CONTRIBUTING.md).
