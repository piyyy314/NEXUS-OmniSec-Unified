# Incident Response Plan

> **INTERNAL ONLY — operational readiness document.** This is a project incident-response plan and exercise record, not evidence of a completed CMMC/FedRAMP assessment or authorization. Reviewed for current hosting and test references on 2026-12-25.
**Document ID:** S313-IR-PLAN-2026-001  
**Version:** 1.1 | **Original date:** 2026-08-31 | **Reviewed:** 2026-12-25  
**Owner:** Shadow313 NEXUS project operator | **System:** Shadow313 NEXUS  
**Satisfies:** NIST SP 800-53 IR-1, IR-2, IR-4, IR-5, IR-6, IR-8 | CMMC IR.2.092, IR.2.093, IR.2.097

---

## 1. Purpose and Scope

This Incident Response Plan defines procedures for detecting, containing, eradicating, and recovering from security incidents affecting Shadow313 / VANGUARD-313 systems. It satisfies IR-8 (Incident Response Plan) and complements the existing Ghost-Watch CADL active defense system (IR-4/IR-5/IR-6 already implemented).

**Scope:** All components within the defined Shadow313 NEXUS project boundary — the public static site on Cloudflare Pages, local CLI, local Docker deployments, and Azure identity/key-vault services only where explicitly configured. The Python FastAPI backend is not hosted or connected in production.

---

## 2. Incident Response Team

| Role | Individual | Contact | Backup |
|------|-----------|---------|--------|
| Incident Commander | Primary project operator | pitty313@proton.me | Designated backup pending |
| Technical Lead | Primary project operator | pitty313@proton.me | Designated backup pending |
| Communications Lead | Primary project operator | pitty313@proton.me | Designated backup pending |

*Note: The current operating model is single-operator. Identify and verify a backup contact before relying on this plan for a formal assessment or authorization.*

---

## 3. Incident Classification

| Severity | Definition | Response Time | Examples |
|----------|-----------|--------------|---------|
| **CRITICAL** | Active exploitation, data breach, key compromise | Immediate (< 1 hour) | CRQC key theft, 313-BIND chain tamper, unauthorized admin access |
| **HIGH** | Suspected compromise, significant vulnerability | < 4 hours | Failed MFA attempts, anomalous NEXUS alerts, CVE in critical dependency |
| **MEDIUM** | Policy violation, minor vulnerability | < 24 hours | Misconfiguration, non-critical CVE, Ghost-Watch deception trigger |
| **LOW** | Informational, no immediate risk | < 72 hours | Scan detection, low-severity finding, training gap |

---

## 4. Detection Sources (IR-5 — Already Implemented)

| Source | Tool | Alert Channel |
|--------|------|--------------|
| Threat detection | NEXUS Engine (historical 42-threat controlled-corpus result reported 100% detection at threshold 0.60; corpus not retained; not a live detection rate) | Console + session audit |
| Active deception | Ghost-Watch CADL (5-tier escalation) | Telegram notification |
| Supply chain | Plugin signer (ML-DSA-65 verification) | Console alert |
| Kernel-level | eBPF syscall tracing (zero_evasion_countermeasure) | AEGIS alert |
| VSAT/RF | Ground segment sweep (SNR, clock skew) | AEGIS dashboard |
| Audit chain | 313-BIND receipt verification | Ledger chain break alert |
| Vulnerability | Bandit + dependency audit + Gitleaks + Trivy + Checkov + posture scanner | CI/CD pipeline |

---

## 5. Incident Response Phases

### Phase 1: Preparation
- Maintain this IR Plan (reviewed annually)
- Ensure NEXUS Engine and Ghost-Watch are operational
- Verify 313-BIND audit chain integrity weekly
- Conduct annual tabletop exercise (IR-2/IR-3)

### Phase 2: Detection & Analysis
```
DETECTION CHECKLIST:
□ Identify alert source (NEXUS / Ghost-Watch / AEGIS / manual)
□ Classify severity (CRITICAL / HIGH / MEDIUM / LOW)
□ Document initial indicators in session audit log
□ Preserve 313-BIND receipts for forensic chain of custody
□ Determine scope: which systems/data affected?
□ Assess if active exploitation is ongoing
```

### Phase 3: Containment

**Short-term containment (immediate):**
```bash
# Isolate affected system
shadow313 aegis --cadl-escalate --level 3

# Block suspicious IPs
shadow313 defense --firewall-block <IP>

# Revoke compromised credentials
# Azure AD B2C: disable account immediately
# Rotate affected API keys in Azure Key Vault

# Preserve evidence before containment changes
shadow313 temporal --export-receipts --output forensic_$(date +%Y%m%d).json
```

**Long-term containment:**
- Deploy Ghost-Watch decoys to monitor attacker behavior
- Enable enhanced logging across all modules
- Notify affected external services (Cloudflare, GitHub, Azure, and enabled identity/AI providers) if applicable

### Phase 4: Eradication
```
ERADICATION CHECKLIST:
□ Identify root cause (CVE, misconfiguration, insider, supply chain)
□ Remove malicious artifacts (malware, backdoors, unauthorized accounts)
□ Patch or mitigate exploited vulnerability
□ Rotate ALL cryptographic keys if key compromise suspected:
  - ML-DSA-65 signing key (DW-1); SLH-DSA remains simulated and is not a production signing path
  - ML-DSA-65 proxy key (hardened_binding.py)
  - Argon2id session key (crypto_store.py)
  - Azure Key Vault secrets
□ Verify 313-BIND chain integrity after eradication
□ Run full posture scan: python scripts/shadow313_posture_scanner.py
□ Run the current test suite and record the commit SHA, GitHub Actions run ID, passed/skipped/failed counts, and warnings. Do not hardcode a historical test count.
```

### Phase 5: Recovery
```
RECOVERY CHECKLIST:
□ Restore from verified backup (SHA3-256 hash verified)
□ Verify system integrity using the current CI run, dependency/security scans, and a documented posture report; do not infer GREEN from a stale score.
□ Re-enable services in controlled sequence
□ Monitor for 72 hours post-recovery for recurrence
□ Verify 313-BIND audit chain continuity
□ Document recovery timeline in incident report
```

### Phase 6: Post-Incident Activity (Lessons Learned)
- Complete incident report within 5 business days (template: Section 7)
- Update this IR Plan if gaps identified
- Update SSP if new controls required
- Brief stakeholders on findings and remediation
- Add new detection signatures to NEXUS Engine if applicable

---

## 6. Reporting Requirements (IR-6)

### Internal Reporting
- All incidents documented in 313-BIND audit chain (automatic)
- CRITICAL/HIGH incidents: immediate notification to system owner
- Incident report completed within 5 business days of closure

### External Reporting
| Scenario | Report To | Timeline |
|----------|-----------|---------|
| Personal data breach (PIPEDA) | Office of the Privacy Commissioner of Canada | 72 hours |
| Federal system compromise (if FedRAMP authorized) | US-CERT / CISA | 1 hour (CRITICAL), 24 hours (HIGH) |
| Criminal activity | RCMP Cybercrime Unit | As appropriate |
| Cloudflare/GitHub/Azure compromise | the affected provider security teams | Immediately |

### STIX Export for Incident Sharing
```bash
# Export incident indicators in STIX 2.1 format
shadow313 stix --export --incident <incident_id> --output stix_report.json
```

---

## 7. Incident Report Template

```
INCIDENT REPORT — S313-IR-{YYYY}-{SEQ}
=======================================
Date/Time Detected:
Date/Time Contained:
Date/Time Resolved:
Severity:
Incident Commander:

SUMMARY:
[2-3 sentence description]

TIMELINE:
[Chronological events with timestamps]

ROOT CAUSE:
[Technical root cause analysis]

IMPACT:
- Systems affected:
- Data affected:
- 313-BIND receipts affected:
- Downtime:

CONTAINMENT ACTIONS:
[What was done to stop the incident]

ERADICATION ACTIONS:
[What was done to remove the threat]

RECOVERY ACTIONS:
[How systems were restored]

LESSONS LEARNED:
[What will be done differently]

CONTROL GAPS IDENTIFIED:
[Any SSP/POA&M updates required]

EVIDENCE:
- 313-BIND receipt chain: [export path]
- NEXUS detection log: [session ID]
- Ghost-Watch telemetry: [export path]
```

---

## 8. Annual Tabletop Exercise Record (IR-2/IR-3)

| Exercise Date | Scenario | Participants | Duration | Findings | Next Exercise |
|--------------|----------|-------------|----------|---------|--------------|
| 2026-08-31 | CRQC key-theft tabletop simulation (see docs/crqc001_exploit_simulation.md) | Project operator | 2 hours | Historical exercise; findings require current revalidation | 2027-Q4 |

*Note: The CRQC-001 exploit simulation document (docs/crqc001_exploit_simulation.md) serves as the tabletop exercise record for 2026. It records a controlled tabletop scenario; it is not a real incident or proof of production detection coverage.*

---

## 9. Document Control
| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.1 | 2026-12-25 | Shadow313 NEXUS project operator | Updated hosting, test-evidence, and PQC status; removed stale fixed test count |\n| 1.0 | 2026-08-31 | Project operator | Initial IR Plan |

**Next Review:** 2027-08-31 (annual)  
**Next Tabletop Exercise:** Q4 2027