"""Detection rules for encryption-audit.

One table, used by scan. The files in references/detection/ describe the
same rule IDs in plain words. tests/run-tests.py checks that both lists match.

Python 3.7+ standard library only. No network.
"""
import re

WEAK = "WEAK"
QV = "QUANTUM-VULNERABLE"
SAFE = "SAFE"
PQ = "PQ-READY"
UNK = "UNKNOWN"

# ---- file globs (matched on the lower-case base name) ----
JS = ("*.js", "*.jsx", "*.ts", "*.tsx", "*.mjs", "*.cjs")
PY = ("*.py",)
GO = ("*.go",)
JAVA = ("*.java", "*.kt", "*.kts", "*.scala")
CS = ("*.cs", "*.vb")
RS = ("*.rs",)
CC = ("*.c", "*.h", "*.cc", "*.cpp", "*.hpp", "*.cxx")
PHP = ("*.php",)
RB = ("*.rb",)
SW = ("*.swift", "*.m", "*.mm")
DART = ("*.dart",)
ALLCODE = JS + PY + GO + JAVA + CS + RS + CC + PHP + RB + SW + DART
IACF = ("*.tf", "*.tf.json", "*.bicep", "*.template", "*.yaml", "*.yml", "*.json", "*.hcl")
YAML = ("*.yaml", "*.yml")
CONF = ("*.conf", "*.cfg", "*.cnf", "*.ini", "*.toml", "*.properties", "*.yaml", "*.yml",
        "*.json", "*.hcl", "*.env.example", "caddyfile", "haproxy.cfg", "*.tpl", "*.erb", "*.j2")
ANYCFG = ALLCODE + CONF + IACF + ("*.sh", "*.bash", "dockerfile", "*.dockerfile", "makefile", "*.xml", "*.plist", "*.gradle", "*.env")
DOCS = ("*.md", "*.rst", "*.txt", "*.adoc", "*.puml", "*.mmd", "*.dot", "*.d2")
ALLTEXT = ("*",)

CTX_SEC = r"(?i)(token|\btok\b|secret|key|password|passwd|nonce|salt|session|otp|\biv\b|csrf|auth|crypt|sign|reset|verif|login)"


class Rule(object):
    def __init__(self, rid, eco, globs, pattern, cls, kind, algo, purpose, fix, conf="High",
                 ctx=None, ctx_file=None, life=None, cat=None, fam=None, sens=False,
                 mapper=None, prio=None, flags=(), excl=(), neg=None):
        self.id = rid
        self.eco = eco
        self.globs = tuple(globs)
        self.rx = re.compile(pattern)
        self.cls = cls
        self.kind = kind
        self.algo = algo
        self.purpose = purpose
        self.fix = fix
        self.conf = conf
        self.ctx = re.compile(ctx) if ctx else None
        self.ctx_file = re.compile(ctx_file) if ctx_file else None
        self.life = life
        self.cat = cat
        self.fam = fam
        self.sens = sens
        self.mapper = mapper
        self.prio = prio
        self.flags = tuple(flags)
        self.excl = tuple(excl)  # file name globs this rule must not read
        self.neg = re.compile(neg) if neg else None  # a line that matches this is not a hit (for example 'we replaced MD5')


RULES = []


def R(*a, **k):
    RULES.append(Rule(*a, **k))


# ---------------------------------------------------------------- helpers
SEP = r"[-_/.]?"
WEAK_BITS = (512, 768, 1024, 1536)


def tls_digits(text):
    t = re.sub(r"ssl|tls|version", "", text.lower())
    return re.sub(r"\D", "", t)


LEGACY_TLS = {"1", "2", "3", "10", "11", "30"}
MODERN_TLS = {"12", "13"}


def m_tls_version(m, rule):
    d = tls_digits(m.group("ver"))
    if d in LEGACY_TLS:
        return dict(cls=WEAK, algo="TLS " + d, fam="tls-legacy")
    if d in MODERN_TLS:
        return dict(cls=QV, algo="TLS 1." + d[1], fam="tls-modern", kind="key-exchange", fix="Add a hybrid post-quantum group (X25519MLKEM768) with a classical fallback when your library supports it")
    return dict(cls=UNK, conf="Low", algo="TLS (version not readable)")


def m_tls_list(m, rule):
    toks = re.findall(r"(?i)(?:ssl|tls)v?[\d._]+", m.group("list"))
    digs = [tls_digits(t) for t in toks]
    if any(d in LEGACY_TLS for d in digs):
        return dict(cls=WEAK, algo="TLS protocol list includes legacy versions", fam="tls-legacy")
    if digs:
        return dict(cls=QV, algo="TLS " + "/".join(sorted(digs)), fam="tls-modern", kind="key-exchange", fix="Add a hybrid post-quantum group (X25519MLKEM768) with a classical fallback when your library supports it")
    return dict(cls=UNK, conf="Low")


def m_apache_protocols(m, rule):
    lst = m.group("list").lower().split()
    allowed = set()
    for t in lst:
        if t in ("all", "+all"):
            allowed |= {"1", "11", "12", "13"}
            continue
        sign = t[0] if t[0] in "+-" else "+"
        d = tls_digits(t)
        if t.lstrip("+-") == "all":
            continue
        if sign == "-":
            allowed.discard(d)
            if d == "1":
                allowed.discard("1")
        else:
            allowed.add(d)
    if allowed & LEGACY_TLS:
        return dict(cls=WEAK, algo="TLS protocol list includes legacy versions", fam="tls-legacy")
    return dict(cls=QV, algo="TLS 1.2+", fam="tls-modern", kind="key-exchange", fix="Add a hybrid post-quantum group (X25519MLKEM768) with a classical fallback when your library supports it")


WEAK_CIPHER = re.compile(r"(?i)(?:^|[:+@])(RC4|3DES|DES-CBC|DES|MD5|NULL|EXPORT|ADH|aNULL|eNULL|LOW|CBC3|EXP)(?:$|[:\-+])")


def m_cipher_list(m, rule):
    toks = [t for t in re.split(r"[:,\s]+", m.group("list").strip("\"'")) if t]
    pos = [t for t in toks if not t.startswith(("!", "-"))]
    if any(WEAK_CIPHER.search(":" + t + ":") or re.search(r"(?i)RC4|3DES|DES-CBC|-MD5|NULL|EXPORT", t) for t in pos):
        return dict(cls=WEAK, algo="Cipher list allows weak ciphers", fam="sym-weak")
    return dict(cls=QV, algo="Cipher list (classical key exchange)", kind="key-exchange", fix="Add a hybrid post-quantum group (X25519MLKEM768) with a classical fallback when your library supports it")


def m_curves(m, rule):
    if re.search(r"(?i)mlkem|kyber", m.group("list")):
        return None
    return dict(cls=QV, algo="Classical curves only", kind="key-exchange")


def m_sslmode(m, rule):
    v = m.group("m").lower().replace("_", "-")
    if v in ("disable", "disabled", "allow", "prefer", "preferred"):
        return dict(cls=WEAK, algo="DB TLS not enforced (" + v + ")", fam="tls-legacy")
    if v in ("require", "required"):
        return dict(cls=QV, conf="Medium", algo="DB TLS required, server not verified", kind="key-exchange", fix="Use sslmode=verify-full, then plan hybrid key exchange")
    return dict(cls=QV, algo="DB TLS with server verification", kind="key-exchange", fix="Keep verification on. Plan hybrid key exchange when the database and driver support it")


def m_kms_spec(m, rule):
    s = m.group("spec").upper()
    mm = re.match(r"RSA_(\d+)", s)
    if mm:
        b = int(mm.group(1))
        return dict(cls=WEAK if b < 2048 else QV, algo="RSA", bits=b, kind="public-key")
    if s.startswith("ECC_") or s.startswith("EC_"):
        return dict(cls=QV, algo="ECC (" + s + ")", kind="public-key")
    if s.startswith("SYMMETRIC") or s.startswith("AES"):
        return dict(cls=SAFE, algo="AES-256-GCM (symmetric key)", kind="symmetric", bits=256)
    if s.startswith("HMAC"):
        return dict(cls=SAFE, algo=s, kind="mac")
    if re.search(r"ML_DSA|SLH_DSA|ML_KEM|MLKEM|MLDSA|PQ_|XWING", s):
        return dict(cls=PQ, algo=s, kind="signature" if "KEM" not in s else "key-exchange")
    return dict(cls=UNK, algo=s, conf="Low")


def m_gcp_kms(m, rule):
    s = m.group("spec").upper()
    if re.search(r"ML_DSA|SLH_DSA|ML_KEM|XWING|PQ_", s):
        return dict(cls=PQ, algo=s, kind="key-exchange" if "KEM" in s else "signature", conf="Medium")
    mm = re.search(r"RSA_[A-Z0-9_]*?_(\d{4})", s)
    if s.startswith("RSA") and mm:
        b = int(mm.group(1))
        return dict(cls=WEAK if b < 2048 else QV, algo="RSA", bits=b, kind="public-key")
    if s.startswith("EC_"):
        return dict(cls=QV, algo=s, kind="signature")
    if s.startswith("GOOGLE_SYMMETRIC") or s.startswith("AES"):
        return dict(cls=SAFE, algo="AES-256-GCM (symmetric key)", kind="symmetric")
    if s.startswith("HMAC"):
        return dict(cls=SAFE, algo=s, kind="mac")
    return dict(cls=UNK, algo=s, conf="Low")


def m_acm(m, rule):
    s = m.group("spec").upper()
    mm = re.match(r"RSA_(\d+)", s)
    if mm:
        b = int(mm.group(1))
        return dict(cls=WEAK if b < 2048 else QV, algo="RSA", bits=b)
    return dict(cls=QV, algo=s)


def m_ssh_algos(m, rule):
    d = m.group("dir").lower()
    lst = [t for t in re.split(r"[,\s]+", m.group("list")) if t and not t.startswith("-")]
    low = [t.lstrip("+^").lower() for t in lst]
    weak = re.compile(r"3des|arcfour|blowfish|cast128|-cbc$|hmac-md5|hmac-sha1|diffie-hellman-group1-sha1|"
                      r"diffie-hellman-group14-sha1|diffie-hellman-group-exchange-sha1|ssh-dss|^ssh-rsa$|ssh-rsa-cert")
    if any(weak.search(t) for t in low):
        return dict(cls=WEAK, algo="SSH " + d + " list allows weak algorithms", fam="sym-weak")
    if d == "kexalgorithms":
        if any(re.search(r"mlkem|sntrup", t) for t in low):
            return dict(cls=PQ, algo="SSH hybrid post-quantum key exchange", kind="key-exchange")
        return dict(cls=QV, algo="SSH classical key exchange", kind="key-exchange", fix="Add mlkem768x25519-sha256 first (the default since OpenSSH 10.0), keep a classical fallback")
    if d in ("hostkeyalgorithms", "pubkeyacceptedalgorithms", "pubkeyacceptedkeytypes"):
        return dict(cls=QV, algo="SSH signature algorithms", kind="signature", fix="Keep Ed25519 for now. Plan PQ host and user keys when OpenSSH supports them")
    return dict(cls=SAFE, algo="SSH " + d, kind="symmetric" if d == "ciphers" else "mac")


def m_tlsparam_list(m, rule):
    return m_tls_list(m, rule)


def m_openssl_ver(m, rule):
    v = m.group("ver")
    parts = re.findall(r"\d+", v)
    major, minor = int(parts[0]), int(parts[1]) if len(parts) > 1 else 0
    if major < 3:
        return dict(cls=WEAK, algo="OpenSSL " + v + " (end of life)", conf="Medium")
    if (major, minor) < (3, 5):
        return dict(cls=QV, algo="OpenSSL " + v + " (no default hybrid ML-KEM)", kind="key-exchange", conf="Medium")
    return dict(cls=UNK, algo="OpenSSL " + v + " (supports hybrid ML-KEM; confirm it is enabled)", conf="Medium")


# ================================================================ COMMON (all code)
C = "common"
R("COM-AES-ECB", C, ALLCODE, r"(?i)(aes(?:[-_/.]?(?P<bits>128|192|256))?[-_/.]?ecb|MODE_ECB\b|CipherMode\.ECB|AES/ECB)",
  WEAK, "symmetric", "AES-ECB", "Encrypts data with AES in ECB mode, which leaks patterns", "Use AES-256-GCM or ChaCha20-Poly1305", fam="sym-weak", cat="sym")
R("COM-RC4", C, ALLCODE, r"(?i)\b(rc4|arcfour|arc4)\b", WEAK, "symmetric", "RC4", "Uses the broken RC4 stream cipher",
  "Use AES-256-GCM or ChaCha20-Poly1305", fam="sym-weak", cat="sym")
R("COM-RC2", C, ALLCODE, r"(?i)(\brc2\b|RC2CryptoServiceProvider)", WEAK, "symmetric", "RC2", "Uses the obsolete RC2 cipher",
  "Use AES-256-GCM", fam="sym-weak", cat="sym")
R("COM-DES", C, ALLCODE, r"(?i)(\b(3des|tripledes|des3|des-ede3\w*|desede)\b|\bDES/|\bDES\.new\(|DESCryptoServiceProvider|kCCAlgorithm3?DES|\bEVP_des_\w+|\"DES\"|\bDES\.Create\(|\bDES_(cblock|ecb\w*|cbc\w*|set_key\w*|key_schedule)\b)",
  WEAK, "symmetric", "DES/3DES", "Uses DES or Triple-DES, which have small block or key sizes", "Use AES-256-GCM", fam="sym-weak", cat="sym")
R("COM-BLOWFISH", C, ALLCODE, r"(?i)\b(blowfish|bf-cbc|EVP_bf_\w+)\b", WEAK, "symmetric", "Blowfish", "Blowfish has a 64-bit block size",
  "Use AES-256-GCM", conf="Medium", fam="sym-weak", cat="sym")
R("COM-RSA-SMALL", C, ALLCODE + IACF + ("*.properties",),
  r"(?i)(\b(modulusLength|key_?size|key_?bits|rsa_?bits)\b[\"']?\s*[:=]\s*(?P<bits>512|768|1024)\b|GenerateKey\([^,()]+,\s*(?P<bits2>512|768|1024)\)|\.initialize\(\s*(?P<bits3>512|768|1024)\s*\))",
  WEAK, "public-key", "RSA/DH/DSA (under 2048 bits)", "Key size under 2048 bits", "Use RSA 3072+ or move to ECDSA/ML-DSA", conf="Medium")
R("COM-HARDCODED-KEY", C, ALLCODE + CONF + ("*.sh", "*.xml", "*.env"),
  r"(?i)(?<![A-Za-z0-9])(secret|api[_-]?key|private[_-]?key|encryption[_-]?key|aes[_-]?key|hmac[_-]?key|signing[_-]?key|master[_-]?key)\w*[\"']?\s*[:=]\s*[\"'][A-Za-z0-9+/=_\-]{16,}[\"']",
  WEAK, "key-material", "Hardcoded key or secret", "A key or secret value is written in the source", "Move it to a secret manager or KMS and rotate it", conf="Medium", sens=True)
R("COM-STATIC-IV", C, ALLCODE,
  r"(?i)\b(iv|nonce)\b\s*[:=]\s*(?:b|Buffer\.from\()?\(?[\"'][^\"']{8,}[\"']|\b(iv|nonce)\b\s*=\s*(?:bytes\(\d+\)|Buffer\.alloc\(\d+\)|new byte\[\d+\])",
  WEAK, "symmetric", "Static or zero IV/nonce", "A fixed IV or nonce breaks the security of most modes", "Generate a fresh random IV or nonce for every message", conf="Medium", sens=True)
R("COM-FASTHASH-PW", C, ALLCODE, r"(?i)\b(md5|sha1|sha-?256|sha-?512)\w*\(.{0,40}(password|passwd|pwd)", WEAK, "password-hash",
  "Fast hash used for passwords", "Passwords hashed with a fast general-purpose hash", "Use Argon2id, with rehash-on-login", conf="Medium", fam="fastHash", cat="pw")
R("COM-PBKDF2-LOWITER", C, ALLCODE, r"(?i)\biterations?\b\s*[:=]\s*(?:\d{1,4}|[1-9]\d{4})\b(?!\d)", WEAK, "password-hash",
  "Low KDF iteration count", "Password or key derivation with a low iteration count", "Use Argon2id, or PBKDF2-HMAC-SHA256 with 600000+ iterations (OWASP, checked 2026-12-03)",
  conf="Low", ctx=r"(?i)(pbkdf2|kdf|derive|password)", fam="pbkdf2", cat="pw")
R("COM-CBC", C, ALLCODE, r"(?i)(aes(?:[-_/.]?(?P<bits>128|192|256))?[-_/.]?cbc|MODE_CBC\b|CipherMode\.CBC)", UNK, "symmetric", "AES-CBC",
  "AES in CBC mode is not authenticated by itself", "Move to AES-256-GCM, or confirm a MAC is applied (encrypt-then-MAC)", conf="Medium", cat="sym")
R("COM-GCM", C, ALLCODE, r"(?i)(aes(?:[-_/.]?(?P<bits>128|192|256))?[-_/.]?gcm\b|AesGcm|AESGCM)", SAFE, "symmetric", "AES-GCM",
  "Authenticated AES encryption", "Keep. Check that nonces are never reused", fam="sym-aead", cat="sym")
R("COM-CHACHA", C, ALLCODE, r"(?i)\bx?chacha20[-_]?poly1305\b|ChaChaPoly", SAFE, "symmetric", "ChaCha20-Poly1305", "Authenticated stream cipher",
  "Keep. Check that nonces are never reused", fam="sym-aead", cat="sym")
R("COM-SHA2", C, ALLCODE,
  r"(?i)(createHash\(\s*['\"]sha-?(?:256|384|512)|hashlib\.sha(?:256|384|512)|\"crypto/sha(?:256|512)\"|getInstance\(\s*\"SHA-(?:256|384|512)\"|SHA(?:256|384|512)(?:Managed|\.Create|CryptoServiceProvider)|EVP_sha(?:256|384|512)|Digest::SHA(?:256|384|512)|Sha(?:256|384|512)::)",
  SAFE, "hash", "SHA-2", "SHA-2 hash", "Keep")
R("COM-PQ-KEM", C, ALLCODE + CONF + IACF, r"(?i)(ml[-_]?kem[-_]?\d*|mlkem\d*|X25519MLKEM768|SecP256r1MLKEM768|mlkem768x25519)", PQ, "key-exchange", "ML-KEM (FIPS 203) or hybrid",
  "Post-quantum key exchange", "Keep. Make sure a classical hybrid partner stays in place", conf="Medium", fam="pq", cat="pq")
R("COM-PQ-SIG", C, ALLCODE + CONF + IACF, r"(?i)\b(ml[-_]?dsa[-_]?\d*|mldsa\d*|slh[-_]?dsa\w*|slhdsa\w*)", PQ, "signature", "ML-DSA / SLH-DSA",
  "Post-quantum signature", "Keep. Prefer hybrid or composite certificates until clients support PQ-only", conf="Medium", fam="pq", cat="pq")
R("COM-PQ-DRAFT", C, ALLCODE + CONF + IACF, r"(?i)\b(kyber\w*|dilithium\w*|sphincs\+?\w*|X25519Kyber768\w*)", UNK, "key-exchange", "Pre-standard Kyber/Dilithium/SPHINCS+",
  "A pre-standard post-quantum name that is not the final NIST algorithm", "Move to final ML-KEM / ML-DSA / SLH-DSA", conf="Medium")
R("COM-SODIUM-BOX", C, ALLCODE, r"\b(crypto_box\w*|nacl\.box|sodium_crypto_box\w*)\b", QV, "key-exchange", "X25519 + XSalsa20-Poly1305 (box)",
  "Public-key encryption using X25519", "Plan a hybrid or ML-KEM based design for long-lived data", fam="classical")
R("COM-SODIUM-SIGN", C, ALLCODE, r"\b(crypto_sign\w*|nacl\.sign|sodium_crypto_sign\w*)\b", QV, "signature", "Ed25519", "Ed25519 signatures",
  "Plan ML-DSA or hybrid for long-lived keys", fam="classical")
R("COM-SODIUM-SECRET", C, ALLCODE, r"\b(crypto_secretbox\w*|nacl\.secretbox|sodium_crypto_secretbox\w*|crypto_aead_\w+)\b", SAFE, "symmetric",
  "XSalsa20/ChaCha20 AEAD", "Authenticated symmetric encryption", "Keep")
# security-context RNG rules (ctx limits the noise)
R("RNG-JS-MATHRANDOM", "rng", JS, r"\bMath\.random\(\)", WEAK, "rng", "Math.random", "Non-cryptographic random numbers near security words",
  "Use crypto.randomBytes / crypto.getRandomValues / crypto.randomUUID", conf="Medium", ctx=CTX_SEC)
R("RNG-PY-RANDOM", "rng", PY, r"\brandom\.(random|randint|choice|choices|getrandbits|randrange|sample)\(", WEAK, "rng", "Python random",
  "Non-cryptographic random numbers near security words", "Use the secrets module or os.urandom", conf="Medium", ctx=CTX_SEC)
R("RNG-GO-MATHRAND", "rng", GO, r"\"math/rand(/v2)?\"", UNK, "rng", "math/rand", "Imports math/rand. Fine for non-security use",
  "If used for keys, tokens or nonces, switch to crypto/rand", conf="Low")
R("RNG-GO-MATHRAND-CALL", "rng", GO, r"\brand\.(Int|Intn|Int31|Int31n|Int63|Int63n|Uint32|Uint64|Float64|Perm|Seed)\((?!\s*rand\.Reader)", WEAK, "rng", "math/rand call",
  "Non-cryptographic random numbers near security words", "Use crypto/rand", conf="Medium", ctx=CTX_SEC, ctx_file=r"\"math/rand")
R("RNG-JAVA-RANDOM", "rng", JAVA, r"\bnew\s+(java\.util\.)?Random\(|ThreadLocalRandom|Math\.random\(\)", WEAK, "rng", "java.util.Random",
  "Non-cryptographic random numbers near security words", "Use SecureRandom", conf="Medium", ctx=CTX_SEC)
R("RNG-CS-RANDOM", "rng", CS, r"\bnew\s+Random\(", WEAK, "rng", "System.Random", "Non-cryptographic random numbers near security words",
  "Use RandomNumberGenerator", conf="Medium", ctx=CTX_SEC)
R("RNG-PHP-RAND", "rng", PHP, r"\b(rand|mt_rand|srand|mt_srand|uniqid|lcg_value)\(", WEAK, "rng", "PHP rand/mt_rand",
  "Non-cryptographic random numbers near security words", "Use random_bytes / random_int", conf="Medium", ctx=CTX_SEC)
R("RNG-RB-RAND", "rng", RB, r"\b(Random\.rand|Kernel\.rand|rand)\(", WEAK, "rng", "Ruby rand", "Non-cryptographic random numbers near security words",
  "Use SecureRandom", conf="Medium", ctx=CTX_SEC)
R("RNG-C-RAND", "rng", CC + SW, r"\b(rand|srand|random|srandom|drand48)\(\)?", WEAK, "rng", "C rand()", "Non-cryptographic random numbers near security words",
  "Use getrandom, RAND_bytes, SecRandomCopyBytes or arc4random", conf="Medium", ctx=CTX_SEC)
R("RNG-RS-FASTRAND", "rng", RS, r"\b(fastrand|SmallRng|seed_from_u64)\b", WEAK, "rng", "Non-crypto Rust RNG", "Non-cryptographic random numbers near security words",
  "Use OsRng or rand::rngs::StdRng seeded from OsRng", conf="Medium", ctx=CTX_SEC)
R("RNG-DART-RANDOM", "rng", DART, r"\bRandom\((?!\s*\)?\.?secure)\s*\d*\s*\)", WEAK, "rng", "dart:math Random", "Non-cryptographic random numbers near security words",
  "Use Random.secure()", conf="Medium", ctx=CTX_SEC)

# ================================================================ JavaScript / TypeScript
R("JS-CREATECIPHER", "js", JS, r"\.(createCipher|createDecipher)\(", WEAK, "symmetric", "createCipher (no IV, key from MD5)",
  "Deprecated Node.js call that derives the key with one round of MD5 and uses no IV (removed in Node 22)", "Use createCipheriv with AES-256-GCM, a random 12-byte nonce and a key from a KDF")
R("JS-RSA-ENCRYPT", "js", JS, r"(publicEncrypt\(|privateDecrypt\(|RSA-OAEP|RSAES-OAEP)", QV, "key-exchange", "RSA (encryption)", "RSA encryption or key wrapping",
  "Plan hybrid or ML-KEM based key exchange", fam="classical")
R("JS-RSA-PKCS1-ENC", "js", JS, r"(RSA_PKCS1_PADDING|RSAES-PKCS1-V1_5)", WEAK, "key-exchange", "RSA PKCS#1 v1.5 encryption",
  "PKCS#1 v1.5 encryption is open to padding oracle attacks", "Use RSA-OAEP, then plan ML-KEM")
R("JS-RSA-SIGN", "js", JS, r"(createSign\(|createVerify\(|RSASSA-PKCS1-v1_5|RSA-PSS|forge\.pki\.rsa|new\s+NodeRSA|generateKeyPair(Sync)?\(\s*['\"]rsa)", QV, "public-key", "RSA",
  "RSA keys or signatures", "Plan ML-DSA or hybrid signatures for long-lived keys", fam="classical")
R("JS-ECDH", "js", JS, r"(createECDH\(|name:\s*['\"]ECDH['\"]|['\"]X25519['\"]|['\"]X448['\"]|generateKeyPair(Sync)?\(\s*['\"](x25519|x448))", QV, "key-exchange", "ECDH/X25519",
  "Elliptic curve key exchange", "Use hybrid X25519MLKEM768 where the stack allows", fam="classical")
R("JS-ECDSA", "js", JS, r"(name:\s*['\"]ECDSA['\"]|['\"]Ed25519['\"]|['\"]Ed448['\"]|generateKeyPair(Sync)?\(\s*['\"](ec|ed25519|ed448)['\"])", QV, "signature", "ECDSA/Ed25519",
  "Elliptic curve signatures", "Plan ML-DSA or hybrid signatures for long-lived keys", fam="classical")
R("JS-DH", "js", JS, r"createDiffieHellman\(\s*(?P<bits>\d+)?", QV, "key-exchange", "Diffie-Hellman", "Finite-field Diffie-Hellman",
  "Use X25519 now and hybrid ML-KEM when possible")
R("JS-HASH-MD5", "js", JS, r"createHash\(\s*['\"]md5['\"]", WEAK, "hash", "MD5", "MD5 hash", "Use SHA-256 (or SHA-3)")
R("JS-HASH-SHA1", "js", JS, r"createHash\(\s*['\"]sha-?1['\"]", WEAK, "hash", "SHA-1", "SHA-1 hash", "Use SHA-256 (or SHA-3)")
R("JS-PW-BCRYPT", "js", JS, r"(require\(\s*['\"]bcrypt(js)?['\"]\s*\)|from\s+['\"]bcrypt(js)?['\"])", SAFE, "password-hash", "bcrypt", "bcrypt password hashing",
  "Keep. Plan Argon2id for new code", fam="bcrypt", cat="pw")
R("JS-PW-ARGON2", "js", JS, r"(require\(\s*['\"]argon2['\"]\s*\)|from\s+['\"]argon2['\"])", SAFE, "password-hash", "Argon2", "Argon2 password hashing", "Keep",
  fam="argon2", cat="pw")
R("JS-PW-SCRYPT", "js", JS, r"\bscrypt(Sync)?\(", SAFE, "password-hash", "scrypt", "scrypt key derivation", "Keep. Check the cost parameters", fam="scrypt", cat="pw")
R("JS-PW-PBKDF2", "js", JS, r"\bpbkdf2(Sync)?\(", SAFE, "password-hash", "PBKDF2", "PBKDF2 key derivation", "Check hash and iteration count", conf="Medium", fam="pbkdf2", cat="pw")
R("JS-TLS-VERIFY-OFF", "js", JS, r"(rejectUnauthorized\s*:\s*false|NODE_TLS_REJECT_UNAUTHORIZED\s*=\s*['\"]?0)", WEAK, "tls-config", "TLS certificate checks off",
  "Server certificate checking is turned off", "Remove it. Trust a private CA with the ca option instead")
R("JS-TLS-LEGACY-METHOD", "js", JS, r"secureProtocol\s*:\s*['\"](SSLv\w+|TLSv1_method|TLSv1_1_method)['\"]", WEAK, "tls-config", "Legacy TLS method",
  "Forces an old TLS version", "Remove secureProtocol and set minVersion to TLSv1.2 or higher", fam="tls-legacy", cat="tls")
R("JS-COOKIE-INSECURE", "js", JS, r"\bsecure\s*:\s*false\b", WEAK, "config", "Session cookie without Secure flag", "Cookie can travel over plain HTTP",
  "Set secure: true", conf="Medium", ctx=r"(?i)(cookie|session)")

# ================================================================ Python
R("PY-RSA-KEY", "python", PY, r"(rsa\.generate_private_key|RSA\.generate\(|RSA\.import_key|rsa\.newkeys|PKCS1_v1_5\.new|pkcs1_15\.new|padding\.(PSS|PKCS1v15)\()", QV, "public-key", "RSA",
  "RSA keys or signatures", "Plan ML-DSA or hybrid for signatures, ML-KEM or hybrid for key exchange", fam="classical")
R("PY-RSA-OAEP", "python", PY, r"(PKCS1_OAEP\.new|padding\.OAEP\()", QV, "key-exchange", "RSA-OAEP", "RSA encryption", "Plan hybrid or ML-KEM", fam="classical")
R("PY-EC-KEY", "python", PY, r"(ec\.generate_private_key|ECC\.generate|ecdsa\.SigningKey|ec\.ECDSA\()", QV, "signature", "ECDSA", "Elliptic curve signatures",
  "Plan ML-DSA or hybrid for long-lived keys", fam="classical")
R("PY-ECDH", "python", PY, r"(ec\.ECDH\(\)|X25519PrivateKey|X448PrivateKey|nacl\.public)", QV, "key-exchange", "ECDH/X25519", "Elliptic curve key exchange",
  "Use hybrid X25519MLKEM768 where the stack allows", fam="classical")
R("PY-ED25519", "python", PY, r"(Ed25519PrivateKey|Ed448PrivateKey)", QV, "signature", "Ed25519", "Ed25519 signatures", "Plan ML-DSA or hybrid for long-lived keys", fam="classical")
R("PY-DH", "python", PY, r"dh\.generate_parameters\((?:[^)]*key_size\s*=\s*(?P<bits>\d+))?", QV, "key-exchange", "Diffie-Hellman", "Finite-field Diffie-Hellman",
  "Use X25519 now and hybrid ML-KEM when possible")
R("PY-HASH-MD5", "python", PY, r"(hashlib\.md5\(|hashlib\.new\(\s*['\"]md5|MD5\.new\()", WEAK, "hash", "MD5", "MD5 hash", "Use SHA-256 (or SHA-3)")
R("PY-HASH-SHA1", "python", PY, r"(hashlib\.sha1\(|hashlib\.new\(\s*['\"]sha1|SHA1\.new\(|\bSHA\.new\()", WEAK, "hash", "SHA-1", "SHA-1 hash", "Use SHA-256 (or SHA-3)")
R("PY-SSL-LEGACY", "python", PY, r"ssl\.PROTOCOL_(SSLv2|SSLv3|SSLv23|TLSv1|TLSv1_1)\b", WEAK, "tls-config", "Legacy TLS method", "Forces or allows an old TLS version",
  "Use ssl.create_default_context() and set minimum_version to TLSv1_2 or higher", fam="tls-legacy", cat="tls")
R("PY-TLS-VERIFY-OFF", "python", PY, r"(ssl\._create_unverified_context|\bverify\s*=\s*False|CERT_NONE|check_hostname\s*=\s*False)", WEAK, "tls-config", "TLS certificate checks off",
  "Server certificate checking is turned off", "Remove it. Trust a private CA with a CA bundle instead", neg=r"jwt\.decode\(|\bdecode\([^)]*\bverify\s*=")
R("PY-PARAMIKO", "python", PY, r"paramiko\.(RSAKey|DSSKey|ECDSAKey|Ed25519Key)", QV, "signature", "SSH key (paramiko)", "SSH key use",
  "Use Ed25519 now. Plan hybrid PQ SSH key exchange on the server side", conf="Medium", fam="classical")
R("PY-PARAMIKO-AUTOADD", "python", PY, r"AutoAddPolicy\(\)", WEAK, "tls-config", "SSH host keys not checked", "Accepts any SSH host key", "Use RejectPolicy and a known_hosts file")
R("PY-PW-BCRYPT", "python", PY, r"(bcrypt\.(hashpw|gensalt)|passlib\.hash\.bcrypt|CryptContext\([^)]*bcrypt)", SAFE, "password-hash", "bcrypt", "bcrypt password hashing", "Keep. Plan Argon2id for new code", fam="bcrypt", cat="pw")
R("PY-PW-ARGON2", "python", PY, r"(\bargon2\b|PasswordHasher\()", SAFE, "password-hash", "Argon2", "Argon2 password hashing", "Keep", fam="argon2", cat="pw")
R("PY-PW-PBKDF2", "python", PY, r"(PBKDF2HMAC|pbkdf2_hmac|pbkdf2_sha256)", SAFE, "password-hash", "PBKDF2", "PBKDF2 key derivation", "Check hash and iteration count", conf="Medium", fam="pbkdf2", cat="pw")
R("PY-PW-WEAKHASH", "python", PY, r"passlib\.hash\.(md5_crypt|sha1_crypt|des_crypt|plaintext|ldap_md5|hex_md5|hex_sha1|ldap_sha1)", WEAK, "password-hash", "Weak password scheme",
  "A weak password hashing scheme", "Migrate to Argon2id with rehash-on-login", fam="fastHash", cat="pw")
R("PY-FERNET", "python", PY, r"\bFernet\(", SAFE, "symmetric", "Fernet (AES-128-CBC + HMAC)", "Authenticated symmetric encryption", "Keep", conf="Medium")

# ================================================================ Go
R("GO-RSA-KEY", "go", GO, r"rsa\.(GenerateKey|SignPSS|SignPKCS1v15|VerifyPSS|VerifyPKCS1v15)\(", QV, "public-key", "RSA", "RSA keys or signatures",
  "Plan ML-DSA or hybrid signatures", fam="classical")
R("GO-RSA-OAEP", "go", GO, r"rsa\.(EncryptOAEP|DecryptOAEP)\(", QV, "key-exchange", "RSA-OAEP", "RSA encryption", "Plan hybrid or ML-KEM", fam="classical")
R("GO-RSA-PKCS1-ENC", "go", GO, r"rsa\.(EncryptPKCS1v15|DecryptPKCS1v15)\(", WEAK, "key-exchange", "RSA PKCS#1 v1.5 encryption", "PKCS#1 v1.5 encryption is open to padding oracle attacks", "Use OAEP, then plan ML-KEM")
R("GO-ECDSA", "go", GO, r"(ecdsa\.(GenerateKey|Sign|SignASN1|Verify)\(|ed25519\.(GenerateKey|Sign|Verify)\()", QV, "signature", "ECDSA/Ed25519", "Elliptic curve signatures", "Plan ML-DSA or hybrid", fam="classical")
R("GO-ECDH", "go", GO, r"(ecdh\.(P256|P384|P521|X25519)\(\)|curve25519\.X25519\()", QV, "key-exchange", "ECDH/X25519", "Elliptic curve key exchange", "Use hybrid X25519MLKEM768 where the stack allows", fam="classical")
R("GO-HASH-MD5", "go", GO, r"\"crypto/md5\"", WEAK, "hash", "MD5", "Imports crypto/md5", "Use SHA-256 (or SHA-3)")
R("GO-HASH-SHA1", "go", GO, r"\"crypto/sha1\"", WEAK, "hash", "SHA-1", "Imports crypto/sha1", "Use SHA-256 (or SHA-3)")
R("GO-DES-RC4", "go", GO, r"\"crypto/(des|rc4)\"", WEAK, "symmetric", "DES/RC4", "Imports crypto/des or crypto/rc4", "Use AES-256-GCM", fam="sym-weak", cat="sym")
R("GO-TLS-VERIFY-OFF", "go", GO, r"InsecureSkipVerify:\s*true", WEAK, "tls-config", "TLS certificate checks off", "Server certificate checking is turned off", "Remove it. Add the private CA to RootCAs instead")
R("GO-TLS-WEAK-CIPHER", "go", GO, r"tls\.TLS_\w*(RC4|3DES)\w*", WEAK, "tls-config", "Weak TLS cipher suite", "Allows RC4 or 3DES cipher suites", "Remove the suite", fam="sym-weak", cat="sym")
R("GO-AEAD-GCM", "go", GO, r"cipher\.NewGCM\(", SAFE, "symmetric", "AES-GCM", "Authenticated AES encryption", "Keep. Check that nonces are never reused", fam="sym-aead", cat="sym")
R("GO-CBC-CTR", "go", GO, r"cipher\.(NewCBCEncrypter|NewCBCDecrypter|NewCTR|NewCFBEncrypter|NewCFBDecrypter|NewOFB)\(", UNK, "symmetric", "AES block mode without authentication",
  "A block mode with no built-in authentication", "Move to AES-GCM, or confirm a MAC is applied", conf="Medium", cat="sym")
R("GO-XCRYPTO-PW", "go", GO, r"\"golang\.org/x/crypto/(bcrypt|argon2|scrypt|pbkdf2)\"", SAFE, "password-hash", "x/crypto password hashing", "Password hashing library", "Keep", conf="Medium")
R("GO-XCRYPTO-OLD", "go", GO, r"\"golang\.org/x/crypto/(blowfish|cast5|tea|xtea|twofish|md4|ripemd160)\"", WEAK, "symmetric", "Legacy x/crypto algorithm", "Legacy algorithm", "Use AES-256-GCM or SHA-256", conf="Medium", fam="sym-weak", cat="sym")
R("GO-SSH-INSECURE", "go", GO, r"ssh\.InsecureIgnoreHostKey\(\)", WEAK, "tls-config", "SSH host keys not checked", "Accepts any SSH host key", "Use a known_hosts callback")

# ================================================================ Java / Kotlin / Android
R("JAVA-CIPHER-AES-DEFAULT", "java", JAVA, r"Cipher\.getInstance\(\s*\"AES\"\s*\)", WEAK, "symmetric", "AES (default mode is ECB)", "Plain \"AES\" selects ECB mode in the JDK", "Use AES/GCM/NoPadding", fam="sym-weak", cat="sym")
R("JAVA-RSA-PKCS1", "java", JAVA, r"Cipher\.getInstance\(\s*\"RSA(/[A-Z]+/PKCS1Padding)?\"\s*\)", WEAK, "key-exchange", "RSA PKCS#1 v1.5 encryption", "PKCS#1 v1.5 encryption is open to padding oracle attacks (plain \"RSA\" uses it)", "Use RSA/ECB/OAEPWithSHA-256AndMGF1Padding, then plan ML-KEM")
R("JAVA-RSA-OAEP", "java", JAVA, r"Cipher\.getInstance\(\s*\"RSA/[A-Z]+/OAEP[\w-]*\"", QV, "key-exchange", "RSA-OAEP", "RSA encryption", "Plan hybrid or ML-KEM", fam="classical")
R("JAVA-KEYPAIRGEN", "java", JAVA, r"KeyPairGenerator\.getInstance\(\s*\"(RSA|EC|DH|DiffieHellman|Ed25519|X25519|EdDSA|XDH|ECDSA)\"", QV, "public-key", "RSA/EC/DH key pair", "Classical public-key pair",
  "Plan ML-DSA or ML-KEM (or hybrid)", fam="classical")
R("JAVA-DSA", "java", JAVA, r"(KeyPairGenerator|Signature)\.getInstance\(\s*\"(DSA|SHA1withDSA|SHA256withDSA)\"", WEAK, "signature", "DSA", "DSA is no longer approved for new signatures", "Use ECDSA or Ed25519 now, ML-DSA later", conf="Medium")
R("JAVA-SIG-WEAK", "java", JAVA, r"Signature\.getInstance\(\s*\"(MD5withRSA|MD2withRSA|SHA1withRSA|SHA1withECDSA)\"", WEAK, "signature", "Signature with MD5/SHA-1", "Signature uses a broken hash", "Use SHA256withRSA, SHA256withECDSA or Ed25519", fam="classical")
R("JAVA-SIG", "java", JAVA, r"Signature\.getInstance\(\s*\"(SHA(256|384|512)with(RSA|ECDSA)|RSASSA-PSS|Ed25519|EdDSA)\"", QV, "signature", "RSA/ECDSA/EdDSA signature", "Classical signature", "Plan ML-DSA or hybrid", fam="classical")
R("JAVA-KEYAGREEMENT", "java", JAVA, r"KeyAgreement\.getInstance\(\s*\"(DH|DiffieHellman|ECDH|X25519|XDH)\"", QV, "key-exchange", "DH/ECDH/X25519", "Classical key agreement", "Plan ML-KEM or hybrid", fam="classical")
R("JAVA-MD-WEAK", "java", JAVA, r"MessageDigest\.getInstance\(\s*\"(MD5|MD2|SHA-?1)\"", WEAK, "hash", "MD5/SHA-1", "Broken hash", "Use SHA-256 (or SHA-3)")
R("JAVA-TLS-LEGACY", "java", JAVA, r"(SSLContext\.getInstance\(\s*\"(SSL|SSLv3|TLSv1|TLSv1\.1)\"|setEnabledProtocols\([^)]*\"(SSLv3|TLSv1|TLSv1\.1)\")", WEAK, "tls-config", "Legacy TLS version", "Allows an old TLS version",
  "Use TLSv1.3 (or TLSv1.2 as a minimum)", fam="tls-legacy", cat="tls")
R("JAVA-TRUSTALL-MANAGER", "java", JAVA, r"(checkServerTrusted|checkClientTrusted)\s*\([^)]*\)\s*(throws\s+[\w.,\s]+)?\{\s*\}|getAcceptedIssuers\s*\(\s*\)\s*\{\s*return\s+(null|new\s+(java\.security\.cert\.)?X509Certificate\[\s*0\s*\])", WEAK, "tls-config", "Trust-all TLS manager",
  "A trust manager that accepts every certificate", "Remove it. Trust a private CA in the trust store instead", conf="Medium")
R("JAVA-TLS-VERIFY-OFF", "java", JAVA, r"(NoopHostnameVerifier|ALLOW_ALL_HOSTNAME_VERIFIER|TrustAllStrategy|TrustSelfSignedStrategy|InsecureTrustManagerFactory|TrustAllCerts)", WEAK, "tls-config", "TLS certificate checks off",
  "Certificate or hostname checks are turned off", "Remove it. Trust a private CA in a trust store instead")
R("JAVA-SPRING-PW-SAFE", "java", JAVA, r"(BCryptPasswordEncoder|Argon2PasswordEncoder|SCryptPasswordEncoder|Pbkdf2PasswordEncoder)", SAFE, "password-hash", "Spring password encoder", "Strong password hashing", "Keep. Plan Argon2id", fam="bcrypt", cat="pw", conf="Medium")
R("JAVA-SPRING-PW-WEAK", "java", JAVA, r"(NoOpPasswordEncoder|MessageDigestPasswordEncoder|StandardPasswordEncoder|Md4PasswordEncoder|LdapShaPasswordEncoder)", WEAK, "password-hash", "Weak Spring password encoder", "Weak or plain password storage",
  "Move to Argon2id with rehash-on-login", fam="fastHash", cat="pw")
R("JAVA-SPRING-TLS-PROPS", "java", ("*.properties", "*.yml", "*.yaml"), r"(?i)ssl\.(enabled-protocols|protocol)\s*[:=]\s*(?P<list>.+)", WEAK, "tls-config", "Spring TLS protocols", "Spring Boot TLS protocol list", "Allow only TLSv1.2 and TLSv1.3",
  mapper=m_tls_list, cat="tls")
R("JAVA-BOUNCYCASTLE", "java", JAVA, r"(Security\.addProvider\(\s*new\s+BouncyCastle\w*Provider|org\.bouncycastle\.jce\.provider)", UNK, "other", "BouncyCastle provider", "BouncyCastle is registered. Algorithms are named in other findings",
  "Keep BouncyCastle current. Use its ML-KEM/ML-DSA support for PQ work", conf="Medium")
R("ANDROID-KEYSTORE-KEY", "android", JAVA, r"KeyProperties\.KEY_ALGORITHM_(RSA|EC)\b", QV, "public-key", "RSA/EC (Android Keystore)", "Hardware-backed classical key", "Plan migration when Keystore supports PQ", conf="Medium", fam="classical")
R("ANDROID-ECB", "android", JAVA, r"KeyProperties\.BLOCK_MODE_ECB", WEAK, "symmetric", "ECB mode (Android Keystore)", "ECB mode leaks patterns", "Use BLOCK_MODE_GCM", fam="sym-weak", cat="sym")
R("ANDROID-TINK-AEAD", "android", JAVA, r"(AeadKeyTemplates\.AES(128|256)_(GCM|CTR_HMAC_SHA256|EAX)|AesGcmKeyManager)", SAFE, "symmetric", "Tink AEAD", "Authenticated encryption via Tink", "Keep", fam="sym-aead", cat="sym")
R("ANDROID-TINK-SIGN", "android", JAVA, r"(SignatureKeyTemplates\.(ECDSA|ED25519|RSA)\w*|HybridKeyTemplates\.\w*ECIES\w*)", QV, "signature", "Tink classical public-key", "Classical signatures or ECIES", "Plan PQ templates when Tink supports them", conf="Medium", fam="classical")
R("ANDROID-CLEARTEXT", "android", ("androidmanifest.xml", "network_security_config*.xml"), r"(usesCleartextTraffic\s*=\s*\"true\"|cleartextTrafficPermitted\s*=\s*\"true\")", WEAK, "tls-config", "Cleartext traffic allowed", "App allows plain HTTP", "Set it to false", fam="tls-legacy", cat="tls")

# ================================================================ C# / .NET
R("CS-RSA", "dotnet", CS, r"(RSA\.Create|RSACryptoServiceProvider|RSACng)\((?:\s*(?P<bits>\d{3,5}))?", QV, "public-key", "RSA", "RSA keys", "Plan ML-DSA/ML-KEM (ML-KEM and ML-DSA are in .NET 10, per a Microsoft blog)", fam="classical")
R("CS-RSA-PKCS1-ENC", "dotnet", CS, r"RSAEncryptionPadding\.Pkcs1|\.Encrypt\([^)]*,\s*false\)", WEAK, "key-exchange", "RSA PKCS#1 v1.5 encryption", "PKCS#1 v1.5 encryption is open to padding oracle attacks", "Use OAEP, then plan ML-KEM", conf="Medium")
R("CS-ECDSA", "dotnet", CS, r"(ECDsa\.Create|ECDsaCng|ECCurve\.)", QV, "signature", "ECDSA", "Elliptic curve signatures", "Plan ML-DSA or hybrid", fam="classical")
R("CS-ECDH", "dotnet", CS, r"(ECDiffieHellman(Cng)?\.Create|ECDiffieHellmanCng|new ECDiffieHellman)", QV, "key-exchange", "ECDH", "Elliptic curve key exchange", "Plan ML-KEM or hybrid", fam="classical")
R("CS-HASH-MD5", "dotnet", CS, r"(MD5\.Create|MD5CryptoServiceProvider|HashAlgorithmName\.MD5)", WEAK, "hash", "MD5", "MD5 hash", "Use SHA-256 (or SHA-3)")
R("CS-HASH-SHA1", "dotnet", CS, r"(SHA1\.Create|SHA1CryptoServiceProvider|SHA1Managed|HashAlgorithmName\.SHA1)", WEAK, "hash", "SHA-1", "SHA-1 hash", "Use SHA-256 (or SHA-3)")
R("CS-AES-DEFAULT", "dotnet", CS, r"(Aes\.Create\(|AesManaged|AesCryptoServiceProvider)", UNK, "symmetric", "AES (default mode is CBC)", "Default AES mode is CBC without authentication", "Use AesGcm", conf="Medium", cat="sym")
R("CS-TLS-LEGACY", "dotnet", CS, r"SecurityProtocolType\.(Ssl3|Tls|Tls11)\b", WEAK, "tls-config", "Legacy TLS version", "Allows an old TLS version", "Use SecurityProtocolType.SystemDefault or Tls13", fam="tls-legacy", cat="tls")
R("CS-TLS-VERIFY-OFF", "dotnet", CS, r"(DangerousAcceptAnyServerCertificateValidator|ServerCertificateValidationCallback\s*[+=]\s*[^;]*(true|delegate))", WEAK, "tls-config", "TLS certificate checks off", "Certificate checks are turned off or overridden", "Remove it. Trust a private CA in the machine store instead", conf="Medium")
R("CS-PW", "dotnet", CS, r"(Rfc2898DeriveBytes|PasswordHasher<|BCrypt\.Net|Konscious\.Security\.Cryptography)", UNK, "password-hash", "PBKDF2 / bcrypt / Argon2 (.NET)", "Password hashing library", "Check the hash, iterations and salt. Prefer Argon2id", conf="Medium", cat="pw")

# ================================================================ Rust
R("RS-RSA", "rust", RS, r"(\bRsaPrivateKey\b|\bRsaPublicKey\b|ring::rsa|signature::RSA_\w+|openssl::rsa)", QV, "public-key", "RSA", "RSA keys or signatures", "Plan ML-DSA or hybrid", fam="classical")
R("RS-EC", "rust", RS, r"(\bp256::|\bp384::|\bk256::|signature::ECDSA_\w+|signature::ED25519|ed25519_dalek|agreement::(X25519|ECDH_\w+)|x25519_dalek)", QV, "public-key", "ECDSA/Ed25519/X25519", "Elliptic curve keys", "Plan ML-DSA/ML-KEM or hybrid", fam="classical")
R("RS-HASH-WEAK", "rust", RS, r"(\bmd5::|\bMd5\b|\bsha1::|\bSha1\b)", WEAK, "hash", "MD5/SHA-1", "Broken hash", "Use SHA-256 (or SHA-3)", conf="Medium")
R("RS-AEAD", "rust", RS, r"(aead::(AES_256_GCM|AES_128_GCM|CHACHA20_POLY1305)|\bAes256Gcm\b|\bAes128Gcm\b|\bChaCha20Poly1305\b)", SAFE, "symmetric", "AEAD cipher", "Authenticated encryption", "Keep. Check that nonces are never reused", fam="sym-aead", cat="sym")
R("RS-TLS-VERIFY-OFF", "rust", RS, r"(danger_accept_invalid_certs\(\s*true\s*\)|danger_accept_invalid_hostnames\(\s*true\s*\)|\.dangerous\(\))", WEAK, "tls-config", "TLS certificate checks off", "Certificate checks are turned off", "Remove it. Add the private CA as a root instead")
R("RS-RUSTLS", "rust", RS, r"\brustls::(ClientConfig|ServerConfig)", QV, "tls-config", "rustls TLS", "TLS via rustls (classical groups unless a PQ provider is set)", "Enable a hybrid ML-KEM group in the crypto provider if your rustls version offers one", conf="Medium", fam="classical")

# ================================================================ C / C++
R("C-OPENSSL-RSA", "cpp", CC, r"(RSA_generate_key\w*|RSA_public_encrypt|RSA_private_decrypt|EVP_PKEY_RSA\b|EVP_PKEY_CTX_set_rsa_keygen_bits\(\s*\w+\s*,\s*(?P<bits>\d+))", QV, "public-key", "RSA", "RSA keys", "Plan ML-DSA/ML-KEM (OpenSSL 3.5+) or hybrid", fam="classical")
R("C-RSA-PKCS1-ENC", "cpp", CC, r"RSA_PKCS1_PADDING", WEAK, "key-exchange", "RSA PKCS#1 v1.5 encryption", "PKCS#1 v1.5 encryption is open to padding oracle attacks", "Use RSA_PKCS1_OAEP_PADDING, then plan ML-KEM")
R("C-OPENSSL-EC", "cpp", CC, r"(EC_KEY_new_by_curve_name|EVP_PKEY_EC\b|ECDH_compute_key|EVP_PKEY_X25519|EVP_PKEY_ED25519|ECDSA_sign|DH_generate_parameters\w*|EVP_PKEY_DH\b)", QV, "public-key", "ECDSA/ECDH/DH", "Classical public-key use", "Plan ML-KEM/ML-DSA or hybrid", fam="classical")
R("C-HASH-WEAK", "cpp", CC, r"(EVP_(md5|sha1)\(\)|\b(MD5|SHA1)_(Init|Update|Final)\b|mbedtls_(md5|sha1)\w*|wc_(Md5|InitSha|ShaHash)\w*)", WEAK, "hash", "MD5/SHA-1", "Broken hash", "Use SHA-256 (or SHA-3)")
R("C-MBEDTLS-WOLF-PK", "cpp", CC, r"(mbedtls_(rsa|ecdsa|ecdh|dhm)_\w+|wc_(Rsa|Ecc|Dh)\w+)", QV, "public-key", "RSA/ECC/DH (mbedTLS, wolfSSL)", "Classical public-key use", "Plan ML-KEM/ML-DSA (check library version)", conf="Medium", fam="classical")
R("C-TLS-LEGACY", "cpp", CC, r"(SSLv23_(client_|server_)?method|SSLv3_method|TLSv1_method|TLSv1_1_method|DTLSv1_method|wolfSSLv23\w*|wolfTLSv1_method)", WEAK, "tls-config", "Legacy TLS method", "Selects an old TLS version",
  "Use TLS_method() and set the minimum to TLS1_2_VERSION", fam="tls-legacy", cat="tls")
R("C-TLS-MINPROTO-LEGACY", "cpp", CC, r"set_min_proto_version\(\s*\w+\s*,\s*(SSL3_VERSION|TLS1_VERSION|TLS1_1_VERSION)", WEAK, "tls-config", "Legacy TLS minimum", "Allows an old TLS version", "Set the minimum to TLS1_2_VERSION", fam="tls-legacy", cat="tls")
R("C-TLS-VERIFY-OFF", "cpp", CC, r"SSL_VERIFY_NONE", WEAK, "tls-config", "TLS certificate checks off", "Certificate checks are turned off", "Use SSL_VERIFY_PEER")

# ================================================================ PHP
R("PHP-OPENSSL-PKEY", "php", PHP, r"\b(openssl_pkey_new|openssl_public_encrypt|openssl_private_decrypt|openssl_sign|openssl_verify|openssl_dh_compute_key)\(", QV, "public-key", "RSA/EC (openssl_*)", "Classical public-key use", "Plan ML-DSA/ML-KEM or hybrid", fam="classical")
R("PHP-PKCS1-ENC", "php", PHP, r"OPENSSL_PKCS1_PADDING", WEAK, "key-exchange", "RSA PKCS#1 v1.5 encryption", "PKCS#1 v1.5 encryption is open to padding oracle attacks", "Use OPENSSL_PKCS1_OAEP_PADDING, then plan ML-KEM")
R("PHP-HASH-WEAK", "php", PHP, r"(\b(md5|sha1)\(|OPENSSL_ALGO_(SHA1|MD5)|hash\(\s*['\"](md5|sha1)['\"])", WEAK, "hash", "MD5/SHA-1", "Broken hash", "Use hash('sha256', ...)")
R("PHP-MCRYPT", "php", PHP, r"\bmcrypt_\w+\(", WEAK, "symmetric", "mcrypt", "The mcrypt extension is removed from PHP", "Use sodium or openssl with AES-256-GCM", fam="sym-weak", cat="sym")
R("PHP-PW-HASH", "php", PHP, r"\bpassword_hash\(", SAFE, "password-hash", "password_hash", "PHP password hashing (bcrypt or Argon2)", "Keep. Prefer PASSWORD_ARGON2ID", fam="bcrypt", cat="pw")
R("PHP-SODIUM-PWHASH", "php", PHP, r"sodium_crypto_pwhash\w*", SAFE, "password-hash", "Argon2 (sodium)", "Argon2 password hashing", "Keep", fam="argon2", cat="pw")
R("PHP-TLS-VERIFY-OFF", "php", PHP, r"(CURLOPT_SSL_VERIFY(PEER|HOST)\s*,\s*(false|0)|['\"]verify_peer(_name)?['\"]\s*=>\s*false)", WEAK, "tls-config", "TLS certificate checks off", "Certificate checks are turned off", "Remove it")
R("PHP-TLS-LEGACY", "php", PHP, r"(STREAM_CRYPTO_METHOD_(SSLv\w+|TLSv1_0\w*|TLSv1_1\w*)|CURL_SSLVERSION_(SSLv\w+|TLSv1_0|TLSv1_1))", WEAK, "tls-config", "Legacy TLS version", "Allows an old TLS version", "Use TLS 1.2 or 1.3", fam="tls-legacy", cat="tls")

# ================================================================ Ruby
R("RB-PKEY", "ruby", RB, r"OpenSSL::PKey::(RSA|EC|DH)\b", QV, "public-key", "RSA/EC/DH", "Classical public-key use", "Plan ML-DSA/ML-KEM or hybrid", fam="classical")
R("RB-DSA", "ruby", RB, r"OpenSSL::PKey::DSA\b", WEAK, "signature", "DSA", "DSA is no longer approved for new signatures", "Use ECDSA or Ed25519 now", conf="Medium")
R("RB-HASH-WEAK", "ruby", RB, r"(Digest::(MD5|SHA1)|OpenSSL::Digest::(MD5|SHA1)|OpenSSL::Digest\.new\(\s*['\"](md5|sha1)['\"])", WEAK, "hash", "MD5/SHA-1", "Broken hash", "Use Digest::SHA256")
R("RB-PW-BCRYPT", "ruby", RB, r"BCrypt::Password", SAFE, "password-hash", "bcrypt", "bcrypt password hashing", "Keep. Plan Argon2id", fam="bcrypt", cat="pw")
R("RB-TLS-VERIFY-OFF", "ruby", RB, r"OpenSSL::SSL::VERIFY_NONE", WEAK, "tls-config", "TLS certificate checks off", "Certificate checks are turned off", "Use VERIFY_PEER")
R("RB-TLS-LEGACY", "ruby", RB, r"ssl_version\s*=\s*:?['\"]?(SSLv\w+|TLSv1|TLSv1_1)\b", WEAK, "tls-config", "Legacy TLS version", "Allows an old TLS version", "Use min_version = TLS1_2_VERSION", fam="tls-legacy", cat="tls")

# ================================================================ Swift / Objective-C / iOS
R("SW-HASH-WEAK", "swift", SW, r"(Insecure\.(MD5|SHA1)|CC_MD5\(|CC_SHA1\(|CC_SHA1_\w+)", WEAK, "hash", "MD5/SHA-1", "Broken hash", "Use SHA256 from CryptoKit")
R("SW-CIPHER-WEAK", "swift", SW, r"(kCCAlgorithmRC4|kCCOptionECBMode|kCCAlgorithmDES)", WEAK, "symmetric", "DES/RC4/ECB (CommonCrypto)", "Weak cipher or mode", "Use AES.GCM or ChaChaPoly from CryptoKit", fam="sym-weak", cat="sym")
R("SW-CRYPTOKIT-PK", "swift", SW, r"(Curve25519\.(KeyAgreement|Signing)|P256\.(KeyAgreement|Signing)|P384\.(KeyAgreement|Signing)|P521\.(KeyAgreement|Signing))", QV, "public-key", "Curve25519/P-256/P-384/P-521", "Elliptic curve keys", "Plan MLKEM/MLDSA from CryptoKit (check the minimum OS version)", fam="classical")
R("SW-SECKEY", "swift", SW, r"(kSecAttrKeyTypeRSA|kSecAttrKeyTypeEC\w*|SecKeyCreateRandomKey)", QV, "public-key", "RSA/EC (Security framework)", "Classical Keychain keys", "Plan migration when the OS offers post-quantum keys", conf="Medium", fam="classical")
R("SW-AEAD", "swift", SW, r"(AES\.GCM|ChaChaPoly)\b", SAFE, "symmetric", "AES-GCM / ChaChaPoly", "Authenticated encryption", "Keep", fam="sym-aead", cat="sym")
R("SW-KEYCHAIN-ALWAYS", "swift", SW, r"kSecAttrAccessibleAlways\w*", WEAK, "key-material", "Keychain item readable when locked", "Data protection is weak for this item", "Use kSecAttrAccessibleWhenUnlockedThisDeviceOnly", conf="Medium")
R("SW-ATS-OFF", "swift", ("info.plist",), r"NSAllowsArbitraryLoads", WEAK, "tls-config", "App Transport Security off", "Allows plain HTTP connections", "Remove it and use HTTPS only", conf="Medium", fam="tls-legacy", cat="tls")
R("SW-TLS-LEGACY", "swift", SW, r"(kSSLProtocol(2|3|All)\b|tlsMinimumSupportedProtocolVersion\s*=\s*\.TLSv1[01]\b)", WEAK, "tls-config", "Legacy TLS version", "Allows an old TLS version", "Use TLS 1.2 or higher", fam="tls-legacy", cat="tls")

# ================================================================ Dart / Flutter
R("DART-HASH-WEAK", "dart", DART, r"\b(md5|sha1)\.convert\(", WEAK, "hash", "MD5/SHA-1", "Broken hash", "Use sha256")
R("DART-PK", "dart", DART, r"(RSAKeyGenerator|ECDSASigner|ECDHBasicAgreement|Ed25519\(\)|X25519\(\)|Ecdsa\.p\d+\(|Ecdh\.p\d+\(|\bRsaPss\b|\bRsaSsaPkcs1v15\b)", QV, "public-key", "RSA/EC (Dart)", "Classical public-key use", "Plan ML-DSA/ML-KEM when packages support them", conf="Medium", fam="classical")
R("DART-TLS-VERIFY-OFF", "dart", DART, r"badCertificateCallback\s*=\s*[^;]*=>\s*true", WEAK, "tls-config", "TLS certificate checks off", "Certificate checks are turned off", "Remove it. Pin or trust a private CA")
R("DART-SECURE-STORAGE", "dart", DART, r"FlutterSecureStorage", UNK, "key-material", "Platform secure storage", "Uses Keychain or Keystore through a plugin", "Check which accessibility options are set", conf="Medium")

# ================================================================ TLS settings that work in any language or config
T = "tls-config"
R("TLS-MIN-VERSION", T, ANYCFG,
  r"(?i)\b(?:min(?:imum)?[_-]?(?:tls|protocol|ssl)[_-]?version|minimum_version|minprotocolversion|tls_minimum_protocol_version|minversion|ssl[_-]?min[_-]?protocol[_-]?version|ssl[_-]?min[_-]?ver|min[_-]?tls)\b[\"']?(?:\s*[:=]\s*|\s+)[\"']?(?P<ver>[A-Za-z_.0-9]*?(?:ssl|tls|1\.[0-3]|1_[0-3])[A-Za-z_.0-9]*)",
  WEAK, "tls-config", "TLS minimum version", "Sets the lowest TLS version allowed", "Set the minimum to TLS 1.2 (TLS 1.3 where clients allow)", mapper=m_tls_version, cat="tls")

# ================================================================ Web servers and proxies
W = "web-servers"
R("WS-NGINX-PROTOCOLS", W, CONF, r"^\s*ssl_protocols\s+(?P<list>[^;]+);", WEAK, "tls-config", "nginx ssl_protocols", "TLS versions nginx accepts", "Use: ssl_protocols TLSv1.2 TLSv1.3;", mapper=m_tls_list, cat="tls")
R("WS-APACHE-PROTOCOL", W, CONF, r"^\s*SSLProtocol\s+(?P<list>.+)", WEAK, "tls-config", "Apache SSLProtocol", "TLS versions Apache accepts", "Use: SSLProtocol -all +TLSv1.2 +TLSv1.3", mapper=m_apache_protocols, cat="tls")
R("WS-CIPHERS", W, CONF, r"(?i)^\s*(?:ssl_ciphers|SSLCipherSuite|ssl-default-bind-ciphers|ssl-default-server-ciphers)\s+[\"']?(?P<list>[^;\"'\s]+)", WEAK, "tls-config", "Cipher list", "Cipher suites the server accepts",
  "Remove RC4, 3DES, DES, MD5, NULL, EXPORT and anonymous suites", mapper=m_cipher_list, cat="sym")
R("WS-CURVES", W, CONF, r"(?i)^\s*(?:ssl_ecdh_curve|ssl-default-bind-curves|curves)\s+(?P<list>[^;]+)", QV, "tls-config", "Key exchange groups", "Groups used for TLS key exchange",
  "Add X25519MLKEM768 first once the library supports it (OpenSSL 3.5+)", mapper=m_curves, conf="Medium")
R("WS-HAPROXY-VER", W, CONF, r"(?i)\b(force-(?P<ver>sslv3|tlsv1[01]))\b", WEAK, "tls-config", "HAProxy forced legacy version", "Forces an old TLS version", "Remove it. Use ssl-min-ver TLSv1.2", mapper=m_tls_version, cat="tls")
R("WS-CADDY-PROTOCOLS", W, CONF, r"(?i)^\s*protocols\s+(?P<list>tls[\d.\s]*\btls[\d.]+|tls[\d.]+)\s*$", WEAK, "tls-config", "Caddy protocols", "TLS versions Caddy accepts", "Use: protocols tls1.2 tls1.3", mapper=m_tls_list, cat="tls")
R("WS-ENVOY-TLS", W, YAML, r"(?i)\btls_(?:minimum|maximum)_protocol_version\s*:\s*(?P<ver>\w+)", WEAK, "tls-config", "Envoy TLS version", "TLS version limit", "Set the minimum to TLSv1_2", mapper=m_tls_version, cat="tls")

# ================================================================ Databases
D = "databases"
R("DB-SSLMODE", D, ANYCFG, r"(?i)\bsslmode\s*[=:]\s*[\"']?(?P<m>disable|allow|prefer|require|verify-ca|verify-full)\b", WEAK, "tls-config", "PostgreSQL sslmode", "How the client uses TLS to the database",
  "Use sslmode=verify-full", mapper=m_sslmode)
R("DB-MYSQL-SSLMODE", D, ANYCFG, r"(?i)\bssl[-_]?mode\s*[=:]\s*[\"']?(?P<m>DISABLED|PREFERRED|REQUIRED|VERIFY_CA|VERIFY_IDENTITY)\b", WEAK, "tls-config", "MySQL ssl-mode", "How the client uses TLS to the database",
  "Use VERIFY_IDENTITY", mapper=m_sslmode)
R("DB-TLS-OFF", D, ANYCFG, r"(?i)\b(?:useSSL|requireSSL|ssl|tls|sslEnabled|encrypt)\s*[=:]\s*[\"']?(?:false|0|off|no|optional)\b", WEAK, "tls-config", "Database TLS off", "TLS to the database is switched off",
  "Turn TLS on and verify the server certificate", ctx=r"(?i)(mongodb|mysql|postgres|jdbc|sqlserver|database|redis|amqp|\bdb[_.])", conf="Medium")
R("DB-TLS-INSECURE", D, ANYCFG, r"(?i)\b(?:tlsInsecure|tlsAllowInvalidCertificates|tlsAllowInvalidHostnames|TrustServerCertificate|verifyServerCertificate)\s*[=:]\s*[\"']?(?:true|yes|false)\b", WEAK, "tls-config",
  "Database certificate checks off", "Server certificate checking is turned off",
  "Trust the real CA instead", conf="Medium", ctx=r"(?i)(?:tlsInsecure|tlsAllowInvalid\w+|TrustServerCertificate)\s*[=:]\s*[\"']?(?:true|yes)|verifyServerCertificate\s*[=:]\s*[\"']?false")
R("DB-PLAIN-SCHEME", D, ANYCFG, r"(?i)\b(?:redis|amqp|ldap|ftp|mqtt)://[^\s\"'/]*?(?!localhost|127\.0\.0\.1|\[::1\])[A-Za-z0-9.-]+\.[A-Za-z]{2,}", WEAK, "tls-config", "Plain-text service URL",
  "A service URL without TLS (redis, amqp, ldap, ftp, mqtt) points to a non-local host", "Use rediss://, amqps://, ldaps://, sftp:// or mqtts://", conf="Medium")

# ================================================================ IaC, Kubernetes and service mesh
I = "iac"
R("IAC-KEY-ALGO", I, IACF, r"(?i)\balgorithm[\"']?\s*[:=]\s*[\"']?(RSA|ECDSA|ED25519)[\"']?\s*$", QV, "public-key", "RSA/ECDSA/Ed25519 (key algorithm setting)", "Key or certificate algorithm setting",
  "Plan ML-DSA or hybrid certificates once the toolchain supports them", fam="classical")
R("IAC-RSA-BITS", I, IACF, r"(?i)\b(rsa_?bits|key_?size)[\"']?\s*[:=]\s*[\"']?(?P<bits>\d{3,5})\b", QV, "public-key", "RSA key size setting", "RSA key size setting", "Use 3072 or more, or move to ECDSA", conf="Medium", fam="classical")
R("IAC-ACM-KEYALG", I, IACF, r"(?i)\bkey_algorithm[\"']?\s*[:=]\s*[\"']?(?P<spec>RSA_\d+|EC_\w+)", QV, "public-key", "ACM certificate key algorithm", "Certificate key algorithm", "Plan hybrid or ML-DSA certificates when the CA supports them",
  mapper=m_acm, fam="classical")
R("IAC-TLS-POLICY-LEGACY", I, IACF, r"(?i)ELBSecurityPolicy-(?:2016-08|TLS-1-0-\d{4}-\d{2}|TLS-1-1-\d{4}-\d{2}|FS-2018-06|FS-1-1-2019-08)\b", WEAK, "tls-config", "Legacy load balancer TLS policy",
  "Policy allows TLS 1.0 or 1.1", "Use a TLS 1.2+ policy, or a policy with PQ in its name (for example ELBSecurityPolicy-TLS13-1-2-Res-PQ-2025-09)", fam="tls-legacy", cat="tls")
R("IAC-TLS-POLICY-PQ", I, IACF, r"ELBSecurityPolicy-\S*PQ\S*", PQ, "key-exchange", "Load balancer PQ TLS policy", "Policy that offers hybrid post-quantum key exchange", "Keep. Check that clients negotiate it", conf="Medium", fam="pq", cat="pq")
R("IAC-TLS-POLICY-MODERN", I, IACF, r"ELBSecurityPolicy-(?!\S*PQ)(?:TLS13|TLS-1-2|FS-1-2)\S*", QV, "key-exchange", "Load balancer TLS policy (classical)", "TLS 1.2 or 1.3 policy without post-quantum groups",
  "Switch to a policy with PQ in its name where your vendor offers one", fam="tls-modern", cat="tls")
R("IAC-CF-MINTLS", I, IACF, r"(?i)\bminimum_?protocol_?version[\"']?\s*[:=]\s*[\"']?(?P<v>SSLv3|TLSv1(?:_2016|\.1_2016)?)\b", WEAK, "tls-config", "CloudFront minimum TLS", "Viewer TLS minimum allows old versions",
  "Use TLSv1.2_2021 or newer", fam="tls-legacy", cat="tls")
R("IAC-CDK-CF-TLS", I, ALLCODE, r"SecurityPolicyProtocol\.(SSL_V3|TLS_V1\b|TLS_V1_2016|TLS_V1_1_2016)", WEAK, "tls-config", "CDK CloudFront legacy TLS", "Viewer TLS minimum allows old versions",
  "Use SecurityPolicyProtocol.TLS_V1_2_2021 or newer", fam="tls-legacy", cat="tls")
R("IAC-GCP-SSL-PROFILE", I, IACF, r"(?i)\bprofile[\"']?\s*[:=]\s*[\"']?COMPATIBLE\b", WEAK, "tls-config", "GCP SSL policy COMPATIBLE", "COMPATIBLE profile allows weak ciphers", "Use MODERN or RESTRICTED", conf="Medium", fam="tls-legacy", cat="tls")
R("K8S-MTLS-OFF", "k8s-mesh", YAML, r"^\s*mode:\s*DISABLE\s*$", WEAK, "tls-config", "Mesh mTLS disabled", "Service-to-service traffic is not encrypted", "Set mode: STRICT",
  ctx_file=r"istio\.io", fam="tls-legacy", cat="tls")
R("K8S-MTLS-PERMISSIVE", "k8s-mesh", YAML, r"^\s*mode:\s*PERMISSIVE\s*$", UNK, "tls-config", "Mesh mTLS permissive", "Mesh accepts plain-text traffic as well as mTLS", "Move to STRICT once all workloads have sidecars",
  ctx_file=r"istio\.io", conf="Medium")
R("K8S-MTLS-ON", "k8s-mesh", YAML, r"^\s*mode:\s*(STRICT|ISTIO_MUTUAL|MUTUAL)\s*$", QV, "tls-config", "Mesh mTLS on", "Mesh traffic uses mTLS with classical certificates", "Plan PQ-capable mesh certificates and groups when your mesh supports them",
  ctx_file=r"istio\.io", conf="Medium", life="long", fam="classical")
R("K8S-LINKERD-INJECT", "k8s-mesh", YAML, r"linkerd\.io/inject:\s*[\"']?enabled", QV, "tls-config", "Linkerd mTLS", "Linkerd adds mTLS (check the algorithm of its identity certificates)", "Check the trust anchor lifetime and algorithm", conf="Low", fam="classical")
R("K8S-CM-SIZE", "k8s-mesh", YAML, r"^\s*size:\s*(?P<bits>512|768|1024)\s*$", WEAK, "public-key", "cert-manager RSA key size", "RSA key under 2048 bits", "Use 3072 or ECDSA P-256", ctx_file=r"cert-manager\.io|kind:\s*Certificate")
R("K8S-INGRESS-PROTOCOLS", "k8s-mesh", YAML, r"(?i)ssl-protocols[\"']?\s*:\s*[\"']?(?P<list>[A-Za-z0-9. ]+)", WEAK, "tls-config", "Ingress TLS protocols", "TLS versions the ingress accepts", "Use TLSv1.2 TLSv1.3", mapper=m_tls_list, cat="tls")

# ================================================================ Cloud KMS, HSM, CDN, load balancers
K = "cloud-kms-cdn-lb"
R("KMS-AWS-KEYSPEC", K, IACF + ALLCODE, r"(?i)(?:key_spec|customer_master_key_spec|KeySpec|KeySpec\.)[\"']?\s*[:=]?\s*[\"']?(?P<spec>RSA_\d+|ECC_\w+|SYMMETRIC_DEFAULT|HMAC_\d+|ML_DSA_\d+)\b", QV, "public-key", "AWS KMS key spec", "KMS key type", "Plan ML-DSA keys (AWS KMS supports ML-DSA keys) for new signing keys",
  mapper=m_kms_spec, fam="classical")
R("KMS-GCP-ALGORITHM", K, IACF, r"(?i)\balgorithm[\"']?\s*[:=]\s*[\"'](?P<spec>(?:RSA_SIGN|RSA_DECRYPT|EC_SIGN|GOOGLE_SYMMETRIC|PQ_SIGN|ML_KEM|KEM_XWING|HMAC_)\w*)[\"']", QV, "public-key", "GCP KMS algorithm", "KMS key type (names come from Google docs and change)",
  "Plan ML-DSA/ML-KEM keys (Google Cloud KMS lists ML-KEM, ML-DSA and SLH-DSA keys)", mapper=m_gcp_kms, fam="classical")
R("KMS-AZURE-KEYTYPE", K, IACF, r"\bkey_type[\"']?\s*[:=]\s*[\"'](RSA|RSA-HSM|EC|EC-HSM)[\"']", QV, "public-key", "Azure Key Vault key type", "Classical Key Vault key", "Check Azure's current post-quantum support before choosing a replacement", conf="Medium", fam="classical")
R("CDN-MIN-TLS", K, IACF, r"(?i)\b(?:min_tls_version|minimum_tls_version|minTlsVersion|minimumTlsVersion)[\"']?\s*[:=]\s*[\"']?(?P<ver>[A-Za-z_.0-9]+)", WEAK, "tls-config", "CDN / cloud TLS minimum", "Lowest TLS version the service accepts",
  "Set the minimum to TLS 1.2 or higher", mapper=m_tls_version, cat="tls")

# ================================================================ Secret managers
S = "secret-managers"
R("SM-VAULT-TRANSIT-SYM", S, IACF + ("*.sh",), r"(?i)\btype\s*[=:]\s*[\"']?(aes128-gcm96|aes256-gcm96|chacha20-poly1305)\b", SAFE, "symmetric", "Vault Transit symmetric key", "Authenticated symmetric key", "Keep", fam="sym-aead", cat="sym")
R("SM-VAULT-TRANSIT-ASYM", S, IACF + ("*.sh",), r"(?i)\btype\s*[=:]\s*[\"']?(rsa-2048|rsa-3072|rsa-4096|ecdsa-p256|ecdsa-p384|ecdsa-p521|ed25519)\b", QV, "public-key", "Vault Transit asymmetric key", "Classical Transit key", "Plan PQ key types when Vault offers them", fam="classical")
R("SM-VAULT-PKI-KEYBITS", S, IACF + ("*.sh",), r"(?i)\bkey_bits\s*[=:]\s*[\"']?(?P<bits>\d{3,5})\b", QV, "public-key", "Vault PKI key_bits", "Key size for issued certificates", "Use RSA 3072+ or EC P-256 for now", conf="Medium", fam="classical")
R("SM-VAULT-SEAL", S, IACF, r"^\s*seal\s+[\"'](awskms|gcpckms|azurekeyvault|transit|pkcs11|ocikms|alicloudkms)[\"']", UNK, "key-material", "Vault seal", "Vault auto-unseal with an external key", "Record the key type of the seal key (see the KMS rules)", conf="Medium")
R("SM-CLOUD-SECRET-STORE", S, IACF, r"\b(aws_secretsmanager_secret|aws_ssm_parameter|azurerm_key_vault_secret|google_secret_manager_secret|AWS::SecretsManager::Secret)\b", UNK, "key-material", "Cloud secret store", "A secret store is defined. Contents are not read", "Check the KMS key that encrypts it and the rotation settings", conf="Medium")
R("SM-SECRET-FILE", S, ("__file_only__",), r"(?!)", UNK, "key-material", "Secret file present", "A file that usually holds secrets exists. Contents are not read", "Keep it out of git. Move values to a secret manager", conf="High", flags=("possible-incident",))

# ================================================================ Keys and certificates
KC = "keys-certs"
R("KEY-PRIVATE-INLINE", KC, ALLTEXT, r"-----BEGIN (?P<ktype>(?:RSA |EC |DSA |OPENSSH |ENCRYPTED |PGP )?)PRIV" + r"ATE KEY(?: BLOCK)?-----", WEAK, "key-material", "Private key in the repository", "A private key file or block is stored in the repository",
  "Treat it as exposed. Rotate the key and remove it from history", sens=True, flags=("possible-incident",))
R("KEY-CERT", KC, ALLTEXT, r"-----BEGIN (?:TRUSTED |X509 )?CERTIFICATE-----", QV, "certificate", "Public certificate", "Certificate stored in the repository", "Check the expiry, the signer and the key type", life="long", fam="classical", flags=("needs-openssl",))
R("KEY-PUBLIC", KC, ALLTEXT, r"-----BEGIN (?P<ktype>RSA )?PUBLIC KEY-----", QV, "public-key", "Public key", "Public key stored in the repository", "Check the key type and size", conf="Medium", fam="classical", flags=("needs-openssl",))
R("KEY-SSH-PUB-RSA", KC, ("*.pub", "authorized_keys", "known_hosts"), r"^(?:[^#\n]*\s)?ssh-rsa\s+(?P<blob>[A-Za-z0-9+/=]+)", QV, "signature", "SSH RSA public key", "RSA SSH key", "Move to Ed25519 now. Plan PQ SSH when keys support it", life="long", fam="classical")
R("KEY-SSH-PUB-DSS", KC, ("*.pub", "authorized_keys", "known_hosts"), r"^(?:[^#\n]*\s)?ssh-dss\s+[A-Za-z0-9+/=]+", WEAK, "signature", "SSH DSA public key", "DSA SSH keys are disabled in modern OpenSSH", "Replace with an Ed25519 key")
R("KEY-SSH-PUB-EC", KC, ("*.pub", "authorized_keys", "known_hosts"), r"^(?:[^#\n]*\s)?(?:ecdsa-sha2-nistp\d+|ssh-ed25519|sk-ssh-ed25519@openssh\.com|sk-ecdsa-sha2-nistp256@openssh\.com)\s+[A-Za-z0-9+/=]+", QV, "signature", "SSH EC/Ed25519 public key", "Elliptic curve SSH key",
  "Keep for now. Plan PQ SSH when keys support it", life="long", fam="classical")
R("KEY-SSH-CONFIG", KC, ("sshd_config", "ssh_config", "*.conf", "config"), r"(?i)^\s*(?P<dir>Ciphers|MACs|KexAlgorithms|HostKeyAlgorithms|PubkeyAcceptedAlgorithms|PubkeyAcceptedKeyTypes)\s+(?P<list>\S+)", WEAK, "tls-config", "SSH algorithm list",
  "Algorithms the SSH client or server accepts", "Remove CBC, 3DES, SHA-1 and DSA. Add mlkem768x25519-sha256 (the default since OpenSSH 10.0)", mapper=m_ssh_algos)
R("KEY-PGP-PUBLIC", KC, ALLTEXT, r"-----BEGIN PGP PUBLIC KEY BLOCK-----", QV, "public-key", "PGP public key", "PGP public key (algorithm not read)", "Check the key type. Plan a PQ OpenPGP key when your tools support it", conf="Low", life="long", fam="classical")
R("KEY-KEYSTORE-FILE", KC, ("__file_only__",), r"(?!)", UNK, "key-material", "Keystore file", "A keystore (PKCS#12 or JKS) is stored in the repository. It may hold private keys",
  "Check whether it holds private keys. If so, treat as exposed and rotate", conf="Medium", flags=("possible-incident",))
R("KEY-DER-FILE", KC, ("__file_only__",), r"(?!)", QV, "certificate", "DER file", "Binary key or certificate file", "Parse it with openssl to find its type", conf="Low", life="long", fam="classical", flags=("needs-openssl",))

# ================================================================ Identity and tokens
ID = "identity-tokens"
R("ID-DJANGO-WEAK-HASHER", ID, PY, r"\b(UnsaltedMD5|UnsaltedSHA1|MD5|SHA1|Crypt)PasswordHasher\b", WEAK, "password-hash", "Django weak password hasher",
  "A fast or unsalted password hasher is enabled", "Use Argon2PasswordHasher (or PBKDF2 with the default iterations) and keep the old hasher last so old hashes upgrade on login", cat="pw")
R("ID-JWT-NONE", ID, ALLCODE + CONF, r"(?i)\balg(?:orithm)?s?[\"']?\s*[:=]\s*\[?\s*[\"']none[\"']", WEAK, "token", "JWT alg=none", "Accepts unsigned tokens", "Reject alg=none. Pin the allowed algorithms", fam="jwt-weak", cat="tok")
R("ID-JWT-VERIFY-OFF", ID, ALLCODE, r"(?i)(verify_signature[\"']?\s*[:=]\s*(False|false)|jwt\.decode\([^)]*verify\s*=\s*False|ignoreSignature)", WEAK, "token", "JWT signature not verified", "Token signatures are not checked", "Always verify the signature", fam="jwt-weak", cat="tok")
R("ID-JWT-HMAC", ID, ALLCODE + CONF, r"[\"']HS(256|384|512)[\"']", SAFE, "token", "JWT HMAC (HS256/384/512)", "Shared-secret token signing", "Keep. Use a long random secret. Use asymmetric keys if other parties verify", conf="Medium", life="short", fam="jwt-hmac", cat="tok")
R("ID-JWT-ASYM", ID, ALLCODE + CONF, r"[\"'](?:RS|PS|ES)(256|384|512)[\"']|[\"']EdDSA[\"']", QV, "token", "JWT RSA/ECDSA/EdDSA", "Asymmetric token signing", "Short-lived tokens are low priority. Plan ML-DSA tokens when libraries support them", conf="Medium", life="short", fam="classical", cat="tok")
R("ID-JWKS", ID, ALLCODE + CONF, r"(?i)(jwks[_.-]?(uri|url)|/\.well-known/jwks\.json|\bjwks\.json\b)", UNK, "token", "JWKS endpoint", "Public keys for token checks are published here", "Check that the key set holds two keys with kid values during rotation", conf="Medium")
R("ID-OIDC", ID, ALLCODE + CONF, r"(?i)(\.well-known/openid-configuration|\bopenid[_-]?connect\b)", UNK, "token", "OIDC provider", "Sign-in with an OIDC provider. The provider controls the token keys", "Check how the provider rotates keys and when it offers PQ signatures", conf="Medium")
R("ID-SAML-SHA1", ID, ALLCODE + CONF + ("*.xml",), r"(?i)(xmldsig-more#rsa-sha1|xmldsig#rsa-sha1|xmldsig#sha1|\brsa-sha1\b)", WEAK, "signature", "SAML SHA-1 signature", "SAML signature or digest uses SHA-1", "Use rsa-sha256 or better", fam="saml-weak", cat="tok")
R("ID-SAML-SHA2", ID, ALLCODE + CONF + ("*.xml",), r"(?i)(\brsa-sha(256|384|512)\b|\becdsa-sha(256|384|512)\b)", QV, "signature", "SAML RSA/ECDSA signature", "SAML signature with classical keys", "Plan hybrid or PQ signatures when your IdP and SP support them", conf="Medium", life="long", fam="classical")
R("ID-WEBAUTHN", ID, ALLCODE + CONF, r"(?i)(pubKeyCredParams|PublicKeyCredentialParameters)", QV, "signature", "WebAuthn / passkeys", "Passkeys use ES256/EdDSA/RS256 credentials", "Keep. Passkey signatures are per-login. Watch for PQ WebAuthn support", conf="Medium", life="short", fam="classical")
R("ID-HMAC-SHA256", ID, ALLCODE + CONF, r"(?i)(X-Hub-Signature-256|createHmac\(\s*['\"]sha256|hmac\.new\([^)]*sha256|HmacSHA256|HMAC_SHA256)", SAFE, "mac", "HMAC-SHA256", "HMAC with SHA-256 (webhook or message signing)", "Keep. Use per-client secrets and allow two secrets during rotation", conf="Medium")
R("ID-HMAC-SHA1", ID, ALLCODE + CONF, r"(?i)(X-Hub-Signature(?!-256)\b|createHmac\(\s*['\"]sha1|hmac\.new\([^)]*sha1|HmacSHA1|HMAC_SHA1)", UNK, "mac", "HMAC-SHA1", "HMAC with SHA-1. Not known to be broken as an HMAC, but a legacy choice",
  "Move to HMAC-SHA256 with an overlap period", conf="Medium")
R("ID-HMAC-MD5", ID, ALLCODE + CONF, r"(?i)(createHmac\(\s*['\"]md5|hmac\.new\([^)]*md5|HmacMD5)", WEAK, "mac", "HMAC-MD5", "HMAC with MD5", "Move to HMAC-SHA256")
R("ID-COOKIE-INSECURE", ID, ALLCODE + CONF, r"(?i)(SESSION_COOKIE_SECURE\s*[:=]\s*(False|false)|cookie_secure\s*[:=]\s*(False|false))", WEAK, "config", "Session cookie without Secure flag", "Cookie can travel over plain HTTP", "Set it to true", conf="Medium")

# ================================================================ Supply chain
SC = "supply-chain"
R("SC-OPENSSL-VERSION", SC, ("dockerfile", "*.dockerfile", "*.yml", "*.yaml", "*.sh", "*.env", "makefile"), r"(?i)\bOPENSSL_VERSION[\"']?\s*[:=]\s*[\"']?(?P<ver>\d+\.\d+(?:\.\d+)?\w*)", QV, "tls-config", "OpenSSL version",
  "The OpenSSL version this build declares", "Move to OpenSSL 3.5 or later (LTS, supported until 2030-04-08) for default hybrid ML-KEM", mapper=m_openssl_ver, conf="Medium")
R("SC-IMAGE-UNPINNED", SC, ("dockerfile", "*.dockerfile"), r"^FROM\s+(?!scratch\b)(?!\S*@sha256:)(?!\$)\S+", UNK, "other", "Container image not pinned by digest", "Base image can change without notice", "Pin the image by @sha256 digest", conf="Medium")
R("SC-ACTION-UNPINNED", SC, YAML, r"^\s*-?\s*uses:\s*[\w./-]+@(?![0-9a-f]{40}\b)\S+", UNK, "other", "CI action not pinned to a commit", "A CI step can change without notice", "Pin the action to a full commit hash", conf="Medium", ctx_file=r"(?m)^\s*(jobs|steps):")
R("SC-CI-SIGSTORE", SC, YAML + ("makefile", "*.sh"), r"(?i)(\bcosign\b|sigstore/|actions/attest|slsa-framework)", QV, "signature", "Sigstore / attestations", "Artifact signing with Sigstore (check which key type your setup uses)", "Track Sigstore PQ plans. Keep verification policies strict", conf="Medium", life="long", fam="classical")
R("SC-CI-GPG", SC, YAML + ("makefile", "*.sh"), r"(?i)(\bgpg2?\b\s+(--)?(sign|armor|detach-sign|import|verify|-s\b)|ghaction-import-gpg|gpgsign|--gpg-sign)", QV, "signature", "GPG signing", "Artifact or commit signing with GPG", "Plan PQ OpenPGP when tools support it", conf="Medium", life="long", fam="classical")
R("SC-CI-OIDC", SC, YAML, r"(id-token:\s*write|token\.actions\.githubusercontent\.com|role-to-assume|workload_identity_provider|azure/login)", UNK, "token", "CI OIDC trust", "CI jobs get cloud access with short-lived OIDC tokens",
  "Check the subject and audience conditions on the cloud side", conf="Medium")

# ================================================================ Documentation claims (docs vs code)
DC = "docs"
R("DOC-AES", DC, DOCS, r"(?i)\bAES[-_ ]?(?P<bits>128|256)\b", SAFE, "symmetric", "Doc claims AES", "The docs say AES is used", "Check that the code matches", conf="Medium", fam="sym-aead", cat="sym", flags=("doc-claim",))
R("DOC-RSA", DC, DOCS, r"\bRSA(?:[-_ ]?(?P<bits>\d{3,5}))?\b", QV, "public-key", "Doc claims RSA", "The docs say RSA is used", "Check that the code matches", conf="Medium", fam="classical", flags=("doc-claim",))
R("DOC-EC", DC, DOCS, r"(?i)\b(ECDSA|ECDH|Ed25519|X25519|secp256r1|prime256v1)\b", QV, "public-key", "Doc claims elliptic curves", "The docs say elliptic curves are used", "Check that the code matches", conf="Medium", fam="classical", flags=("doc-claim",))
R("DOC-WEAKHASH", DC, DOCS, r"(?i)\b(MD5|SHA-?1)\b", WEAK, "hash", "Doc mentions MD5/SHA-1", "The docs mention a broken hash", "Check where it is used", conf="Medium", flags=("doc-claim",),
  neg=r"(?i)\b(replac\w*|migrat\w*|no longer|formerly|previously|used to|instead of|removed|dropped|upgraded|moved (away )?from|stopped|phased out)\b")
R("DOC-PW", DC, DOCS, r"(?i)\b(?P<fam>bcrypt|argon2(?:id)?|scrypt|pbkdf2)\b", SAFE, "password-hash", "Doc claims a password hash", "The docs name the password hash", "Check that the code matches", conf="Medium", cat="pw", flags=("doc-claim",))
R("DOC-TLS", DC, DOCS, r"(?i)\bTLS\s?v?(?P<ver>1\.[0-3])\b", WEAK, "tls-config", "Doc claims a TLS version", "The docs name a TLS version", "Check that the config matches", conf="Medium", mapper=m_tls_version, cat="tls", flags=("doc-claim",))
R("DOC-PQ", DC, DOCS, r"(?i)(\bML-KEM\b|\bML-DSA\b|\bSLH-DSA\b|post-quantum|quantum[- ]safe|X25519MLKEM768)", PQ, "key-exchange", "Doc claims post-quantum crypto", "The docs claim post-quantum protection", "Check that the code and config really do it",
  conf="Medium", fam="pq", cat="pq", flags=("doc-claim",))
R("DOC-MISMATCH", DC, ("__derived__",), r"(?!)", UNK, "other", "Docs and code disagree", "A doc claim does not match what the code or config does", "Fix the doc or the code, whichever is wrong", conf="Medium", flags=("doc-mismatch",))

RULE_BY_ID = {r.id: r for r in RULES}
assert len(RULE_BY_ID) == len(RULES), "duplicate rule id"


# Release notes and change logs describe the past ("we moved from MD5 to SHA-256"). They are not claims about today.
CHANGELOG_GLOBS = ("changelog*", "changes*", "history*", "news*", "release-notes*", "releases*")
for _r in RULES:
    if _r.eco == "docs":
        _r.excl = CHANGELOG_GLOBS

# ---- derived rules (made by scan, not by a line regex) ----
def _add_derived():
    for rid, eco, cls, algo, purpose, fix, conf in (
        ("SC-LIB", "supply-chain", UNK, "Crypto library", "A crypto library is in a lockfile or manifest. Its version is recorded", "Keep libraries current. Check that algorithms are named in code findings", "High"),
        ("SC-LIB-WEAK", "supply-chain", WEAK, "Crypto library (known-weak version)", "A crypto library version with published security advisories (see references/detection/supply-chain.md)", "Upgrade with the package manager (ask before running it)", "Medium"),
        ("SC-NOHASH", "supply-chain", UNK, "Dependencies without hash pins", "Python requirements are not pinned with hashes", "Use pip-compile --generate-hashes or a lockfile with hashes", "Medium"),
    ):
        RULES.append(Rule(rid, eco, ("__derived__",), r"(?!)", cls, "other", algo, purpose, fix, conf=conf,
                          prio="none" if rid == "SC-LIB" else None))


_add_derived()
RULE_BY_ID = {r.id: r for r in RULES}
assert len(RULE_BY_ID) == len(RULES), "duplicate rule id"
