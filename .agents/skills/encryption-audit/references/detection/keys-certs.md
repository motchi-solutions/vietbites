# Keys and certificates

Covers PEM, DER, PKCS#12, JKS, SSH and PGP files. For public certificates and public keys it reads the type, size, signer and expiry with the local `openssl` tool (if installed). For private keys it records only the path and type and flags a possible incident. It never prints key content. SSH config lists (`Ciphers`, `KexAlgorithms`) are checked for weak entries.

**Files read:** `*`, `*.pub`, `authorized_keys`, `known_hosts`, `sshd_config`, `ssh_config`, `*.conf`, `config`

| Rule ID | Class | What it finds | Fix |
|---|---|---|---|
| `KEY-PRIVATE-INLINE` | WEAK | Private key in the repository. A private key file or block is stored in the repository | Treat it as exposed. Rotate the key and remove it from history |
| `KEY-CERT` | QUANTUM-VULNERABLE | Public certificate. Certificate stored in the repository | Check the expiry, the signer and the key type |
| `KEY-PUBLIC` | QUANTUM-VULNERABLE | Public key. Public key stored in the repository | Check the key type and size |
| `KEY-SSH-PUB-RSA` | QUANTUM-VULNERABLE | SSH RSA public key. RSA SSH key | Move to Ed25519 now. Plan PQ SSH when keys support it |
| `KEY-SSH-PUB-DSS` | WEAK | SSH DSA public key. DSA SSH keys are disabled in modern OpenSSH | Replace with an Ed25519 key |
| `KEY-SSH-PUB-EC` | QUANTUM-VULNERABLE | SSH EC/Ed25519 public key. Elliptic curve SSH key | Keep for now. Plan PQ SSH when keys support it |
| `KEY-SSH-CONFIG` | WEAK | SSH algorithm list. Algorithms the SSH client or server accepts | Remove CBC, 3DES, SHA-1 and DSA. Add mlkem768x25519-sha256 (the default since OpenSSH 10.0) |
| `KEY-PGP-PUBLIC` | QUANTUM-VULNERABLE | PGP public key. PGP public key (algorithm not read) | Check the key type. Plan a PQ OpenPGP key when your tools support it |
| `KEY-KEYSTORE-FILE` | UNKNOWN | Keystore file. A keystore (PKCS#12 or JKS) is stored in the repository. It may hold private keys | Check whether it holds private keys. If so, treat as exposed and rotate |
| `KEY-DER-FILE` | QUANTUM-VULNERABLE | DER file. Binary key or certificate file | Parse it with openssl to find its type |

**Limits:** Without `openssl`, certificate findings are UNKNOWN and say what is needed. Keystores are not opened (they may need a password), so they are flagged for a person to check.

Rule IDs here are checked against the scanner by `tests/run-tests`. To add a rule, see [CONTRIBUTING.md](../../../../CONTRIBUTING.md).
