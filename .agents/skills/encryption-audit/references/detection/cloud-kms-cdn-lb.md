# Cloud KMS, HSM, CDN and load balancers

Covers AWS KMS key specs (`customer_master_key_spec`, `KeySpec`), Google Cloud KMS algorithms, Azure Key Vault key types, and CDN or cloud minimum-TLS settings (Cloudflare, Azure, GCP). Names of newer post-quantum key types are matched by pattern. The names come from vendor docs that change.

**Files read:** `*.tf`, `*.tf.json`, `*.bicep`, `*.template`, `*.yaml`, `*.yml`, `*.json`, `*.hcl`, `*.js`, `*.jsx`, `*.ts`, `*.tsx`, `*.mjs`, `*.cjs`, `*.py`, `*.go`, `*.java`, `*.kt`, `*.kts`, `*.scala`, `*.cs`, `*.vb`, `*.rs`, `*.c`, `*.h`, `*.cc`, `*.cpp`, `*.hpp`, `*.cxx`, `*.php`, `*.rb`, `*.swift`, `*.m`, `*.mm`, `*.dart`

| Rule ID | Class | What it finds | Fix |
|---|---|---|---|
| `KMS-AWS-KEYSPEC` | QUANTUM-VULNERABLE | AWS KMS key spec. KMS key type | Plan ML-DSA keys (AWS KMS supports ML-DSA keys) for new signing keys |
| `KMS-GCP-ALGORITHM` | QUANTUM-VULNERABLE | GCP KMS algorithm. KMS key type (names come from Google docs and change) | Plan ML-DSA/ML-KEM keys (Google Cloud KMS lists ML-KEM, ML-DSA and SLH-DSA keys) |
| `KMS-AZURE-KEYTYPE` | QUANTUM-VULNERABLE | Azure Key Vault key type. Classical Key Vault key | Check Azure's current post-quantum support before choosing a replacement |
| `CDN-MIN-TLS` | WEAK | CDN / cloud TLS minimum. Lowest TLS version the service accepts | Set the minimum to TLS 1.2 or higher |

**Limits:** Vendor defaults are not in files. See references/standards-and-vendors.md and use live checks.

Rule IDs here are checked against the scanner by `tests/run-tests`. To add a rule, see [CONTRIBUTING.md](../../../../CONTRIBUTING.md).
