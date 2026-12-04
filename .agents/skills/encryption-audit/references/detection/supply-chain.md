# Supply chain

Reads lockfiles and manifests (`package.json`, `package-lock.json`, `requirements*.txt`, `poetry.lock`, `Cargo.lock`, `go.mod`, `Gemfile.lock`, `composer.lock`, `pom.xml`) for crypto libraries and versions, a short list of known-weak versions (sources below), Dockerfile base images and `OPENSSL_VERSION`, and CI files for signing (Sigstore, GPG), OIDC trust and unpinned actions.

**Files read:** `dockerfile`, `*.dockerfile`, `*.yml`, `*.yaml`, `*.sh`, `*.env`, `makefile`

| Rule ID | Class | What it finds | Fix |
|---|---|---|---|
| `SC-OPENSSL-VERSION` | QUANTUM-VULNERABLE | OpenSSL version. The OpenSSL version this build declares | Move to OpenSSL 3.5 or later (LTS, supported until 2030-04-08) for default hybrid ML-KEM |
| `SC-IMAGE-UNPINNED` | UNKNOWN | Container image not pinned by digest. Base image can change without notice | Pin the image by @sha256 digest |
| `SC-ACTION-UNPINNED` | UNKNOWN | CI action not pinned to a commit. A CI step can change without notice | Pin the action to a full commit hash |
| `SC-CI-SIGSTORE` | QUANTUM-VULNERABLE | Sigstore / attestations. Artifact signing with Sigstore (check which key type your setup uses) | Track Sigstore PQ plans. Keep verification policies strict |
| `SC-CI-GPG` | QUANTUM-VULNERABLE | GPG signing. Artifact or commit signing with GPG | Plan PQ OpenPGP when tools support it |
| `SC-CI-OIDC` | UNKNOWN | CI OIDC trust. CI jobs get cloud access with short-lived OIDC tokens | Check the subject and audience conditions on the cloud side |
| `SC-LIB` | UNKNOWN | Crypto library. A crypto library is in a lockfile or manifest. Its version is recorded | Keep libraries current. Check that algorithms are named in code findings |
| `SC-LIB-WEAK` | WEAK | Crypto library (known-weak version). A crypto library version with published security advisories (see the table below) | Upgrade with the package manager (ask before running it) |
| `SC-NOHASH` | UNKNOWN | Dependencies without hash pins. Python requirements are not pinned with hashes | Use pip-compile --generate-hashes or a lockfile with hashes |

**Known-weak versions** (source: GitHub Security Advisories, https://github.com/advisories, checked 2026-12-03):

| Library | Flagged when | Why |
|---|---|---|
| `node-forge` (npm) | below 1.4.1 | Advisories list fixes up to 1.4.1 (earlier ones at 1.3.0 and 1.3.2). |
| `jsonwebtoken` (npm) | below 9.0.0 | Advisories fixed in 9.0.0. |
| `crypto-js` (npm) | below 4.2.0 | A critical advisory fixed in 4.2.0. |
| `pycrypto` (PyPI) | any version | Unmaintained. Advisories list no fixed version. Use `pycryptodome` instead. |

Re-check this list when you update the facts. It is not a vulnerability database.

**Limits:** Known-weak versions are a short list, not a vulnerability database. Use your package manager's audit command for full coverage.

Rule IDs here are checked against the scanner by `tests/run-tests`. To add a rule, see [CONTRIBUTING.md](../../../../CONTRIBUTING.md).
