# 3. Hybrid post-quantum TLS

Goal: protect traffic from "record now, decrypt later" by adding a hybrid key exchange, while keeping a classical fallback. The usual hybrid is **X25519MLKEM768**. It combines classical X25519 with ML-KEM-768 (FIPS 203). If either part holds, the secret holds.

Hard rule: **hybrid with a classical fallback**. No pure post-quantum key exchange unless the user insists. Older clients keep working because they pick the classical group.

Vendor and library status changes fast. Check [standards-and-vendors.md](../standards-and-vendors.md) and re-verify before you promise anything.

## Steps

1. **Find every TLS endpoint** from the scan: web servers, load balancers, CDNs, ingress, mesh, database and queue connections, internal APIs, client code.
2. **Rank them** by exposure and by how long the data must stay secret (P2 first).
3. **Upgrade the library or runtime** where it cannot do hybrid groups.
4. **Turn on the hybrid group** on the server side, then the client side.
5. **Measure** which connections negotiate it (logs, handshake checks).
6. **Keep the classical group** in the list.

## Library and runtime upgrades

| Stack | What is needed (sources: [standards-and-vendors.md](../standards-and-vendors.md)) |
|---|---|
| OpenSSL | 3.5 or newer has ML-KEM, and default TLS groups that include X25519MLKEM768 (verified 2026-12-03, see standards file). |
| nginx, Apache, HAProxy, Envoy | Built against OpenSSL 3.5+ (or BoringSSL with the group). Then set the groups list. |
| Go | Go 1.24 and later: `crypto/mlkem`, and X25519MLKEM768 is on by default in `crypto/tls` when `CurvePreferences` is nil (go.dev/doc/go1.24, 2026-12-03). |
| Java | JDK 24 and later: ML-KEM (JEP 496) and ML-DSA (JEP 497) are delivered (openjdk.org, 2026-12-03). Support for hybrid TLS groups in the JDK was not checked: look at your JDK's release notes, or use a provider such as BouncyCastle. |
| .NET / Windows | ML-KEM and ML-DSA are GA in .NET 10 and Windows CNG. Hybrid ML-KEM TLS needs a Windows update (KB numbers in the standards file). |
| Browsers and OS | Many current browsers already offer X25519MLKEM768. Check the oldest client you support. |
| rustls, BoringSSL | Not checked by this project. See the library's release notes. |
| OpenSSH | OpenSSH 10.0 (2025-04-09) and later use `mlkem768x25519-sha256` by default (openssh.com, 2026-12-03). |

## Server config examples (adapt to your version)

```nginx
# nginx (needs OpenSSL 3.5+). Hybrid first, then classical.
ssl_protocols TLSv1.3 TLSv1.2;
ssl_ecdh_curve X25519MLKEM768:X25519:prime256v1;
```

```
# HAProxy (OpenSSL 3.5+)
ssl-default-bind-curves X25519MLKEM768:X25519:P-256
```

```
# OpenSSL command line, client check (OpenSSL 3.5+)
openssl s_client -connect HOST:443 -groups X25519MLKEM768 </dev/null
```

```go
// Go: leave CurvePreferences unset to take the library's default list.
// If you set it, include the hybrid group (check the constant name in your Go version's `crypto/tls` docs):
cfg := &tls.Config{MinVersion: tls.VersionTLS12}
```

## CDN and load-balancer policies

| Vendor | What to do | Source and date |
|---|---|---|
| AWS CloudFront | Client-to-edge prefers hybrid PQ with no action. | standards file, 2026-12-03 |
| AWS ALB / NLB | Choose a security policy with PQ in its name on each listener, for example ELBSecurityPolicy-TLS13-1-2-Res-PQ-2025-09 (AWS docs, 2026-12-03). | standards file, 2026-12-03 |
| Google Cloud load balancers | X25519MLKEM768 on client-to-LB. It has been on by default since October 2026. Set `post-quantum-key-exchange` to DEFERRED in an SSL policy to delay it until October 2027 (Google docs, 2026-12-03). | standards file, 2026-12-03 |
| Cloudflare | Client side on by default. Check origin-side support on Cloudflare Radar. | standards file, 2026-12-03 |
| Azure, Akamai, Fastly, others | Not verified. Treat as unknown and ask the vendor. | |

Only change a policy the user controls. If the vendor does not offer PQ, go to [08-data-minimisation.md](08-data-minimisation.md).

## Things to watch

- **Larger handshakes.** The hybrid key share adds about 1 KB to the ClientHello. Some old middleboxes and firewalls break. Test through your real network path.
- **Terminating proxies.** If a proxy terminates TLS, only the client-to-proxy leg is protected by a hybrid group. Check the proxy-to-backend leg separately.
- **Internal traffic.** Mesh and database connections matter if they cross untrusted networks.
- **Signatures are separate.** Hybrid key exchange does not change certificates. See [04-signatures-and-pki.md](04-signatures-and-pki.md).
- **FIPS or CNSA 2.0 environments** may require ML-KEM-1024 and not accept the hybrid. Check the rules that apply to you (see standards file).

## Tests

- Static: config test that the group list holds the hybrid group **and** a classical group.
- Live (with consent, see [../testing.md](../testing.md)): `openssl s_client` with `-groups X25519MLKEM768` and see the negotiated group. Then with `-groups X25519` to prove the fallback works.
- Existing client smoke tests still pass.

## Rollback

Remove the hybrid group from the list (keep the classical groups). No data migration is needed. Keep a record of the previous config.

## Vendor dependencies

Library releases, CDN and load-balancer policy names, client support. Re-check them with the vendor before use.
