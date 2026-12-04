# Infrastructure as code

Covers Terraform (`tls_private_key`, `aws_acm_certificate`, `ssl_policy`), CloudFormation and ARM/Bicep property names, AWS CDK, and Pulumi. Cloud-specific key and CDN rules are in the cloud-kms-cdn-lb file.

**Files read:** `*.tf`, `*.tf.json`, `*.bicep`, `*.template`, `*.yaml`, `*.yml`, `*.json`, `*.hcl`, `*.js`, `*.jsx`, `*.ts`, `*.tsx`, `*.mjs`, `*.cjs`, `*.py`, `*.go`, `*.java`, `*.kt`, `*.kts`, `*.scala`, `*.cs`, `*.vb`, `*.rs`, `*.c`, `*.h`, `*.cc`, `*.cpp`, `*.hpp`, `*.cxx`, `*.php`, `*.rb`, `*.swift`, `*.m`, `*.mm`, `*.dart`

| Rule ID | Class | What it finds | Fix |
|---|---|---|---|
| `IAC-KEY-ALGO` | QUANTUM-VULNERABLE | RSA/ECDSA/Ed25519 (key algorithm setting). Key or certificate algorithm setting | Plan ML-DSA or hybrid certificates once the toolchain supports them |
| `IAC-RSA-BITS` | QUANTUM-VULNERABLE | RSA key size setting. RSA key size setting | Use 3072 or more, or move to ECDSA |
| `IAC-ACM-KEYALG` | QUANTUM-VULNERABLE | ACM certificate key algorithm. Certificate key algorithm | Plan hybrid or ML-DSA certificates when the CA supports them |
| `IAC-TLS-POLICY-LEGACY` | WEAK | Legacy load balancer TLS policy. Policy allows TLS 1.0 or 1.1 | Use a TLS 1.2+ policy, or a policy with PQ in its name (for example ELBSecurityPolicy-TLS13-1-2-Res-PQ-2025-09) |
| `IAC-TLS-POLICY-PQ` | PQ-READY | Load balancer PQ TLS policy. Policy that offers hybrid post-quantum key exchange | Keep. Check that clients negotiate it |
| `IAC-TLS-POLICY-MODERN` | QUANTUM-VULNERABLE | Load balancer TLS policy (classical). TLS 1.2 or 1.3 policy without post-quantum groups | Switch to a policy with PQ in its name where your vendor offers one |
| `IAC-CF-MINTLS` | WEAK | CloudFront minimum TLS. Viewer TLS minimum allows old versions | Use TLSv1.2_2021 or newer |
| `IAC-CDK-CF-TLS` | WEAK | CDK CloudFront legacy TLS. Viewer TLS minimum allows old versions | Use SecurityPolicyProtocol.TLS_V1_2_2021 or newer |
| `IAC-GCP-SSL-PROFILE` | WEAK | GCP SSL policy COMPATIBLE. COMPATIBLE profile allows weak ciphers | Use MODERN or RESTRICTED |

**Limits:** Modules, variables and remote state are not resolved. A value set by a variable is reported only where the literal appears.

Rule IDs here are checked against the scanner by `tests/run-tests`. To add a rule, see [CONTRIBUTING.md](../../../../CONTRIBUTING.md).
