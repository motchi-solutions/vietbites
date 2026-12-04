# Testing (`--test`)

Goal: prove what is really in use, not what the files say. Report each result as one of:

- **tested**: you ran a check and saw the result.
- **reported**: it comes from docs or a vendor statement. You did not check it.
- **unknown**: nothing settles it yet. Say what would.

## 1. Static and local checks (always allowed)

These read files and run local programs. They never touch the network. Programs that ship with the target are not "local programs": see the sandbox rule in the table.

| Check | How | Notes |
|---|---|---|
| Parse public certificates | `openssl x509 -in <file> -noout -text` (the scanner does this for PEM and DER) | Report key type, size, signature algorithm, signer (issuer), expiry, CA flag. If `openssl` is missing, say so, and mark the result unknown. |
| Parse public keys | `openssl pkey -pubin -in <file> -noout -text` | Same. |
| Library versions | Read lockfiles. For a local binary, `openssl version`. | Hybrid ML-KEM in TLS by default needs OpenSSL 3.5 or newer (see [standards-and-vendors.md](standards-and-vendors.md): OpenSSL 3.5, released 2025-04-08, LTS until 2030-04-08). Also check that the language runtime links to that OpenSSL. |
| Run the project's own tests | Use the project's documented command, **only inside an enforced sandbox** (no network, empty environment, read-only target, low limits; see [full-audit/README.md](full-audit/README.md)). | Running the project's code is running untrusted code. If you cannot enforce the sandbox, do not run it: mark the result unknown. Never install packages. Record the exit code and the number of failures. Never print test output that holds secrets. |
| Cross-check docs and code | Compare doc claims with findings (`DOC-MISMATCH`). | Already done by the scan. |

If a tool is missing, do not install it. Say which tool is missing and what that limits. Add the limit to "unknowns".

## 2. Unit tests added with `--migrate`

When a change alters behaviour, add a test in the project's own test framework, in the project's own test folder. Every changed behaviour gets a test. Each test must:

1. **Pin the chosen algorithm.** Example: the token signer uses the new algorithm and key id.
2. **Reject weak settings.** Example: a function given MD5, `alg: none`, TLS 1.0 or an RSA 1024 key must fail.
3. **Keep old data readable** where a rollback or a mixed fleet matters. Example: an old password hash still verifies and is rehashed on login.
4. **Generate dummy keys at test time.** Never commit a key, not even a fake one that looks real.

Pattern (Python, pytest style; adapt to the project's framework):

```python
def test_password_hash_uses_argon2id():
    h = hash_password("example-pass")
    assert h.startswith("$argon2id$")

def test_old_md5_hash_still_verifies_and_is_upgraded(db):
    user = make_user(db, stored_hash=legacy_md5("example-pass"))
    assert login(user, "example-pass")
    assert reload(user).stored_hash.startswith("$argon2id$")

def test_weak_algorithm_rejected():
    with pytest.raises(ValueError):
        make_signer(algorithm="none")
```

## 3. Live checks (consent only)

Live checks send traffic to a real host. They run only when **all** of these are true:

1. The host and port are listed in the file given to `--hosts`.
2. You showed the user the **exact commands**, and the user said yes.
3. The check is one of the allowed kinds below.

Allowed checks:

| Check | Command shape | What you read |
|---|---|---|
| TLS handshake and negotiated group | `openssl s_client -connect HOST:PORT -servername HOST -tls1_3 -groups X25519MLKEM768 </dev/null` | Version, cipher, and the line `Negotiated TLS1.3 group: X25519MLKEM768` (hybrid) or `Peer Temp Key: X25519` (classical). Needs OpenSSL 3.5+ on the client side to offer the hybrid group. |
| Classical fallback | Same, with `-groups X25519` | Confirms older clients still connect. |
| Certificate chain | `openssl s_client -connect HOST:PORT -servername HOST -showcerts </dev/null` | Chain, key types, expiry. Only parse the public certificates. |
| Cipher list | `openssl s_client -connect HOST:PORT -cipher '<one cipher>'`, one cipher at a time, a small fixed list | Which weak ciphers are refused. |
| Old protocol refused | `openssl s_client -connect HOST:PORT -tls1_1` | Expect a failed handshake. |

Rules:

- **Never send credentials or real data.** A handshake only. Do not send HTTP requests that carry tokens or cookies.
- **Never load-test.** One connection per check.
- **Never scan ports** beyond the listed host and port. No port ranges. No host discovery.
- **Show the commands first.** Wait for a yes. Then run exactly those commands.
- If `--hosts` was not given, say "live checks skipped: no `--hosts` file" and mark the related results **unknown**.
- Do not read or print the private key of anything. Only public data comes back from a handshake.

### Verified on loopback

These command shapes are run by `tests/run-tests` against a throwaway `openssl s_server` on `127.0.0.1` (OpenSSL 3.5 or newer needed; the test is skipped otherwise). That proves the commands and the output you should read. It does **not** prove anything about a real host, a CDN or a load balancer: those are tested only when the user lists them in `--hosts` and approves the commands.

## 4. Writing results

Write `test-results.md` (human) and `test-results.json` in `--out`. Each entry: the finding ID, the check, the result (tested, reported, unknown), the command or source, and the date. Do not include secrets or full certificates.
