"""SARIF 2.1.0 builder for encryption-audit. Python 3.7+ standard library only. No network."""
import rules as RL

SKILL_VERSION = "0.3.2"
LEVEL = {RL.WEAK: "error", RL.QV: "warning", RL.UNK: "note"}


def build_sarif(doc):
    """Builds a SARIF log from findings.json. SAFE and PQ-READY findings are not results.
    Ignored findings are included with a suppression, so code scanning shows them as dismissed."""
    rule_defs = {}
    results = []

    def add_result(f, suppression=None):
        if f["class"] not in LEVEL:
            return
        rid = f["rule_id"]
        if rid not in rule_defs:
            rule_defs[rid] = {
                "id": rid,
                "name": rid.replace("-", " ").title().replace(" ", ""),
                "shortDescription": {"text": f["purpose"]},
                "fullDescription": {"text": f["purpose"] + ". Fix: " + f["fix"]},
                "help": {"text": f["fix"]},
                "defaultConfiguration": {"level": LEVEL[f["class"]]},
                "properties": {"tags": ["cryptography", f["ecosystem"]]},
            }
        msg = "%s (%s, class %s, priority %s). %s" % (f["algorithm"], f["purpose"], f["class"], f["priority"], f["fix"])
        res = {
            "ruleId": rid,
            "level": LEVEL[f["class"]],
            "message": {"text": msg},
            "locations": [{"physicalLocation": {
                "artifactLocation": {"uri": f["file"]},
                "region": {"startLine": max(1, int(f["line"]))}}}],
            "partialFingerprints": {"encryptionAudit/v1": f["fingerprint"]},
            "properties": {"class": f["class"], "priority": f["priority"], "confidence": f["confidence"],
                           "findingId": f["id"], "compliance": f.get("compliance", [])},
        }
        if suppression:
            res["suppressions"] = [suppression]
        results.append(res)

    for f in doc["findings"]:
        add_result(f)
    for f in doc.get("ignored", []):
        ig = f.get("ignore", {})
        add_result(f, {"kind": "external", "status": "accepted",
                       "justification": "%s (owner: %s, expires: %s)" % (ig.get("reason", ""), ig.get("owner", ""), ig.get("expires", ""))})
    return {
        "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
        "version": "2.1.0",
        "runs": [{
            "tool": {"driver": {
                "name": "encryption-audit",
                "version": SKILL_VERSION,
                "informationUri": "https://github.com/motchi-solutions/encryption-audit",
                "rules": [rule_defs[k] for k in sorted(rule_defs)]}},
            "results": results,
        }],
    }
