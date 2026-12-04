# Explaining the impact of each finding

The report must say, for each finding or group of findings, in plain words:

1. **What it protects.** The data, the login, the update channel.
2. **What an attacker could do, and when.** "Today", "once a large quantum computer exists", or "if the database leaks".
3. **What else depends on it.** Callers, clients, certificates, stored data, partners.
4. **What breaks if it changes.** And how to change it safely.

`scripts/render-report` writes a default sentence for each kind. Replace it with a real answer wherever you can see the system. Use the checklist below.

## How to find what depends on a finding

| Finding type | Look for |
|---|---|
| TLS setting on a server | Which clients connect (browsers, mobile apps, partner systems, health checks, old Java or .NET services). Check access logs for TLS version and cipher fields if the user can share counts (never raw logs with personal data). |
| Certificate or CA | Everything that trusts it: trust stores, pinned certificates in apps, mesh config, partner allow-lists. |
| JWT or token signing key | Every service that verifies the token. Find the JWKS URL. Find whether partners cache keys, and for how long. |
| Webhook HMAC | Which partners verify it, and whether they can accept two secrets at once. |
| Password hash | The login code path and the user table. Count the users who have not logged in for a year (they will keep the old hash). |
| Symmetric key for stored data | Where the ciphertext lives (database columns, object storage, backups, exports) and which services decrypt it. |
| KMS or HSM key | Which resources are encrypted with it. Key type cannot change in place. A new key is needed. |
| Database TLS | The client libraries and their trust stores. |
| Third-party service | Who controls the crypto. What the vendor says about post-quantum support. |

## Wording rules

- Say "an attacker who can record your traffic" instead of "a passive adversary".
- Say "break" only for WEAK. For QUANTUM-VULNERABLE say "could be broken later".
- Give dates when you can: "NIST will disallow this after 2035 (NIST IR 8547, final 2026-10-27)".
- Do not scare. Say what the risk is, how big it is, and the next step.
- When you do not know, write "unknown" and what would settle it.

## Example

> **F-0007: RSA-2048 key exchange on the public API load balancer (P2).**
> It protects customer data sent to the API. An attacker who records this traffic today could decrypt it later when a quantum computer can break RSA. This matters if the data must stay secret past about 2030. The mobile app, two partner integrations and the monitoring system connect here, so a change needs a hybrid group with a classical fallback. Old clients that cannot negotiate a hybrid group keep using the classical one, so nothing should break, but test the app on the oldest supported OS first.
