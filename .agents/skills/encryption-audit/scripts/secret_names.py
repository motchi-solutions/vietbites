"""File names that look like secrets. Used by `scan --skip-secret-files`: such files are never opened, only listed.

Matching is by name only, case-insensitive, on the last path part and on parent folder names.
Python 3.7+ standard library only. No network.
"""
import fnmatch

NAME_PATTERNS = (
    ".env", ".env.*", ".envrc", ".dev.vars",
    "*.pem", "*.key", "*.p8", "*.pk8", "*.p12", "*.pfx", "*.jks", "*.keystore", "*.crt", "*.cer", "*.ppk",
    "id_rsa", "id_dsa", "id_ecdsa", "id_ed25519",
    "credentials.json", "service-account*.json", "client_secret*.json",
    ".npmrc", ".pypirc", ".netrc", ".git-credentials", ".pgpass",
    "*.tfvars", "*.tfstate", "*.kdbx",
)
ALLOWED = (".env.example",)
FOLDERS = ("secrets", ".secrets", ".secret", "credentials", ".ssh", ".aws", ".gnupg")


def is_secret_name(rel):
    """True when a repository-relative path looks like a secret file or sits inside a secrets folder."""
    parts = rel.lower().split("/")
    name = parts[-1]
    if name in ALLOWED:
        return False
    if any(p in FOLDERS for p in parts[:-1]):
        return True
    return any(fnmatch.fnmatchcase(name, pat) for pat in NAME_PATTERNS)
