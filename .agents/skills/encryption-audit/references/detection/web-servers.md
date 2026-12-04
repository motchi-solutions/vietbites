# Web servers and proxies

Covers nginx (`ssl_protocols`, `ssl_ciphers`, `ssl_ecdh_curve`), Apache (`SSLProtocol`, `SSLCipherSuite`), HAProxy (`ssl-default-bind-ciphers`, `force-tlsv10`, `ssl-min-ver` via the TLS rule), Envoy (`tls_minimum_protocol_version`), Traefik and Caddy (`protocols`). Files: `*.conf`, `*.cfg`, `Caddyfile`, `*.toml`, `*.yaml`, `*.json`.

**Files read:** `*.conf`, `*.cfg`, `*.cnf`, `*.ini`, `*.toml`, `*.properties`, `*.yaml`, `*.yml`, `*.json`, `*.hcl`, `*.env.example`, `caddyfile`, `haproxy.cfg`, `*.tpl`, `*.erb`, `*.j2`

| Rule ID | Class | What it finds | Fix |
|---|---|---|---|
| `WS-NGINX-PROTOCOLS` | WEAK | nginx ssl_protocols. TLS versions nginx accepts | Use: ssl_protocols TLSv1.2 TLSv1.3; |
| `WS-APACHE-PROTOCOL` | WEAK | Apache SSLProtocol. TLS versions Apache accepts | Use: SSLProtocol -all +TLSv1.2 +TLSv1.3 |
| `WS-CIPHERS` | WEAK | Cipher list. Cipher suites the server accepts | Remove RC4, 3DES, DES, MD5, NULL, EXPORT and anonymous suites |
| `WS-CURVES` | QUANTUM-VULNERABLE | Key exchange groups. Groups used for TLS key exchange | Add X25519MLKEM768 first once the library supports it (OpenSSL 3.5+) |
| `WS-HAPROXY-VER` | WEAK | HAProxy forced legacy version. Forces an old TLS version | Remove it. Use ssl-min-ver TLSv1.2 |
| `WS-CADDY-PROTOCOLS` | WEAK | Caddy protocols. TLS versions Caddy accepts | Use: protocols tls1.2 tls1.3 |
| `WS-ENVOY-TLS` | WEAK | Envoy TLS version. TLS version limit | Set the minimum to TLSv1_2 |

**Limits:** Included files (`include`), templates and multi-line cipher lists in YAML are not expanded. A hybrid group such as `X25519MLKEM768` is reported by the common PQ rule.

Rule IDs here are checked against the scanner by `tests/run-tests`. To add a rule, see [CONTRIBUTING.md](../../../../CONTRIBUTING.md).
