# ⌬ NEXUS OMNISEC // UNIFIED SECURITY WORKSPACE

**DEFENSIVE ENGINEERING · PQC RESEARCH · AI-ASSISTED ANALYSIS**

[![React 19](https://img.shields.io/badge/React-19-61dafb.svg?style=for-the-badge&logo=react)](https://react.dev/)
[![Vite 8](https://img.shields.io/badge/Vite-8-646cff.svg?style=for-the-badge&logo=vite)](https://vite.dev/)
[![Python 3.12](https://img.shields.io/badge/Python-3.12-3776ab.svg?style=for-the-badge&logo=python)](https://www.python.org/)

*A full-stack security-engineering workspace combining a browser client, Python services, deployment configuration, and research-oriented security modules.*

**Deployment boundary:** GitHub Pages is disabled for this repository and cannot host the API, workers, or persistent services; those require a separately secured backend. No operational-readiness, certification, or compliance badge is asserted. See [`LICENSE`](LICENSE) for the license terms.


---

## 🛰️ Executive Overview

**NEXUS OmniSec Unified** is a research and defensive-engineering workspace bringing together five related security modules:

1. **Aegis Sentinel Security Dashboard** — SOC-style monitoring views, heuristic AST analysis, and security posture auditing.
2. **Ghost-Watch Workstation** — operations interface and canary-trap experiments.
3. **SatExpert SatCom Intelligence (TSI)** — VSAT/SIGINT research modules and satellite-operations visualizations; many panels use simulated or sample data.
4. **Shadow313 NEXUS Engine** — threat detection (ATT&CK coverage computed from the 50-technique COVERAGE_MAP: 40/50 detected or blocked), behavioral baseline drift monitoring (`SentinelBaseline` v6.0.0), and STIX/TAXII threat intelligence.
5. **Project AEON & The SecureDev Arsenal** — post-quantum cryptography research. Real ML-DSA-65 (FIPS 204, via `pqcrypto`, not a FIPS-validated module) is used for ledger/trust-registry signing (DW-1). There is no real ML-KEM key establishment today; ML-KEM-768 in the 3-1-3 design below is a research target, not a deployed key exchange.

---

## Components

- A browser-based workstation client (React/TypeScript).
- Python security services and research modules.
- Deployment configuration for running the stack locally or on a separately secured backend.
- Research and compliance-planning documentation. Planning documents are self-assessed and aspirational; they do not establish FedRAMP, CMMC, SOC 2, or FIPS module validation.

Internal directory layout is intentionally not documented here; see the repository tree.

---

## ⚡ Quick Start

### 1. Launch the Unified Web Workstation (`client/`)

```bash
cd client
npm install --legacy-peer-deps
npm run dev
```
> Workstation interface will be active at the local address printed by Vite (the client `dev` script uses port 3130).

### 2. Launch the Python Intelligence Engine (`core/`)

```bash
cd core
python -m venv venv
venv\Scripts\activate       # On Windows
pip install -r requirements.txt
```

#### Run the Process Sentinel Daemon
```bash
python arsenal/process_sentinel.py
```

#### Project AEON research script
The AEON script is a research/demo entry point, not a production service; review it before running.

---

## 🔐 The 3-1-3 Security Protocol (research design)

The **3-1-3 Protocol** is a research design for cryptographic downgrade protection. It is **not** a deployed protocol: the current AEON demo hashes constant placeholder byte strings with SHA3-512 and does not perform ML-KEM-768 key establishment or ML-DSA-65 signing.

Design target:

$$\mathcal{H}_{313} = \text{SHA3-512}\Big(\text{ML-KEM-768} \parallel \text{ML-DSA-65} \parallel \text{QE-BIM Bell State}\Big)$$

Verified current state: real ML-DSA-65 signing exists elsewhere in this project (DW-1, via `pqcrypto`, not a FIPS-validated module). Real ML-KEM-768 key establishment, hybrid TLS, HSM custody (DW-2), and external cryptographic validation remain open work.

---

## 🛰️ SatExpert TSI Modules

The client includes SatCom research panels covering command-and-control visualization, SIGINT/RF analysis concepts, quantum-defense research, red/purple-team simulations, and forensics/audit views. Panels are research and simulation surfaces unless a panel explicitly states it is connected to a live, authorized data source.

---

## 📜 License

Distributed under the **MIT License**. See [`LICENSE`](LICENSE) for more information.

## 👤 Author & Maintainer
* **Architect:** Mohamad Matar ([@piyyy314](https://github.com/piyyy314))
* **Identity:** Shadow313 / Baalbek 313 Intelligence Labs
