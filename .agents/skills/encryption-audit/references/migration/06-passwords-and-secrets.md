# 6. Passwords and secrets

Goal: store passwords with **Argon2id** and upgrade old hashes without forcing a reset. Move secrets out of code into a secret manager.

Hard rules: use a maintained library. Never write your own hash loop. Never log passwords or hashes. Never email or print a stored secret.

## Passwords: move to Argon2id with rehash-on-login

Argon2id is the usual first choice. bcrypt and scrypt are acceptable and not WEAK. Do not downgrade an existing good hash just to change the name. PBKDF2-HMAC-SHA256 with a high iteration count is acceptable where FIPS rules require it (OWASP: PBKDF2-HMAC-SHA256 with 600,000 iterations, checked 2026-12-03).

### Steps

1. **Add a column or prefix** that tells you which scheme made each hash. Most libraries use a self-describing string (`$argon2id$...`, `$2b$...`). If the old data is a bare hex digest, mark it (a `hash_scheme` column).
2. **On login:** verify with the old scheme if the stored hash is old. If it matches, **rehash with Argon2id and store the new hash** in the same request.
3. **Keep the old verifier** until the number of old hashes is small. Count them (`SELECT COUNT(*) ... WHERE scheme='md5'`).
4. **Wrap old hashes (optional, for dormant accounts):** compute `argon2id(old_hash)` and store it, so the weak hash is no longer on disk. Mark the scheme as `wrapped-md5`. On login, compute the old hash first, then Argon2id of that. Then rehash with the plain Argon2id.
5. **Parameters:** choose cost so one hash takes about 100 to 500 ms on your server, with at least the minimum from the library docs or OWASP (see the OWASP Password Storage Cheat Sheet). Store the parameters in the hash string so you can raise them later (rehash if parameters are below the current setting).
6. **Never** try to "decrypt" or "convert" passwords offline. It cannot be done.

### Code patterns

```python
# Python (argon2-cffi)
from argon2 import PasswordHasher
ph = PasswordHasher()                          # sensible defaults
def login(user, password):
    if user.hash.startswith("$argon2id$"):
        ph.verify(user.hash, password)
        if ph.check_needs_rehash(user.hash):
            user.hash = ph.hash(password)
    else:                                       # legacy scheme
        if not legacy_verify(user.hash, password):
            raise AuthError()
        user.hash = ph.hash(password)           # upgrade on success
    save(user)
```

```javascript
// Node.js (argon2)
const argon2 = require('argon2');
async function login(user, password) {
  if (user.hash.startsWith('$argon2id$')) {
    if (!(await argon2.verify(user.hash, password))) throw new Error('bad login');
    if (argon2.needsRehash(user.hash)) user.hash = await argon2.hash(password, { type: argon2.argon2id });
  } else {
    if (!legacyVerify(user.hash, password)) throw new Error('bad login');
    user.hash = await argon2.hash(password, { type: argon2.argon2id });
  }
  await save(user);
}
```

```php
// PHP
if (password_verify($pw, $row['hash'])) {
    if (password_needs_rehash($row['hash'], PASSWORD_ARGON2ID)) {
        $new = password_hash($pw, PASSWORD_ARGON2ID);   // then save $new
    }
}
```

```java
// Java (Spring Security): delegating encoder keeps old schemes readable and writes the new one
PasswordEncoder enc = PasswordEncoderFactories.createDelegatingPasswordEncoder();
// store with prefix {argon2@SpringSecurity_v5_8}; upgradeEncoding() tells you when to rehash (check the id for your version)
```

## Secrets (API keys, signing secrets, database passwords)

1. Move each hardcoded secret to a secret manager (cloud secret store, Vault) or at least to an environment variable fed by one.
2. **Rotate** every secret that was ever in the repo or in logs.
3. Grant least privilege: each service reads only its own secrets.
4. Give each secret an owner and a rotation period.
5. Turn on secret scanning in your platform if available.
6. Do not put secrets in container images or in CI logs.

## Tests

- New passwords are stored as Argon2id.
- A legacy hash logs in and is replaced by an Argon2id hash.
- A wrong password fails for both old and new schemes.
- A hash with old parameters is upgraded.
- A scan or unit test that no source file holds a literal secret (use the staged secret check).

## Rollback

Because the old verifier stays in place, you can switch the writer back to the old scheme (not advised). Do not delete the old verifier until old hashes are gone. Do not delete users' old hashes without a wrapped replacement.

## Vendor dependencies

- Hosted identity providers (Auth0, Cognito, and so on) set the hash for you. Check their docs. You may only be able to change the work factor.
- Secret managers: pick the one your platform provides, and check which KMS key type protects it.
