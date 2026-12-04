# Random number generators

Flags non-cryptographic random number generators. To limit noise, a rule fires only when the same line, or one of the 3 lines before it, holds a security word such as token, secret, key, password, nonce, salt, session, otp, csrf, auth or sign. Go's `math/rand` import is reported at Low confidence because the use is not visible from the import.

**Files read:** `*.js`, `*.jsx`, `*.ts`, `*.tsx`, `*.mjs`, `*.cjs`, `*.py`, `*.go`, `*.java`, `*.kt`, `*.kts`, `*.scala`, `*.cs`, `*.vb`, `*.php`, `*.rb`, `*.c`, `*.h`, `*.cc`, `*.cpp`, `*.hpp`, `*.cxx`, `*.swift`, `*.m`, `*.mm`, `*.rs`, `*.dart`

| Rule ID | Class | What it finds | Fix |
|---|---|---|---|
| `RNG-JS-MATHRANDOM` | WEAK | Math.random. Non-cryptographic random numbers near security words | Use crypto.randomBytes / crypto.getRandomValues / crypto.randomUUID |
| `RNG-PY-RANDOM` | WEAK | Python random. Non-cryptographic random numbers near security words | Use the secrets module or os.urandom |
| `RNG-GO-MATHRAND` | UNKNOWN | math/rand. Imports math/rand. Fine for non-security use | If used for keys, tokens or nonces, switch to crypto/rand |
| `RNG-GO-MATHRAND-CALL` | WEAK | math/rand call. Non-cryptographic random numbers near security words | Use crypto/rand |
| `RNG-JAVA-RANDOM` | WEAK | java.util.Random. Non-cryptographic random numbers near security words | Use SecureRandom |
| `RNG-CS-RANDOM` | WEAK | System.Random. Non-cryptographic random numbers near security words | Use RandomNumberGenerator |
| `RNG-PHP-RAND` | WEAK | PHP rand/mt_rand. Non-cryptographic random numbers near security words | Use random_bytes / random_int |
| `RNG-RB-RAND` | WEAK | Ruby rand. Non-cryptographic random numbers near security words | Use SecureRandom |
| `RNG-C-RAND` | WEAK | C rand(). Non-cryptographic random numbers near security words | Use getrandom, RAND_bytes, SecRandomCopyBytes or arc4random |
| `RNG-RS-FASTRAND` | WEAK | Non-crypto Rust RNG. Non-cryptographic random numbers near security words | Use OsRng or rand::rngs::StdRng seeded from OsRng |
| `RNG-DART-RANDOM` | WEAK | dart:math Random. Non-cryptographic random numbers near security words | Use Random.secure() |

**Limits:** A generator used for security on a line with none of those words is missed. A generator used only for non-security use on a line with one of those words is reported (Medium confidence). A person should confirm.

Rule IDs here are checked against the scanner by `tests/run-tests`. To add a rule, see [CONTRIBUTING.md](../../../../CONTRIBUTING.md).
