# 1. Fix weak crypto

Use for every **WEAK** finding. Do this first. It is the lowest-risk, highest-value work.

Hard rules: no homemade crypto. Use the maintained library already in the project, or the language's standard library. Every changed behaviour gets a test. Do not replace AES-256 or SHA-2.

## Steps

1. Group the WEAK findings by fix type: hashes, ciphers and modes, IV/nonce, random numbers, TLS minimums and verification, hardcoded keys.
2. One commit per fix type (see [git-safety.md](../git-safety.md)).
3. For each fix: change the code, add or update a test, run the project's tests **only inside an enforced sandbox** (see [full-audit/README.md](../full-audit/README.md)). If you cannot sandbox, tell the user the exact command and let them run it.
4. For data already stored with the weak algorithm, add a read path for old data and a re-write path (see the "old data" notes).

## Hashes (MD5, SHA-1)

Is it a security use (signature, password, token, integrity against an attacker) or a non-security use (cache key, ETag)? Replace security uses with SHA-256. For non-security uses, SHA-256 is still the simple choice. Mark a deliberate non-security use in a comment rather than leaving it flagged.

| Language | Before | After |
|---|---|---|
| JavaScript | `createHash('md5')` | `createHash('sha256')` |
| Python | `hashlib.md5(data)` | `hashlib.sha256(data)` |
| Go | `import "crypto/md5"` | `import "crypto/sha256"`, `sha256.Sum256(data)` |
| Java | `MessageDigest.getInstance("MD5")` | `MessageDigest.getInstance("SHA-256")` |
| C# | `MD5.Create()` | `SHA256.Create()` or `SHA256.HashData(bytes)` |
| PHP | `md5($x)` | `hash('sha256', $x)` |

Old data: stored hashes cannot be converted without the input. Keep verifying the old hash, and write the new one the next time the input is seen.

## Passwords hashed with a fast hash

Go to [06-passwords-and-secrets.md](06-passwords-and-secrets.md). Do not just swap MD5 for SHA-256.

## Ciphers and modes (DES, 3DES, RC4, AES-ECB, unauthenticated CBC)

Move to AES-256-GCM, or ChaCha20-Poly1305 where AES hardware is missing. Use the library's AEAD API.

```python
# Python (cryptography)
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
import os
def encrypt(key: bytes, plaintext: bytes, aad: bytes = b"") -> bytes:
    nonce = os.urandom(12)                     # new random nonce every time
    return b"\x01" + nonce + AESGCM(key).encrypt(nonce, plaintext, aad)   # \x01 = format version
def decrypt(key: bytes, blob: bytes, aad: bytes = b"") -> bytes:
    version, nonce, ct = blob[0], blob[1:13], blob[13:]
    assert version == 1
    return AESGCM(key).decrypt(nonce, ct, aad)
```

```javascript
// Node.js
const crypto = require('node:crypto');
function encrypt(key, plaintext) {                    // key: 32-byte Buffer
  const iv = crypto.randomBytes(12);
  const c = crypto.createCipheriv('aes-256-gcm', key, iv);
  const ct = Buffer.concat([c.update(plaintext), c.final()]);
  return Buffer.concat([Buffer.from([1]), iv, c.getAuthTag(), ct]);
}
```

```java
// Java
Cipher c = Cipher.getInstance("AES/GCM/NoPadding");
byte[] iv = new byte[12]; new SecureRandom().nextBytes(iv);
c.init(Cipher.ENCRYPT_MODE, key, new GCMParameterSpec(128, iv));
byte[] ct = c.doFinal(plaintext);
```

```go
// Go
block, _ := aes.NewCipher(key)          // 32-byte key
gcm, _ := cipher.NewGCM(block)
nonce := make([]byte, gcm.NonceSize()); _, _ = rand.Read(nonce) // crypto/rand
out := gcm.Seal(nonce, nonce, plaintext, nil)
```

Old data: ciphertexts need a version byte or header (see [02-crypto-agility.md](02-crypto-agility.md)). Write a reader that handles the old format and the new one. Re-encrypt in a background job, then remove the old reader later.

## IVs and nonces

- Generate a new random IV or nonce for every message. Never a constant, never zeros.
- For GCM, a repeated nonce under one key is a disaster. If you encrypt more than about 2^32 messages under one key with random 96-bit nonces, rotate the key or use a nonce-misuse-resistant scheme (check the limit in your library's documentation).
- Store the IV with the ciphertext. It is not secret.

## Random numbers

| Language | Use |
|---|---|
| JavaScript | `crypto.randomBytes`, `crypto.randomUUID`, `crypto.getRandomValues` |
| Python | `secrets.token_bytes`, `secrets.token_urlsafe`, `os.urandom` |
| Java/Kotlin | `SecureRandom` |
| C# | `RandomNumberGenerator` |
| Go | `crypto/rand` |
| PHP | `random_bytes`, `random_int` |
| Ruby | `SecureRandom` |
| C | `getrandom`, `RAND_bytes`, `arc4random_buf` |
| Dart | `Random.secure()` |

Existing tokens made with a weak generator are guessable. Expire them (see [05-tokens.md](05-tokens.md)).

## TLS minimums and verification

- Set the minimum to TLS 1.2. Use TLS 1.3 where every client supports it.
- Remove `rejectUnauthorized: false`, `verify=False`, `InsecureSkipVerify` and similar. If a private CA is the reason, add that CA to the trust store, or pass it as the CA bundle.
- Remove RC4, 3DES, DES, MD5, NULL, EXPORT and anonymous suites from cipher lists.
- Database `sslmode=disable|allow|prefer` becomes `verify-full`. Mount the CA file.

## Hardcoded keys

1. Treat the key as exposed. Plan to rotate it.
2. Move the value to a secret manager or KMS. Read it at start-up from the environment or the manager.
3. Rotate: create a new key, deploy the code that reads it, retire the old one. Do not just move the old value.
4. Check git history. If the value was committed, history still has it. Tell the user. Do not rewrite history yourself.

## Tests

- A test per fix: the new algorithm is used, and the weak input is rejected (for example, a TLS client config with minimum 1.0 fails a config check).
- A test that old data still reads.

## Rollback

Each fix is its own commit, so revert that commit. For stored data, keep the old reader until the new format is verified in production.

## Vendor dependencies

None for code fixes. TLS minimums on managed load balancers or CDNs depend on the vendor's policy list (see [03-hybrid-pq-tls.md](03-hybrid-pq-tls.md)).
