# 7. Data at rest

Goal: **confirm** that stored data uses AES-256 in an authenticated mode, and that KMS key specs are right. **Do not replace what is already safe.**

AES-256 and SHA-2 are not threatened by quantum computers in a way that needs replacing. NIST does not expect to need to transition away from symmetric standards such as AES as part of the PQC migration (NIST IR 8547, read on 2026-12-03; see [standards-and-vendors.md](../standards-and-vendors.md)). The quantum risk is in the *public-key* parts around the data: the keys that wrap data keys (RSA, ECC) and the channels that carry the data.

## What to check

| Item | Good | Fix if not |
|---|---|---|
| Symmetric cipher | AES-256-GCM, AES-256-GCM-SIV, ChaCha20-Poly1305, XChaCha20-Poly1305 | Move off ECB, CBC without MAC, DES, RC4 (see [01-fix-weak-crypto.md](01-fix-weak-crypto.md)). |
| Key size | 256 bits (128 bits is acceptable and not WEAK) | Raise to 256 on the next key change. No emergency. |
| Nonce handling | Random 96-bit nonce, never reused under a key, or a SIV mode | Fix nonce generation. Rotate the key if reuse is possible. |
| Key wrapping | Data keys wrapped by a KMS key | If an RSA or ECC key wraps data keys, plan a symmetric KMS key, or a hybrid wrap. |
| KMS key spec | `SYMMETRIC_DEFAULT` (AES-256-GCM) for encryption | Do not use RSA KMS keys to encrypt bulk data. |
| Key rotation | Automatic rotation on (where the service supports it) | Turn on rotation, or schedule it. |
| Backups, exports, logs | Encrypted with the same care | Include them. They often hold the same data. |
| Searchable or deterministic encryption | Only where designed on purpose | Review. Deterministic modes leak equality. |

## Steps

1. From the scan, list where data is encrypted (database columns, object storage, disks, backups, files, mobile storage). Mark the ones that are `SAFE`.
2. For each `SAFE` one: **leave it alone**. Record "confirmed" in the report.
3. For each non-safe one: use the playbook for weak crypto, with a versioned envelope (see [02-crypto-agility.md](02-crypto-agility.md)), and re-encrypt in the background.
4. For KMS keys: check the key spec. Key specs cannot be changed on an existing key. To change, create a new key, point new writes at it, re-encrypt old data (envelope encryption makes this cheap: re-wrap the data keys, not the data), and keep the old key until you have verified everything. **Never delete or schedule deletion of the old key in this skill.** That is a human step (see [../live-actions.md](../live-actions.md)).
5. Treat the *long-lived data protected by wrapping keys that are RSA or ECC* as P2 if the data must stay secret past about 2030. If your KMS vendor offers a PQ or hybrid wrapping option, plan it (vendor status: see the standards file).

## Code patterns

```python
# Envelope encryption: a fresh data key per object, wrapped by the KMS key
data_key = os.urandom(32)
blob = aes_gcm_encrypt(data_key, plaintext)
wrapped = kms_encrypt(key_id, data_key)          # KMS symmetric key
store(blob, wrapped, key_id)
```

```terraform
# Terraform (AWS): symmetric KMS key with rotation
resource "aws_kms_key" "data" {
  customer_master_key_spec = "SYMMETRIC_DEFAULT"
  enable_key_rotation      = true
}
```

## Tests

- Round trip with the current cipher.
- Old ciphertexts still decrypt after the change.
- Decryption fails if the ciphertext or the associated data is modified (authentication works).
- A config check that KMS keys for data use `SYMMETRIC_DEFAULT` (or the equivalent).

## Rollback

Keep the old key and the old reader. Switch new writes back by config. Never delete either until all data has been verified under the new setup.

## Vendor dependencies

- KMS and HSM vendors set which key types and PQ wrap options exist (see the standards file).
- Database and storage services with "transparent" encryption use the vendor's choice. Check docs. You may only control the key.
- Client-side encryption libraries (mobile, browser) set what the app can use.
