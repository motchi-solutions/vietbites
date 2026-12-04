# Dart and Flutter

Covers `package:crypto` (`md5.convert`), `pointycastle`, `package:cryptography`, `badCertificateCallback` and `FlutterSecureStorage`.

**Files read:** `*.dart`

| Rule ID | Class | What it finds | Fix |
|---|---|---|---|
| `DART-HASH-WEAK` | WEAK | MD5/SHA-1. Broken hash | Use sha256 |
| `DART-PK` | QUANTUM-VULNERABLE | RSA/EC (Dart). Classical public-key use | Plan ML-DSA/ML-KEM when packages support them |
| `DART-TLS-VERIFY-OFF` | WEAK | TLS certificate checks off. Certificate checks are turned off | Remove it. Pin or trust a private CA |
| `DART-SECURE-STORAGE` | UNKNOWN | Platform secure storage. Uses Keychain or Keystore through a plugin | Check which accessibility options are set |

**Limits:** Platform channel code is covered by the Swift and Android rules.

Rule IDs here are checked against the scanner by `tests/run-tests`. To add a rule, see [CONTRIBUTING.md](../../../../CONTRIBUTING.md).
