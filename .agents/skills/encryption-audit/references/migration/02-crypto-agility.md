# 2. Crypto agility

Goal: change an algorithm or a key later by changing config, not code, and without a flag day. Do this before migrating to post-quantum algorithms. It makes every later step safer.

## What agility means here

| Property | Meaning |
|---|---|
| Algorithms in config | The algorithm name and parameters come from a config value or a key record, not a string literal in 40 places. |
| Versioned ciphertext | Every stored ciphertext, signature or hash carries an algorithm or version tag, so old and new can live together. |
| Two keys at once | Verifiers accept the old and the new key during a change (JWKS with `kid`). |
| Multi-CA trust | Clients trust the old and the new CA during CA rotation. |
| One wrapper | The app calls one small crypto module. Only that module names algorithms. |

## Steps

1. **Wrap.** Create one module (`crypto_service`) with functions such as `encrypt`, `decrypt`, `sign`, `verify`, `hash_password`. Move calls to it, one area at a time. Keep behaviour the same. Add tests first.
2. **Name the algorithm in config.** Example (YAML):
   ```yaml
   crypto:
     data_encryption:
       current: aes-256-gcm-v1
       accepted: [aes-256-gcm-v1]
     token_signing:
       current_kid: 2026-12
       accepted_kids: [2026-12, 2026-06]
   ```
3. **Add a version tag to every new ciphertext.** One leading byte, or a prefix such as `v1:`. The decrypt function reads the tag and picks the algorithm. Unknown tag means a clear error, not a guess.
4. **Add key ids.** Each key has an id (`kid`). Store the `kid` next to each ciphertext or signature. Look keys up by id.
5. **Accept two, write one.** Verifiers accept every id in `accepted`. Writers use `current`. Changing algorithms is then: add the new one to `accepted`, deploy, set `current`, wait, drop the old one from `accepted`.
6. **Publish keys as a set.** For tokens, serve a JWKS with all accepted public keys (see [05-tokens.md](05-tokens.md)).
7. **Trust two CAs while rotating.** Add the new CA to every trust store first, then switch issuance, then remove the old CA after the last certificate it issued has expired (see [04-signatures-and-pki.md](04-signatures-and-pki.md)).

## Code pattern: versioned envelope

```python
# Python
ALGS = {1: ("aes-256-gcm", decrypt_aes_gcm), 2: ("aes-256-gcm+kdf2", decrypt_v2)}
def open_envelope(blob, keyring):
    version, kid, body = blob[0], blob[1:5], blob[5:]
    name, fn = ALGS[version]                  # KeyError -> unknown version
    return fn(keyring.get(kid), body)
```

```go
// Go
type Envelope struct { V uint8; KID [4]byte; Body []byte }
func Open(e Envelope, ring Keyring) ([]byte, error) {
    switch e.V {
    case 1: return openV1(ring.Get(e.KID), e.Body)
    case 2: return openV2(ring.Get(e.KID), e.Body)
    default: return nil, fmt.Errorf("unknown envelope version %d", e.V)
    }
}
```

## Tests

- Round trip for each accepted version.
- A ciphertext written under the old version still opens after the new version becomes `current`.
- An unknown version or key id fails with a clear error (no fallback to a weaker algorithm).
- Config that sets a weak algorithm as `current` is rejected at start-up.

## Rollback

Set `current` back to the old value. Because both versions are accepted, no data is lost. Keep the new reader.

## Vendor dependencies

- Managed KMS: key type cannot change in place. Make a new key and re-encrypt, so store the key id with the data.
- Partners that verify your signatures need to accept two keys. Ask them first.
- Hosted identity providers publish their own JWKS. You cannot change their algorithm. Track their roadmap.
