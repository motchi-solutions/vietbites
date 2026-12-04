"""CycloneDX 1.7 CBOM builder for encryption-audit. Python 3.7+ standard library only. No network."""
import uuid

import rules as RL

SKILL_VERSION = "0.3.2"

PRIMITIVE = {"key-exchange": "key-agree", "signature": "signature", "symmetric": "block-cipher", "hash": "hash",
             "mac": "mac", "password-hash": "kdf", "rng": "drbg", "public-key": "pke", "token": "signature"}
FUNCS = {"key-agree": ["keygen"], "signature": ["sign", "verify"], "block-cipher": ["encrypt", "decrypt"],
         "hash": ["digest"], "mac": ["tag"], "kdf": ["keyderive"], "drbg": ["generate"], "pke": ["encrypt", "decrypt"],
         "kem": ["encapsulate", "decapsulate"], "ae": ["encrypt", "decrypt", "tag"]}


def build_cbom(doc):
    comps = {}
    seed = (doc.get("commit") or "no-commit")
    for f in doc["findings"]:
        if f["ecosystem"] == "docs" or f["rule_id"] in ("SC-LIB", "SC-LIB-WEAK", "SC-NOHASH", "SC-IMAGE-UNPINNED",
                                                       "SC-ACTION-UNPINNED", "SC-CI-OIDC", "SM-SECRET-FILE"):
            continue
        kind = f["kind"]
        if kind in ("config", "other"):
            continue
        if kind == "certificate":
            key = ("certificate", f["file"], f["line"])
        elif kind == "key-material":
            key = ("material", f["file"], f["line"], f["rule_id"])
        elif kind in ("tls-config", "protocol"):
            key = ("protocol", f["algorithm"])
        else:
            key = ("algorithm", f["algorithm"], f["key_size"], kind)
        c = comps.setdefault(key, {"f": f, "occ": []})
        c["occ"].append({"location": f["file"], "line": f["line"]})
    out = []
    for n, key in enumerate(sorted(comps, key=lambda k: tuple(str(x) for x in k)), 1):
        f, occ = comps[key]["f"], comps[key]["occ"]
        ref = "crypto-%03d" % n
        comp = {"type": "cryptographic-asset", "bom-ref": ref, "name": f["algorithm"],
                "evidence": {"occurrences": occ[:50]}}
        if key[0] == "certificate":
            d = f.get("details", {})
            comp["cryptoProperties"] = {"assetType": "certificate", "certificateProperties": {
                k: v for k, v in (("subjectName", d.get("subject")), ("issuerName", d.get("issuer")),
                                  ("notValidAfter", None)) if v}}
            comp["name"] = "certificate: " + f["file"]
        elif key[0] == "material":
            comp["cryptoProperties"] = {"assetType": "related-crypto-material", "relatedCryptoMaterialProperties": {"type": "private-key" if "PRIVATE" in f["rule_id"] or "private" in f["purpose"].lower() else "other"}}
            comp["name"] = f["purpose"] + ": " + f["file"]
        elif key[0] == "protocol":
            comp["cryptoProperties"] = {"assetType": "protocol", "protocolProperties": {"type": "tls"}}
        else:
            prim = PRIMITIVE.get(f["kind"], "unknown")
            if f["class"] == RL.PQ and f["kind"] == "key-exchange":
                prim = "kem"
            if "GCM" in f["algorithm"].upper() or "POLY1305" in f["algorithm"].upper():
                prim = "ae"
            ap = {"primitive": prim, "cryptoFunctions": FUNCS.get(prim, ["unknown"])}
            if f["key_size"]:
                ap["parameterSetIdentifier"] = str(f["key_size"])
            if f["class"] in (RL.QV, RL.WEAK) and prim in ("key-agree", "signature", "pke"):
                ap["nistQuantumSecurityLevel"] = 0
            comp["cryptoProperties"] = {"assetType": "algorithm", "algorithmProperties": ap}
        comp["properties"] = [{"name": "encryption-audit:class", "value": f["class"]}]
        out.append(comp)
    return {"bomFormat": "CycloneDX", "specVersion": "1.7",
            "serialNumber": "urn:uuid:" + str(uuid.uuid5(uuid.NAMESPACE_URL, "encryption-audit/" + seed)),
            "version": 1,
            "metadata": {"tools": {"components": [{"type": "application", "name": "encryption-audit", "version": SKILL_VERSION}]}},
            "components": out}


