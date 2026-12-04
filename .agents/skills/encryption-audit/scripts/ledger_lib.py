"""Shared helpers for the full-audit coverage ledger and audit records. Python 3.7+ standard library only. No network.

The ledger is the coverage claim. A unit is one (subsystem x attack class [x lifecycle]) pair. It is closed only by
paths and checks that an owner recorded, never by a general sentence such as "crypto reviewed".
"""
import json
import os
import re
import unicodedata

MAX_BYTES = 5 * 1024 * 1024
MAX_UNITS = 10000
MAX_ERRORS = 100

AGENT_ID = re.compile(r"^[a-z0-9][a-z0-9_-]{0,63}$")
WINDOWS_DEVICES = {"con", "prn", "aux", "nul"} | {"com%d" % i for i in range(1, 10)} | {"lpt%d" % i for i in range(1, 10)}
FINGERPRINT = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:/@+-]*$")
CLASS_ID = re.compile(r"^C-[0-9]{2}$")
LIFECYCLES = ("create", "store", "use", "rotate", "destroy")
STATUSES = ("planned", "in_progress", "covered", "candidate", "blocked", "deferred", "not_applicable", "out_of_scope")
PRIOR = ("none", "new", "unchanged", "changed", "prior_confirmed", "prior_needs_validation", "prior_deferred",
         "prior_blocked", "prior_out_of_scope")
PROFILES = ("quick", "standard", "deep")
QUICK_SUBSYSTEM = "profile/quick/all-in-scope-subsystems"

# Attack classes: id -> short name. The text for each is in references/full-audit/attack-classes.md.
CLASSES = {
    "C-00": "Coverage sweep (crypto the scanner cannot see)",
    "C-01": "Weak primitives and parameters",
    "C-02": "Nonce, IV and salt misuse",
    "C-03": "Unauthenticated encryption and padding oracles",
    "C-04": "Skipped or confused verification",
    "C-05": "Non-constant-time comparison",
    "C-06": "Weak randomness",
    "C-07": "Key management",
    "C-08": "Password and secret storage",
    "C-09": "Key derivation",
    "C-10": "Transport security",
    "C-11": "Asymmetric misuse",
    "C-12": "Protocol and composition",
    "C-13": "Certificates and PKI lifecycle",
    "C-14": "Quantum exposure and agility",
    "C-15": "Cloud, KMS and HSM configuration",
    "C-16": "Crypto supply chain",
    "C-17": "Documentation versus code",
    "C-18": "Secret exposure",
}


def pct_encode(ref):
    """RFC 3986 percent encoding of the UTF-8 bytes. Leaves only A-Z a-z 0-9 - . _ ~ unescaped."""
    out = []
    for b in ref.encode("utf-8"):
        c = chr(b)
        if c.isascii() and (c.isalnum() or c in "-._~"):
            out.append(c)
        else:
            out.append("%%%02X" % b)
    return "".join(out)


def ref_problem(ref):
    """Why a canonical reference is not allowed, or None."""
    if not isinstance(ref, str) or not ref:
        return "must be a non-empty string"
    if unicodedata.normalize("NFC", ref) != ref:
        return "must be Unicode NFC"
    if ref != ref.strip():
        return "must not have surrounding whitespace"
    for ch in ref:
        cat = unicodedata.category(ch)
        if cat[0] == "C" or cat in ("Zl", "Zp"):
            return "must not contain control, format or separator characters"
    return None


def coverage_id(refs):
    """Derive the unit ID from canonical_refs: subsystem::attack_class[::lifecycle], each part percent-encoded."""
    parts = [pct_encode(refs["subsystem"]), pct_encode(refs["attack_class"])]
    if refs.get("lifecycle"):
        parts.append(pct_encode(refs["lifecycle"]))
    return "::".join(parts)


def safe_rel_path(p):
    """True for a repository-relative path with no traversal, no absolute form and no backslashes or NUL."""
    if not isinstance(p, str) or not p or "\x00" in p or "\\" in p:
        return False
    if p.startswith("/") or re.match(r"^[A-Za-z]:", p):
        return False
    return ".." not in p.split("/") and p not in (".",)


def valid_agent_id(a):
    return isinstance(a, str) and bool(AGENT_ID.match(a)) and a not in WINDOWS_DEVICES


def artifact_ok(artifact, agent_id):
    """A local check's artifact lives exactly under agents/<agent_id>/artifacts/ and is a safe relative path."""
    if not safe_rel_path(artifact):
        return False
    prefix = "agents/%s/artifacts/" % agent_id
    return artifact.startswith(prefix) and len(artifact) > len(prefix)


def load_json(path, label):
    """Read JSON with a size cap. Returns (data, error)."""
    try:
        size = os.path.getsize(path)
    except OSError as e:
        return None, "%s: cannot read (%s)" % (label, e.strerror or e)
    if size > MAX_BYTES:
        return None, "%s: larger than %d MiB" % (label, MAX_BYTES // (1024 * 1024))
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh), None
    except (ValueError, OSError) as e:
        return None, "%s: not valid JSON (%s)" % (label, e)


class Errors(object):
    def __init__(self):
        self.items = []
        self.more = 0

    def add(self, where, msg):
        if len(self.items) < MAX_ERRORS:
            self.items.append("%s: %s" % (where, msg))
        else:
            self.more += 1

    def __bool__(self):
        return bool(self.items)

    def lines(self):
        out = list(self.items)
        if self.more:
            out.append("... and %d more errors" % self.more)
        return out


def validate_unit(u, i, err, wave_ok=True):
    """Check one ledger unit against the state table. Returns nothing; adds to err."""
    where = "units[%d]" % i
    if not isinstance(u, dict):
        err.add(where, "must be an object")
        return
    refs = u.get("canonical_refs")
    if not isinstance(refs, dict):
        err.add(where, "canonical_refs must be an object")
        return
    for k in ("subsystem", "attack_class"):
        pr = ref_problem(refs.get(k))
        if pr:
            err.add(where, "canonical_refs.%s %s" % (k, pr))
            return
    if "lifecycle" in refs:
        if refs["lifecycle"] not in LIFECYCLES:
            err.add(where, "canonical_refs.lifecycle must be one of %s" % ", ".join(LIFECYCLES))
            return
    if not CLASS_ID.match(refs["attack_class"]) or refs["attack_class"] not in CLASSES:
        err.add(where, "attack_class %r is not a known class (C-00 to C-18)" % refs["attack_class"])
    want = coverage_id(refs)
    if u.get("coverage_id") != want:
        err.add(where, "coverage_id %r does not match its canonical_refs (expected %r)" % (u.get("coverage_id"), want))
    sp = u.get("starting_paths")
    if not isinstance(sp, list) or not all(safe_rel_path(p) for p in sp):
        err.add(where, "starting_paths must be a list of safe repository-relative paths")
    st = u.get("status")
    if st not in STATUSES:
        err.add(where, "status must be one of %s" % ", ".join(STATUSES))
        return
    if u.get("prior_status", "none") not in PRIOR:
        err.add(where, "prior_status must be one of %s" % ", ".join(PRIOR))
    wave = u.get("wave")
    if not isinstance(wave, int) or isinstance(wave, bool) or wave < 1:
        err.add(where, "wave must be an integer of 1 or more")
        wave = 1
    owner = u.get("agent_id")
    paths = u.get("reviewed_paths")
    checks = u.get("checks")
    fps = u.get("result_fingerprints")
    unres = u.get("unresolved")
    for name, val in (("reviewed_paths", paths), ("checks", checks), ("result_fingerprints", fps), ("unresolved", unres)):
        if not isinstance(val, list):
            err.add(where, "%s must be a list" % name)
            return
    if len(checks) > 1000:
        err.add(where, "more than 1,000 checks")
        return
    # state table
    empty_ev = not paths and not checks
    if st == "planned":
        if owner is not None or not empty_ev or fps or unres:
            err.add(where, "planned: agent_id must be null and all evidence empty")
    elif st in ("not_applicable", "out_of_scope", "deferred"):
        if owner is not None or not empty_ev or fps or not unres:
            err.add(where, "%s: agent_id null, evidence empty, and a reason in unresolved" % st)
    elif st == "in_progress":
        if not valid_agent_id(owner) or not empty_ev or fps or unres:
            err.add(where, "in_progress: needs an owner and no evidence yet")
    elif st == "blocked":
        if not valid_agent_id(owner) or not paths or not checks or fps or not unres:
            err.add(where, "blocked: owner, partial paths and checks, and a blocker in unresolved (no fingerprints)")
    elif st == "covered":
        if not valid_agent_id(owner) or not paths or not checks or fps or unres:
            err.add(where, "covered: owner, paths and checks, and nothing unresolved (no fingerprints)")
    elif st == "candidate":
        if not valid_agent_id(owner) or not paths or not checks or not fps:
            err.add(where, "candidate: owner, paths, checks and at least one fingerprint")
    union = set()
    for j, c in enumerate(checks):
        cw = "%s.checks[%d]" % (where, j)
        if not isinstance(c, dict):
            err.add(cw, "must be an object")
            continue
        if not valid_agent_id(c.get("agent_id")):
            err.add(cw, "agent_id is not a valid lowercase id")
        cp = c.get("reviewed_paths")
        if not isinstance(cp, list) or not cp or not all(safe_rel_path(p) for p in cp):
            err.add(cw, "reviewed_paths must be a non-empty list of safe relative paths")
        else:
            union.update(cp)
        if not c.get("invariant") or not c.get("result"):
            err.add(cw, "invariant and result must be non-empty")
        m = c.get("method")
        if m == "source":
            if c.get("artifact") is not None:
                err.add(cw, "a source check must have artifact null")
        elif m == "local":
            if not artifact_ok(c.get("artifact"), c.get("agent_id")):
                err.add(cw, "a local check needs artifact under agents/<its agent_id>/artifacts/")
        else:
            err.add(cw, "method must be source or local")
    if checks and union != set(paths):
        err.add(where, "reviewed_paths must be exactly the union of the checks' reviewed_paths")
    for f in fps:
        if not isinstance(f, str) or not FINGERPRINT.match(f):
            err.add(where, "bad fingerprint %r" % (f,))
    for r in unres:
        if not isinstance(r, str) or not r.strip():
            err.add(where, "unresolved entries must be non-empty strings")
    # archived attempts
    prev = 0
    for k, a in enumerate(u.get("attempts", [])):
        aw = "%s.attempts[%d]" % (where, k)
        if not isinstance(a, dict) or a.get("status") not in ("blocked", "covered", "candidate"):
            err.add(aw, "an archived attempt must be blocked, covered or candidate")
            continue
        aw_wave = a.get("wave")
        if not isinstance(aw_wave, int) or aw_wave <= prev or aw_wave >= wave:
            err.add(aw, "waves must increase and stay below the current wave")
        else:
            prev = aw_wave
        if not a.get("reassignment_reason"):
            err.add(aw, "needs a reassignment_reason")
