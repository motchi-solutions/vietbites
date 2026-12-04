# Third parties

The scan lists every external host the code and config talk to. It is not rule-based. It reads URLs with these schemes in code and config files: `http`, `https`, `ws`, `wss`, `grpc`, `grpcs`, `postgres`, `postgresql`, `mysql`, `mongodb`, `redis`, `rediss`, `amqp`, `amqps`, `mqtt`, `mqtts`, `ldap`, `ldaps`, `ftp`, `ftps`, `sftp`, `smtp`, `smtps`.

It skips:

- Documentation files (they are read for crypto claims, not for hosts).
- Lockfiles and manifests (their URLs are package registries).
- Common namespace and standards hosts (`w3.org`, `xmlsoap.org`, `schemas.*`, `apache.org`, `json-schema.org`, and similar).
- Local names: `localhost`, `*.local`, `*.internal`, `*.localhost`, `example.com`, `example.org`, `example.net`, and `*.example`.

Each host is reported with `controlled_by: vendor`, because the vendor controls the crypto on its side. You control only the client settings (TLS version, groups, certificate checks).

## What the agent should add

For each host, ask and write down:

1. Who is the vendor, and what does the code send them?
2. What TLS version and key exchange does the vendor support? (Live check, only if the host is in `--hosts`, or the vendor's docs. Date-stamp it.)
3. What is the vendor's post-quantum plan? Check [../standards-and-vendors.md](../standards-and-vendors.md). If unknown, write VERIFY.
4. How sensitive is the data, and how long must it stay secret? If the vendor has no PQ plan, see [../migration/08-data-minimisation.md](../migration/08-data-minimisation.md).

## Limits

- SDK calls that hide the URL (for example a cloud SDK that builds the endpoint from a region) are not listed. Look at the dependency list and the IaC.
- Hosts built from variables or environment values are not seen. Say "unknown" for those.
- A host in a config template (`{{ host }}`) is not resolved.
