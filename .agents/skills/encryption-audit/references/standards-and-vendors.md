# Standards and vendor status

Every claim here has a "last verified" date and a source. "Last verified" means the date the source was checked. Where a row says "primary", the vendor's or agency's own page or document was read on that date. Anything marked **VERIFY** was not confirmed from a primary source: check it before you put it in a report.

Verify date for this file unless a line says otherwise: **2026-12-03**.

## NIST standards

| Item | Status | Source |
|---|---|---|
| FIPS 203 (ML-KEM, key exchange) | Approved 2024-08-13, effective 2024-08-14 (NIST announcement and Federal Register notice). Last verified: 2026-12-03 | https://www.nist.gov/news-events/news/2024/08/nist-releases-first-3-finalized-post-quantum-encryption-standards |
| FIPS 204 (ML-DSA, signatures) | Approved 2024-08-13, effective 2024-08-14 (NIST announcement and Federal Register notice). Last verified: 2026-12-03 | https://www.nist.gov/news-events/news/2024/08/nist-releases-first-3-finalized-post-quantum-encryption-standards |
| FIPS 205 (SLH-DSA, hash-based signatures) | Approved 2024-08-13, effective 2024-08-14 (NIST announcement and Federal Register notice). Last verified: 2026-12-03 | https://www.nist.gov/news-events/news/2024/08/nist-releases-first-3-finalized-post-quantum-encryption-standards |
| FIPS 206 (FN-DSA, from Falcon) | Not a published draft. The NIST PQC project page (primary, page footer "Updated December 02, 2026", read 2026-12-04) says Falcon "was selected for ongoing standardization; that process is underway" and lists no draft. The number "FIPS 206" comes from NIST talks, not from that page. Last verified: 2026-12-04. | https://csrc.nist.gov/projects/post-quantum-cryptography |
| HQC (backup key exchange) | Selected 2025-03-11. The NIST PQC project page (primary, updated 2026-12-02, read 2026-12-04) says HQC "was selected for ongoing standardization; that process is underway" and lists no draft. NIST said (2025) it plans a draft about a year after selection and a final in 2027; a NIST talk (2025-09) calls it FIPS 207. Do not plan on HQC before a draft exists. Last verified: 2026-12-04. | https://csrc.nist.gov/projects/post-quantum-cryptography |
| NIST IR 8547 (transition) | Final, published 2026-10-27 (primary: NIST report text read on 2026-12-03). NIST will deprecate quantum-vulnerable public-key algorithms (RSA, ECDSA, EdDSA) after 2030 and disallow them after 2035. Federal high-value and high-impact systems must use PQC for key establishment by 2030-12-31 and for signatures by 2031-12-31 (EO 14412, OMB M-26-15). TLS 1.3 is required by 2030-01-02. NIST does not expect to need to transition away from the symmetric standards (such as AES) as part of the PQC migration. Last verified: 2026-12-03 | https://csrc.nist.gov/pubs/ir/8547/final |

How the skill uses this: ML-KEM, ML-DSA and SLH-DSA are the PQ-READY algorithms. FN-DSA and HQC are not
yet counted as PQ-READY in the scanner because their standards are not confirmed final.

## National and regional roadmaps

| Item | What it says | Source |
|---|---|---|
| NSA CNSA 2.0 | Use ML-KEM-1024 and ML-DSA-87. Reported by secondary sources, consistent with each other: web browsers, servers and cloud services support and prefer CNSA 2.0 by 2025 and use it exclusively by 2033; network equipment 2026 and 2030; operating systems 2027 and 2033. The NSA PDF could not be downloaded on 2026-12-03 (HTTP 403), so these dates were not read in the primary document (FAQ version 2.1, December 2024). Last checked: 2026-12-03 | https://www.encryptionconsulting.com/education-center/what-is-cnsa-2-0/ |
| Canada, Cyber Centre ITSM.40.001 | Roadmap for Government of Canada non-classified systems (primary: cyber.gc.ca page read on 2026-12-03). April 2026: initial departmental plan, then annual progress reports. End of 2031: high-priority systems migrated. End of 2035: remaining systems migrated. Last verified: 2026-12-03 | https://cyber.gc.ca/en/guidance/roadmap-migration-post-quantum-cryptography-government-canada-itsm40001 |
| EU coordinated roadmap | Primary document read on 2026-12-04: "A Coordinated Implementation Roadmap for the Transition to Post-Quantum Cryptography, Part 1, Version 1.1, EU PQC Workstream, 11.06.2025" (the Commission page lists it as published 23 June 2025 and last updated 3 September 2026). It is addressed to Member States. By 31.12.2026: First Steps done, initial national roadmaps set, planning and pilots started for high- and medium-risk use cases. By 31.12.2030: Next Steps done, the transition for high-risk use cases completed, quantum-safe upgrades on by default. By 31.12.2035: medium-risk use cases completed, low-risk "as much as feasible". Last verified: 2026-12-04. | https://digital-strategy.ec.europa.eu/en/library/coordinated-implementation-roadmap-transition-post-quantum-cryptography |

These are government rules, not law for most private companies. They are still a good guide for planning dates.

## Spec and library facts used by the skill

| Item | Fact | Source |
|---|---|---|
| CycloneDX | Version 1.7 was announced on 2025-10-21 (primary: cyclonedx.org news). CBOM support started in 1.6. The 1.7 JSON schema was read on 2026-12-03 and confirms `cryptographic-asset` components with `cryptoProperties.assetType` of `algorithm`, `certificate`, `protocol` or `related-crypto-material`. `cbom.json` uses `specVersion` 1.7. Check for a newer version before each release of the skill. Last verified: 2026-12-03 | https://cyclonedx.org/news/cyclonedx-v1.7-released/ and https://github.com/CycloneDX/specification/blob/master/schema/bom-1.7.schema.json |
| OpenSSL 3.5 | Released 2025-04-08. Adds ML-KEM, ML-DSA and SLH-DSA. The default TLS key shares are X25519MLKEM768 and X25519. It is an LTS release, supported until 2030-04-08 (primary: openssl-library.org release notes and release policy, read on 2026-12-03). Last verified: 2026-12-03 | https://openssl-library.org/news/openssl-3.5-notes/ and https://openssl-library.org/policies/releasestrat/ |
| OpenSSH | OpenSSH 10.0 (released 2025-04-09) uses the hybrid mlkem768x25519-sha256 for key agreement by default (primary: openssh.com release notes, read on 2026-12-03). Last verified: 2026-12-03 | https://www.openssh.com/releasenotes.html |
| Go | Go 1.24 adds the `crypto/mlkem` package (ML-KEM-768 and ML-KEM-1024). X25519MLKEM768 is on by default in `crypto/tls` when `Config.CurvePreferences` is nil (primary: Go 1.24 release notes, read on 2026-12-03). Last verified: 2026-12-03 | https://go.dev/doc/go1.24 |
| Java, .NET | Java: JEP 496 (ML-KEM) and JEP 497 (ML-DSA) are both "Closed / Delivered" in JDK 24 (primary: openjdk.org, read on 2026-12-03). .NET 10 and Windows CNG have ML-KEM and ML-DSA generally available (November 2025), as reported by a Microsoft Tech Community blog, not by .NET documentation. Last verified: 2026-12-03 | https://openjdk.org/jeps/496 , https://openjdk.org/jeps/497 and https://techcommunity.microsoft.com/t5/microsoft-security-community/post-quantum-cryptography-apis-now-generally-available-on/ba-p/4469093 |
| Agent Skills format | `name`: up to 64 characters, lowercase letters, digits and hyphens, no leading or trailing hyphen, should match the folder name. `description`: required, up to 1024 characters. Body under about 500 lines is recommended. Last verified: 2026-12-03 | https://agentskills.io/specification |

## Cloud and CDN vendor status

Vendor status changes often. Always re-check before you tell a user "your vendor supports X".

| Vendor | Status found | Source |
|---|---|---|
| AWS CloudFront | Client-to-edge connections prefer hybrid PQ key exchange. No customer action, but clients must be new enough. Last verified: 2026-12-03 | https://aws.amazon.com/security/post-quantum-cryptography/aws-pq-readiness-confidentiality/ |
| AWS ALB and NLB | Opt-in. Choose a security policy with PQ in its name on the listener. These offer hybrid ML-KEM key exchange and also accept classical clients. The console default is ELBSecurityPolicy-TLS13-1-2-Res-PQ-2025-09 for both. Other methods (CLI, CloudFormation, CDK) still default to ELBSecurityPolicy-2016-08. Both pages list the same family (for example ELBSecurityPolicy-TLS13-1-2-PQ-2025-09, plus FIPS variants), and the ALB page also lists CNSA 2.0 variants dated 2026-07. Primary: AWS documentation, read on 2026-12-03. Last verified: 2026-12-03 | https://docs.aws.amazon.com/elasticloadbalancing/latest/application/describe-ssl-policies.html and https://docs.aws.amazon.com/elasticloadbalancing/latest/network/describe-ssl-policies.html |
| AWS KMS, ACM, Secrets Manager | Hybrid ML-KEM TLS on the service endpoints. Support for the older CRYSTALS-Kyber is removed from all AWS service endpoints in 2026 in favour of ML-KEM. AWS KMS and AWS Private CA support ML-DSA (primary: AWS blog and AWS post-quantum page, read on 2026-12-03). Last verified: 2026-12-03 | https://aws.amazon.com/blogs/security/ml-kem-post-quantum-tls-now-supported-in-aws-kms-acm-and-secrets-manager/ and https://aws.amazon.com/security/post-quantum-cryptography/ |
| Google Cloud KMS | ML-KEM, ML-DSA and SLH-DSA keys reported generally available. Last verified: 2026-12-03 | https://cloud.google.com/blog/products/identity-security/pqc-in-plaintext-google-clouds-post-quantum-cryptography-roadmap |
| Google Cloud load balancers | Post-quantum key exchange (X25519MLKEM768) is enabled by default since October 2026 for load balancers with no SSL policy, or an SSL policy without a PQ setting. Set `post-quantum-key-exchange` to DEFERRED in an SSL policy to delay it until October 2027. After October 2027 it is always on. It applies to client-to-load-balancer connections (primary: Google Cloud documentation, read on 2026-12-03). No ML-DSA certificate support was found. Last verified: 2026-12-03 | https://docs.cloud.google.com/load-balancing/docs/post-quantum-tls |
| Microsoft Windows | ML-KEM and ML-DSA are in CNG (generally available November 2025). TLS hybrid key exchange with ML-KEM groups is in Windows 11 from update KB5089573 (24H2 and 25H2) and KB5095091 (26H1), and in Windows Server 2025 from KB5099536 (Microsoft FAQ dated 2026-09-14). The FAQ's "ML-KEM-1024 only" is the CNSA 2.0 planning list, not a Windows limit. Last verified: 2026-12-03 | https://techcommunity.microsoft.com/blog/post-quantum-crypto-tech-blog/windows-tls-1-3-and-post-quantum-crypto-faq/4556389 |
| Azure Front Door | Supports TLS 1.3 hybrid key establishment (classical plus ML-KEM) for client-to-Azure connections only (Microsoft Tech Community post, 2026-11-06). Last verified: 2026-12-03 | https://techcommunity.microsoft.com/blog/post-quantum-crypto-tech-blog/azure-front-door-now-supports-post-quantum-resilient-hybrid-tls-1-3/4571081 |
| Azure Key Vault, Managed HSM, Application Gateway | Key Vault (Microsoft Learn page dated 2026-11-17) and Managed HSM (page dated 2026-05-21) list only EC, RSA and AES (oct) key types, with no ML-KEM, ML-DSA or other post-quantum type. Application Gateway (TLS policy page, ms.date 2026-08-18) mentions no post-quantum or hybrid group and lists no key-exchange groups at all; TLS 1.3 is available only in the 2022 predefined policies and CustomV2 on v2 SKUs, so a gateway on an older policy is limited to TLS 1.2 or lower. All read 2026-12-04. Last verified: 2026-12-04. | https://learn.microsoft.com/en-us/azure/application-gateway/application-gateway-ssl-policy-overview |
| Cloudflare | Over 60% of client traffic used PQ key exchange by February 2026. PQ authentication to customer origins (Authenticated Origin Pulls, custom origin trust store) reported. Origin-side support is shown on Cloudflare Radar. Last verified: 2026-12-03 | https://blog.cloudflare.com/radar-origin-pq-key-transparency-aspa/ |
| Akamai | Client-to-edge uses X25519MLKEM768. The "Post Quantum Cryptography (PQC) to Origin" behavior is added and switched on by you, needs an origin with TLS 1.3 and X25519MLKEM768, and falls back to X25519 otherwise (Akamai TechDocs). Last verified: 2026-12-03 | https://techdocs.akamai.com/property-mgr/docs/pqc-origin |
| Fastly | TLS 1.3 clients get post-quantum key exchange without action. Edge-to-origin is a per-backend setting (`ssl_enable_pq_kex`), on by default in Compute (Fastly blog). Last verified: 2026-12-03 | https://www.fastly.com/blog/post-quantum-key-exchange-origins |
| Oracle Cloud (OCI) | Oracle Database documents ML-KEM and ML-DSA in its own TLS stack. The OCI Load Balancer cipher-suite page and the OCI Vault key overview (Oracle documentation, no page dates shown, read 2026-12-04) mention no post-quantum, ML-KEM, ML-DSA or hybrid key exchange; Vault lists AES, RSA and ECDSA. This shows the pages say nothing, not that the feature is absent. Report it as "not documented as of 2026-12-04". | https://docs.oracle.com/en-us/iaas/Content/KeyManagement/Concepts/keyoverview.htm |
| IBM, Azure CDN and other vendors | Not checked by this project. Ask the vendor, and write the answer with a date. Last reviewed: 2026-12-03 | n/a |

## Rules the skill takes from this

1. A finding is only "PQ-READY" when it uses a final NIST algorithm (ML-KEM, ML-DSA, SLH-DSA) or a hybrid group made of one.
2. Pre-standard names (Kyber, Dilithium, X25519Kyber768Draft00) are reported as UNKNOWN with a fix to move to the final names.
3. When a vendor status is **VERIFY**, the report says "vendor status unverified" and does not claim support or lack of support.

## Compliance standards and law

| Item | Fact | Source |
|---|---|---|
| PCI DSS 4.2.1 | "Strong cryptography and security protocols are implemented as follows to safeguard PAN during transmission over open, public networks." The certificate-validity bullet and 4.2.1.1 (inventory of trusted keys and certificates) were future-dated until 31 March 2025 and are now required. PCI DSS v4.0.1, June 2024, p. 113 and 116. Last verified: 2026-12-04 | PCI DSS v4.0.1 PDF (primary, read 2026-12-04) |
| PCI DSS 3.5.1 | "PAN is rendered unreadable anywhere it is stored" by keyed or plain hashes, truncation, index tokens, or strong cryptography with key management. 3.5.1.1 (keyed hashes of the entire PAN, replaces the plain-hash bullet) and 3.5.1.2 (disk-level encryption only on removable media unless another method is also used) were future-dated until 31 March 2025 and are now required. v4.0.1 p. 90, 91, 93. Last verified: 2026-12-04 | PCI DSS v4.0.1 PDF (primary, read 2026-12-04) |
| PCI DSS 3.6 and 3.7 | 3.6.1 protects keys against disclosure and misuse. 3.6.1.2: keys are KEK-wrapped, in a secure cryptographic device, or in at least two full-length components or shares. 3.6.1.3 fewest custodians, 3.6.1.4 fewest locations. 3.7.1 generation, 3.7.2 distribution, 3.7.3 storage, 3.7.4 cryptoperiod and key change (rotation), 3.7.5 retirement, replacement or destruction, 3.7.6 split knowledge and dual control, 3.7.7 anti-substitution, 3.7.8 custodian acknowledgment. 3.6.1.1 and 3.7.9 are for service providers only. The production-versus-test key bullet in 3.6.1.1 was future-dated until 31 March 2025 and is now required. v4.0.1 p. 96 to 109. Last verified: 2026-12-04 | PCI DSS v4.0.1 PDF (primary, read 2026-12-04) |
| PCI DSS 12.3.3 | "Cryptographic cipher suites and protocols in use are documented and reviewed at least once every 12 months": an inventory, trend monitoring, and a documented response plan. Best practice until 31 March 2025, required after. v4.0.1 p. 299. Last verified: 2026-12-04 | PCI DSS v4.0.1 PDF (primary, read 2026-12-04) |
| Quebec, CQLR c. P-39.1, s. 10 | "A person carrying on an enterprise must take the security measures necessary to ensure the protection of the personal information collected, used, communicated, kept or destroyed and that are reasonable given the sensitivity of the information, the purposes for which it is to be used, the quantity and distribution of the information and the medium on which it is stored." The text does not name encryption. History line: 1993, c. 17, s. 10; 2006, c. 22, s. 113. Official text "Updated to October 15, 2026", p. 8 of 38. Quote checked against page 8 of the PDF by the project owner on 2026-12-04. Last verified: 2026-12-04 | CQLR c. P-39.1, Québec Official Publisher PDF (primary) |

How the skill uses this: encryption findings map to PCI DSS 3.5.1, 3.6/3.7, 4.2.1 and 12.3.3 as requirements. For
Law 25 s. 10 they are only evidence that a "reasonable" security measure was taken, because the section names no
technology. The PCI version table in v4.0.1 (p. 35) lists v4.0.1 as "Retired: To be determined" as of June 2024;
check the PCI SSC site for the current version before a report claims "current". The v4.0 to v4.0.1 summary of
changes was not read.

## Open VERIFY items (one list)

None. Every fact in this file was read from a primary source or is labelled as secondary where it says so. One
caveat remains, written in its row: the CNSA 2.0 dates come from secondary sources only. If a new **VERIFY** appears, list it here with the exact thing to check.
