# 4. Signatures and PKI

Goal: shorten the life of CA and signing keys now, and move to ML-DSA (FIPS 204) or hybrid certificates once the toolchain and the clients support them.

Hard rule: no pure post-quantum signature chain unless the user insists. Public web clients do not trust PQ-only certificates today (check the CA/Browser Forum and browser status). Use a hybrid or composite approach where your toolchain allows it, and keep a classical chain.

## Why signatures are less urgent than key exchange

An attacker cannot go back in time and forge a signature that was already checked. The risk is a *future* forgery with a key that is still trusted. So: **short lifetimes now** reduce the exposure window. **Algorithm change** comes when the ecosystem is ready.

## Steps

1. **Inventory** every CA, intermediate, code-signing key, SSH host key and CI signing identity from the scan (P3).
2. **Shorten lifetimes** (works today, no PQ needed):
   - Leaf certificates: 90 days or less where automation allows (ACME). Public CAs are moving to shorter limits (check the current CA/Browser Forum schedule).
   - Intermediate CAs: a few years, not decades.
   - Internal roots: plan a rotation, with overlap.
   - Prefer keyless or short-lived signing in CI (Sigstore, OIDC-issued certificates).
3. **Automate renewal** (ACME, cert-manager, cloud CA) so a short life does not cause outages.
4. **Make trust agile.** Be able to trust two roots at once (see [02-crypto-agility.md](02-crypto-agility.md)).
5. **Pilot PQ in a private PKI first**, where you control every client:
   - OpenSSL 3.5+ can create ML-DSA keys and certificates (see the commands in the OpenSSL 3.5 documentation).
   - AWS Private CA reports ML-DSA support. AWS KMS has ML-DSA signing keys. Google Cloud KMS lists ML-DSA and SLH-DSA. Microsoft AD CS was reported to issue ML-DSA certificates (a third-party report, not checked). See the standards file for sources.
6. **Code and firmware signing:** CNSA 2.0 names LMS/XMSS and ML-DSA-87 for signing (from secondary sources, see the standards file). Use the vendor's tools. Do not write your own.
7. **Cut over per trust domain**, not all at once.

## Code and config patterns

```yaml
# cert-manager: shorter lifetime, renewal before expiry, ECDSA now
apiVersion: cert-manager.io/v1
kind: Certificate
spec:
  duration: 2160h      # 90 days
  renewBefore: 720h    # renew 30 days early
  privateKey:
    algorithm: ECDSA
    size: 256
    rotationPolicy: Always
```

```hcl
# Terraform: short-lived leaf from a private CA (adapt to your provider)
resource "tls_locally_signed_cert" "leaf" {
  validity_period_hours = 2160
  allowed_uses          = ["server_auth"]
}
```

```
# OpenSSL 3.5+: make an ML-DSA key pair for a test CA (check the docs for your version)
openssl genpkey -algorithm ML-DSA-65 -out testca.key
```
(Write the key to a temporary folder. Never commit it.)

## Tests

- A test or check that no leaf certificate in config has validity above your limit.
- A test that the client trusts both the old and the new root during overlap.
- A test that verification **fails** for an expired certificate and for a certificate from an untrusted CA.
- For code signing: a test that the verifier accepts the old and the new signature format during overlap.

## Rollback

Keep the old CA certificate in the trust stores until all certificates it issued have expired or been replaced. To roll back, issue from the old CA again. **Never revoke a CA yourself** (see [../live-actions.md](../live-actions.md): that is a human step).

## Vendor dependencies

- Public CAs control certificate lifetimes and PQ availability.
- Browsers and OS vendors control which roots and algorithms clients trust.
- Cloud CA and KMS vendors control the key types you can create.
- Mesh and device vendors control how fast internal clients can adopt new algorithms.
