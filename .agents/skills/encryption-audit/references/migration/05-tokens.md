# 5. Tokens: JWT, JWKS and webhook signatures

Goal: make token and message signing keys easy to rotate, with an overlap, and ready for a new algorithm later.

Hard rules: no homemade token formats. Use a maintained JWT or JOSE library. Pin the allowed algorithms. Never accept `alg: none`.

## JWT and JWKS rotation

### Steps

1. **Pin algorithms on the verifier.** Pass an explicit allow-list, for example `algorithms=["ES256"]`. Never let the token header choose.
2. **Add a `kid` to every token you sign.** Look the key up by `kid`.
3. **Publish a JWKS** (`/.well-known/jwks.json`) with every currently accepted public key. For shared-secret `HS256`, move to an asymmetric algorithm if any other party verifies the token (a verifier of an HS256 token can also forge it).
4. **Rotate with overlap:**
   1. Create key B. Add it to the JWKS. Keep signing with key A.
   2. Wait longer than the longest cache time of any verifier (check partner docs and `Cache-Control`).
   3. Start signing with key B.
   4. Wait longer than the longest token lifetime.
   5. Remove key A from the JWKS.
5. **Keep tokens short-lived** (minutes to an hour) with refresh tokens. This keeps tokens at P4 priority.
6. **Prepare for a new algorithm.** The same overlap method works for adding a PQ or hybrid JOSE algorithm later (check the status of the IETF JOSE work on ML-DSA before adopting).

### Code patterns

```python
# Python (PyJWT): pin algorithms, pick the key by kid
import jwt
def verify(token, jwks_by_kid):
    kid = jwt.get_unverified_header(token)["kid"]       # header is only used to pick a key
    return jwt.decode(token, jwks_by_kid[kid], algorithms=["ES256"], audience="my-api")
```

```javascript
// Node.js (jose)
import { createRemoteJWKSet, jwtVerify } from 'jose';
const jwks = createRemoteJWKSet(new URL('https://id.example.invalid/.well-known/jwks.json'));
const { payload } = await jwtVerify(token, jwks, { algorithms: ['ES256'], audience: 'my-api' });
```

```java
// Java (Nimbus JOSE): restrict the expected JWS algorithm in the processor
JWSKeySelector<SecurityContext> selector =
    new JWSVerificationKeySelector<>(JWSAlgorithm.ES256, jwkSource);
```

## Webhook signatures (HMAC)

### Steps

1. Use HMAC-SHA256 (or better). Move off HMAC-SHA1 and HMAC-MD5.
2. **One secret per client**, not one shared secret for all partners.
3. **Overlap:** the sender signs with the new secret. The receiver accepts either the old or the new secret for an agreed period. Common pattern: send two signatures, one per secret.
4. **Include a timestamp** in the signed text and reject old ones (for example, 5 minutes) to stop replay.
5. **Compare in constant time.**

```python
import hmac, hashlib, time
def verify(body: bytes, ts: str, sig_hex: str, secrets: list) -> bool:
    if abs(time.time() - int(ts)) > 300:
        return False
    msg = ts.encode() + b"." + body
    return any(hmac.compare_digest(hmac.new(s, msg, hashlib.sha256).hexdigest(), sig_hex) for s in secrets)
```

```javascript
const crypto = require('node:crypto');
function verify(body, ts, sigHex, secrets) {
  if (Math.abs(Date.now() / 1000 - Number(ts)) > 300) return false;
  return secrets.some(s => {
    const mac = crypto.createHmac('sha256', s).update(`${ts}.${body}`).digest();
    const sig = Buffer.from(sigHex, 'hex');
    return sig.length === mac.length && crypto.timingSafeEqual(mac, sig);
  });
}
```

## Sessions and cookies

- `Secure`, `HttpOnly`, `SameSite` set. Session ids from a CSPRNG.
- Session signing secrets in a secret manager, with the same two-secret overlap.

## Tests

- A token with `alg: none` is rejected. A token signed with an algorithm outside the allow-list is rejected.
- A token signed with the old key still verifies during the overlap, and fails after the old key is removed.
- An expired token is rejected.
- A webhook with a stale timestamp, a wrong secret, or a changed body is rejected.
- A webhook signed with either secret is accepted during the overlap.

## Rollback

Put key A back in the JWKS, or set the signer back to key A. Because both are published during the overlap, nothing breaks.

## Vendor dependencies

- Hosted identity providers (OIDC): they own their signing keys and algorithms. You verify through their JWKS. Check their rotation and PQ plans.
- Webhook partners: they must accept two secrets, or you coordinate a cut-over time.
- API gateways may verify tokens for you. Update their config too.
