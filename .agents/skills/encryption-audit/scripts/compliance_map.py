"""Maps finding classes to compliance references. GUIDANCE ONLY. Python 3.7+ standard library only.

Every reference ID used here must be described, with a source and a last-verified date, in
references/compliance-mapping.md. tests/run-tests checks that the two lists match.
"""
import rules as RL

# Reference IDs and a short label.
REFS = {
    "PCI-DSS-4.2.1": "PCI DSS 4.x requirement 4.2.1: strong cryptography for card data sent over open networks",
    "PCI-DSS-3.5.1": "PCI DSS 4.x requirement 3.5.1: stored account numbers made unreadable with strong cryptography",
    "PCI-DSS-3.6-3.7": "PCI DSS 4.x requirements 3.6 and 3.7: protect and manage cryptographic keys",
    "PCI-DSS-12.3.3": "PCI DSS 4.x requirement 12.3.3: review cipher suites and protocols, and plan for crypto changes",
    "FIPS-140-3": "FIPS 140-3: use validated cryptographic modules and approved algorithms",
    "HIPAA-164.312-a2iv": "HIPAA Security Rule 164.312(a)(2)(iv): encryption of stored ePHI (addressable)",
    "HIPAA-164.312-e2ii": "HIPAA Security Rule 164.312(e)(2)(ii): encryption of ePHI in transit (addressable)",
    "GDPR-32": "GDPR Article 32: appropriate security, including encryption",
    "PIPEDA-4.7": "PIPEDA Schedule 1, Principle 4.7: safeguards",
    "LAW25-S10": "Quebec Law 25 (private sector Act, section 10): security measures",
    "NIST-IR-8547": "NIST IR 8547: transition to post-quantum cryptography",
    "CNSA-2.0": "NSA CNSA 2.0: post-quantum algorithms and dates for national security systems",
    "CCCS-ITSM.40.001": "Canada CCCS ITSM.40.001: post-quantum migration roadmap",
}

TRANSIT = ("key-exchange", "tls-config", "protocol", "token", "certificate", "signature", "public-key")


def refs_for(cls, kind):
    """Return a sorted list of reference IDs for a finding. Guidance only."""
    out = set()
    if cls == RL.WEAK:
        out.add("FIPS-140-3")
        out.update(["GDPR-32", "PIPEDA-4.7", "LAW25-S10"])
        if kind in TRANSIT:
            out.update(["PCI-DSS-4.2.1", "HIPAA-164.312-e2ii"])
        else:
            out.update(["PCI-DSS-3.5.1", "HIPAA-164.312-a2iv"])
        if kind == "key-material":
            out.add("PCI-DSS-3.6-3.7")
        out.add("PCI-DSS-12.3.3")
    elif cls == RL.QV:
        out.update(["NIST-IR-8547", "CNSA-2.0", "CCCS-ITSM.40.001", "PCI-DSS-12.3.3"])
    elif cls == RL.UNK and kind in ("key-material", "tls-config", "token"):
        out.add("PCI-DSS-12.3.3")
    return sorted(out)
