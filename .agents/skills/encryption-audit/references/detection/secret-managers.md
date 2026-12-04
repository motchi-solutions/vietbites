# Secret managers and Vault

Covers HashiCorp Vault Transit key types, PKI `key_bits`, `seal` stanzas, cloud secret store resources, and files that usually hold secrets (`.env`, `*.tfstate`, `.pgpass`, `.netrc`, `secrets.*`). Those files are recorded by name only. Their contents are never read.

**Files read:** `*.tf`, `*.tf.json`, `*.bicep`, `*.template`, `*.yaml`, `*.yml`, `*.json`, `*.hcl`, `*.sh`

| Rule ID | Class | What it finds | Fix |
|---|---|---|---|
| `SM-VAULT-TRANSIT-SYM` | SAFE | Vault Transit symmetric key. Authenticated symmetric key | Keep |
| `SM-VAULT-TRANSIT-ASYM` | QUANTUM-VULNERABLE | Vault Transit asymmetric key. Classical Transit key | Plan PQ key types when Vault offers them |
| `SM-VAULT-PKI-KEYBITS` | QUANTUM-VULNERABLE | Vault PKI key_bits. Key size for issued certificates | Use RSA 3072+ or EC P-256 for now |
| `SM-VAULT-SEAL` | UNKNOWN | Vault seal. Vault auto-unseal with an external key | Record the key type of the seal key (see the KMS rules) |
| `SM-CLOUD-SECRET-STORE` | UNKNOWN | Cloud secret store. A secret store is defined. Contents are not read | Check the KMS key that encrypts it and the rotation settings |
| `SM-SECRET-FILE` | UNKNOWN | Secret file present. A file that usually holds secrets exists. Contents are not read | Keep it out of git. Move values to a secret manager |

**Limits:** Secrets inside a running store are never read.

Rule IDs here are checked against the scanner by `tests/run-tests`. To add a rule, see [CONTRIBUTING.md](../../../../CONTRIBUTING.md).
