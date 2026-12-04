# Database TLS settings and connection strings

Covers PostgreSQL `sslmode`, MySQL `ssl-mode`, `useSSL=false`, SQL Server `Encrypt` and `TrustServerCertificate`, MongoDB `tls=false` and `tlsAllowInvalidCertificates`, and plain-text `redis://`, `amqp://`, `ldap://`, `ftp://`, `mqtt://` URLs to non-local hosts.

**Files read:** `*.js`, `*.jsx`, `*.ts`, `*.tsx`, `*.mjs`, `*.cjs`, `*.py`, `*.go`, `*.java`, `*.kt`, `*.kts`, `*.scala`, `*.cs`, `*.vb`, `*.rs`, `*.c`, `*.h`, `*.cc`, `*.cpp`, `*.hpp`, `*.cxx`, `*.php`, `*.rb`, `*.swift`, `*.m`, `*.mm`, `*.dart`, `*.conf`, `*.cfg`, `*.cnf`, `*.ini`, `*.toml`, `*.properties`, `*.yaml`, `*.yml`, `*.json`, `*.hcl`, `*.env.example`, `caddyfile`, `haproxy.cfg` ...

| Rule ID | Class | What it finds | Fix |
|---|---|---|---|
| `DB-SSLMODE` | WEAK | PostgreSQL sslmode. How the client uses TLS to the database | Use sslmode=verify-full |
| `DB-MYSQL-SSLMODE` | WEAK | MySQL ssl-mode. How the client uses TLS to the database | Use VERIFY_IDENTITY |
| `DB-TLS-OFF` | WEAK | Database TLS off. TLS to the database is switched off | Turn TLS on and verify the server certificate |
| `DB-TLS-INSECURE` | WEAK | Database certificate checks off. Server certificate checking is turned off | Trust the real CA instead |
| `DB-PLAIN-SCHEME` | WEAK | Plain-text service URL. A service URL without TLS (redis, amqp, ldap, ftp, mqtt) points to a non-local host | Use rediss://, amqps://, ldaps://, sftp:// or mqtts:// |

**Limits:** Settings stored only in the database server or a cloud console are not visible. Say 'unknown' for those.

Rule IDs here are checked against the scanner by `tests/run-tests`. To add a rule, see [CONTRIBUTING.md](../../../../CONTRIBUTING.md).
