# TLS settings in any file

One rule reads any 'minimum TLS version' setting in code or config, such as `MinVersion`, `minVersion`, `min_tls_version`, `minProtocolVersion`, `ssl-min-ver` and `minimum_version`. It turns the value (for example `TLSv1`, `VersionTLS12`, `1.0`) into a version number.

**Files read:** `*.js`, `*.jsx`, `*.ts`, `*.tsx`, `*.mjs`, `*.cjs`, `*.py`, `*.go`, `*.java`, `*.kt`, `*.kts`, `*.scala`, `*.cs`, `*.vb`, `*.rs`, `*.c`, `*.h`, `*.cc`, `*.cpp`, `*.hpp`, `*.cxx`, `*.php`, `*.rb`, `*.swift`, `*.m`, `*.mm`, `*.dart`, `*.conf`, `*.cfg`, `*.cnf`, `*.ini`, `*.toml`, `*.properties`, `*.yaml`, `*.yml`, `*.json`, `*.hcl`, `*.env.example`, `caddyfile`, `haproxy.cfg` ...

| Rule ID | Class | What it finds | Fix |
|---|---|---|---|
| `TLS-MIN-VERSION` | WEAK | TLS minimum version. Sets the lowest TLS version allowed | Set the minimum to TLS 1.2 (TLS 1.3 where clients allow) |

**Limits:** A version in a variable is not followed. If the value cannot be read, the finding is UNKNOWN with Low confidence.

Rule IDs here are checked against the scanner by `tests/run-tests`. To add a rule, see [CONTRIBUTING.md](../../../../CONTRIBUTING.md).
