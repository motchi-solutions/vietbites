# Kubernetes, Helm, cert-manager and service mesh

Covers Istio mTLS modes (`PeerAuthentication`), Linkerd injection, cert-manager key size, and ingress `ssl-protocols` annotations in YAML. Helm templates are read as text, so `{{ }}` values are not resolved.

**Files read:** `*.yaml`, `*.yml`

| Rule ID | Class | What it finds | Fix |
|---|---|---|---|
| `K8S-MTLS-OFF` | WEAK | Mesh mTLS disabled. Service-to-service traffic is not encrypted | Set mode: STRICT |
| `K8S-MTLS-PERMISSIVE` | UNKNOWN | Mesh mTLS permissive. Mesh accepts plain-text traffic as well as mTLS | Move to STRICT once all workloads have sidecars |
| `K8S-MTLS-ON` | QUANTUM-VULNERABLE | Mesh mTLS on. Mesh traffic uses mTLS with classical certificates | Plan PQ-capable mesh certificates and groups when your mesh supports them |
| `K8S-LINKERD-INJECT` | QUANTUM-VULNERABLE | Linkerd mTLS. Linkerd adds mTLS (check the algorithm of its identity certificates) | Check the trust anchor lifetime and algorithm |
| `K8S-CM-SIZE` | WEAK | cert-manager RSA key size. RSA key under 2048 bits | Use 3072 or ECDSA P-256 |
| `K8S-INGRESS-PROTOCOLS` | WEAK | Ingress TLS protocols. TLS versions the ingress accepts | Use TLSv1.2 TLSv1.3 |

**Limits:** Mesh trust roots and certificate lifetimes held in secrets are not read.

Rule IDs here are checked against the scanner by `tests/run-tests`. To add a rule, see [CONTRIBUTING.md](../../../../CONTRIBUTING.md).
