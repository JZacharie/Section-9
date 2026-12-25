# Section 9 — Agentic Software Factory

> *"Autonomy within boundaries. Specialized units. Zero bureaucracy."*

**Live Portal (GitHub Pages):**
- **Software Factory (Multilingual EN / FR):** https://jzacharie.github.io/Section-9/
- **English Direct Link:** https://jzacharie.github.io/Section-9/en.html
- **French Direct Link:** https://jzacharie.github.io/Section-9/fr.html
- **Fun Mode — 3D Cyberpunk Portal:** https://jzacharie.github.io/Section-9/cyberpunk.html
- **Live Status Page:** https://jzacharie.github.io/Section-9/status.html

---

## Project Overview

**Section 9** is a **Kubernetes / FaaS-native Agentic Software Factory** designed like an elite engineering organization.

Instead of running an unmanageable swarm of isolated prompts, Section 9 structures the entire software delivery lifecycle — **from [BMAD Method](https://www.bmadcode.com) functional discovery ([docs](https://docs.bmad-method.org) · [GitHub](https://github.com/bmad-code-org/BMAD-METHOD)) to 24/7 Agentic SRE operations** — across four strictly decoupled planes:

- **User Context & Decision-Makers (Plane 0):** Human-led BMAD discovery, explicit *Go / No-Go* executive arbitration, pre-production UAT, and direct voice/conversational status queries without triggering code changes (`Iris` / `Moshi` bridging BMAD and observability).
- **Governance, HR & Routing (Control Plane):** Contract-based agent staffing (`Amaraki`), real-time LLM routing and PII anti-exfiltration through an **AI Gateway** (`Pylos`), unified enterprise knowledge & organization under ACL/RBAC (`Mnemosyne`), **Skill Builder & Frugal Training** (`Skills Factory`), and PR/Issue oversight (`Togusa`).
- **Ephemeral Execution (Execution Plane):** A **fully extensible specialist squad (no fixed headcount)** instantiated on demand as ephemeral **Kubernetes or FaaS Jobs** inside isolated namespaces (`Standard` vs `Sensitive` with zero Internet egress).
- **Observability & 24/7 Agentic SRE:** Continuous cluster probing and bounded auto-remediation (`Kusanagi`), OTLP / FinOps telemetry (`OpenObserve`), and ephemeral secrets (`Vault / OpenBao`).

![End-to-End Agentic Lifecycle: BMAD, Software Factory & 24/7 SRE](docs/assets/cycle_agentic_bmad_sre_en.svg)

---

## Architecture Blueprints (Excalidraw, Draw.io & Kubernetes)

Editable sources with Kubernetes icons:
- **Excalidraw (with embedded K8s SVG icons):** [`section9-software-factory.excalidraw`](docs/architecture/section9-software-factory.excalidraw) · [`section9-k8s-technical.excalidraw`](docs/architecture/section9-k8s-technical.excalidraw) · [`section9-rag-memory.excalidraw`](docs/architecture/section9-rag-memory.excalidraw) · [`section9-database-erd.excalidraw`](docs/architecture/section9-database-erd.excalidraw)
- **RAG, 4-Tier Memory & Database ERD Specifications:** [`RAG_AND_MEMORY_SPEC.md`](docs/architecture/RAG_AND_MEMORY_SPEC.md) · [`DATABASE_ARCHITECTURE_AND_ERD.md`](docs/architecture/DATABASE_ARCHITECTURE_AND_ERD.md) ([Mnemosyne#93](https://github.com/JZacharie/Mnemosyne/issues/93) · [#94](https://github.com/JZacharie/Mnemosyne/issues/94) · [#95](https://github.com/JZacharie/Mnemosyne/issues/95) · [#96](https://github.com/JZacharie/Mnemosyne/issues/96))
- **Draw.io (2 Tabs, `mxgraph.kubernetes.icon2`):** [`section9-architecture.drawio`](docs/architecture/section9-architecture.drawio)

### 1. Software Factory (SDLC & Governance)
![Section 9 — Software Factory (SDLC & Governance)](docs/assets/arch_software_factory.svg)

### 2. Technical Principle — Kubernetes & Pods (`jo3` Cluster)
![Section 9 — Technical Principle: Kubernetes & Pods Architecture](docs/assets/arch_k8s_technical.svg)

---

## Core Objectives

1. **Industrialize delivery without sacrificing business rigor:** Functional interviews ([BMAD Method](https://docs.bmad-method.org)), explicit coding rules, and strategic trade-offs remain human-led; the **Software Factory** builds code, tests, security scans, and executive decision decks.
2. **Guarantee 0% sensitive data exfiltration:** Real-time sensitivity-based LLM routing via an **AI Gateway ([Pylos](https://github.com/JZacharie/Pylos))** — confidential / PII workloads stay strictly on **sovereign local GPUs** (`Ollama` / `vLLM`), while public/standard workloads can use Cloud APIs under FinOps budget caps.
3. **Business-driven extensible squad & token frugality:** No fixed agent count — **Business teams** create new specialists as new needs emerge (e.g., *Financial Advisory*, *Marketing*, *Training*…), alongside technical/ops specialists (e.g., *FinOps Controller*, *Security Posture / Trivy & CIS*, *News Curator*, *Code Reviewer*, *SRE*). The **Skill Builder** (**Skills Factory**) trains and right-sizes each agent for **token frugality**, dynamically injecting versioned skills for the duration of the Job (**Kubernetes or FaaS**).
4. **Unify enterprise knowledge and organization under ACL/RBAC:** 4-database hybrid RAG ([Mnemosyne](https://github.com/JZacharie/Mnemosyne): Qdrant Vector DB, Knowledge Graph, PostgreSQL SQL, Redis Cache) filtered upstream by mission contract.
5. **Operate continuously 24/7 (Agentic SRE):** Planned releases (Canary / Blue-Green), continuous observability ([Kusanagi](https://github.com/JZacharie/Kusanagi) + OpenObserve), bounded auto-remediation, and automated Post-Mortem / L&D feedback loops.

---

## Current Progress (as of 2026-12-25 · V1 100% GO Production · 12/12 Issues & E2E PASS)

**Master Tracking EPIC:** [JZacharie/Section-9#1](https://github.com/JZacharie/Section-9/issues/1) (CLOSED) · **Master Test Plan V1:** [`docs/TEST_PLAN_V1.md`](docs/TEST_PLAN_V1.md) · **Live Gate Verifier:** `python scripts/verify_v1_readiness.py`

All 12 V1 child issues across Phases 1–4 are **CLOSED** and the **Wave D End-to-End SIT campaign** (`T-E2E-01` / `T-E2E-02`) **PASSED** — Gate Decision: **`GO`** (see [`docs/SIT_CAMPAIGN_V1_REPORT.md`](docs/SIT_CAMPAIGN_V1_REPORT.md)). Post-V1 hardening on Dec 24–25 also added incremental `xpool` indexing & Qdrant ACL payload indexes ([Mnemosyne#108–#111](https://github.com/JZacharie/Mnemosyne/pulls)), `Opencode`/`KiroKli` harnesses ([Togusa#9](https://github.com/JZacharie/Togusa/issues/9)), PostgreSQL `18.7` (`pg-vectorscale 18.7.0`), k3s `v1.37.4+k3s1`, and Cilium `1.18.18`.

| Phase | Issues | Progress | Key Completed Milestones | Gate Status |
|---|---:|---|---|---|
| **Phase 1 — Security Core & Zero-Bypass** | 1/1 | **100% ✅** | `s9-exec-standard`/`s9-exec-sensitive` Zero-Egress NetPol & Kyverno `Enforce` ([jo3#465](https://github.com/JZacharie/jo3/issues/465) CLOSED), `readOnlyRootFilesystem`, PG 18.7, k3s v1.37.4, Cilium 1.18.18, Sovereign `llama3.1:8b`, Secret-Guard | **GO ✅** |
| **Phase 2 — Talent Broker & Skills Factory** | 2/2 | **100% ✅** | Ephemeral virtual keys & `max_budget_eur` ([Pylos#299](https://github.com/JZacharie/Pylos/issues/299) CLOSED), `MissionContract` validation, versioned Skills & `FrugalityTier` ([Amaraki#104](https://github.com/JZacharie/Amaraki/issues/104) CLOSED) | **GO ✅** |
| **Phase 3 — 4-DB Hybrid RAG, ACL & xpool** | 7/7 | **100% ✅** | Transactional Outbox & PG RLS ([Mnemosyne#96](https://github.com/JZacharie/Mnemosyne/issues/96)), upstream ACL ([#92](https://github.com/JZacharie/Mnemosyne/issues/92)), Hybrid Dense+BM25/RRF ([#93](https://github.com/JZacharie/Mnemosyne/issues/93)), 4-Tier CoALA Memory ([#94](https://github.com/JZacharie/Mnemosyne/issues/94)), Bi-Temporal Graph ([#95](https://github.com/JZacharie/Mnemosyne/issues/95)), incremental private `xpool` RAG + signed HTTPS shares ([jo3#467](https://github.com/JZacharie/jo3/issues/467) · [#98](https://github.com/JZacharie/Mnemosyne/issues/98) · `#108–#111`) — all CLOSED | **GO ✅** |
| **Phase 4 — BMAD, L&D & 24/7 Agentic SRE** | 2/2 | **100% ✅** | BMAD/Moshi → Amaraki Contract, Pre-Prod UAT Gate, L&D Scoring & `Opencode`/`KiroKli` harnesses ([Togusa#7](https://github.com/JZacharie/Togusa/issues/7) · [#9](https://github.com/JZacharie/Togusa/issues/9)), Graph sync + bounded SRE/Post-Mortem ([Kusanagi#247](https://github.com/JZacharie/Kusanagi/issues/247) CLOSED), OTLP/RUM, k6 canaries & FinOps/CO2 dashboard | **GO ✅** |
| **Wave D — End-to-End SIT Campaign** | EPIC #1 | **100% ✅** | `T-E2E-01` (Full SDLC Mission) & `T-E2E-02` (24/7 SRE Loop & Post-Mortem) **PASS** ([PR #3](https://github.com/JZacharie/Section-9/pull/3)) | **GO ✅** |

---

## Ecosystem & Linked Projects

| Functional Role | Project | Repository |
|---|---|---|
| HR & Mission Orchestrator (Talent Broker & Engagement Lead) | **Amaraki** | [JZacharie/Amaraki](https://github.com/JZacharie/Amaraki) |
| Sovereign AI Gateway, PII Anti-Exfiltration & FinOps Router | **Pylos** | [JZacharie/Pylos](https://github.com/JZacharie/Pylos) |
| Enterprise Knowledge & Organization (4-DB Hybrid RAG) | **Mnemosyne** | [JZacharie/Mnemosyne](https://github.com/JZacharie/Mnemosyne) |
| PR, Issue & Planning Cockpit (Human Validation) | **Togusa** | [JZacharie/Togusa](https://github.com/JZacharie/Togusa) |
| Cluster Supervision & 24/7 Agentic SRE | **Kusanagi** | [JZacharie/Kusanagi](https://github.com/JZacharie/Kusanagi) |
| Direct Status Query Bridge (Voice between BMAD & Observability) | **Iris & Moshi** | [JZacharie/Iris](https://github.com/JZacharie/Iris) · [JZacharie/Moshi](https://github.com/JZacharie/Moshi) |
| Global `jo3` Cluster Status Page | **jo3-status** | [JZacharie/jo3-status](https://github.com/JZacharie/jo3-status) |

---

## Repository Contents

| Path | Description |
|---|---|
| [`site/index.html`](site/index.html) | **Software Factory Portal (Multilingual default — EN with automatic FR/EN detection & switcher)** — 4-plane organization, frugal Skill Builder, interactive BMAD → 24/7 SRE lifecycle, extensible squad, and 4-DB hybrid RAG. |
| [`site/fr.html`](site/fr.html) | **French Software Factory Portal** — complete French version with `FR / EN` switcher. |
| [`site/cyberpunk.html`](site/cyberpunk.html) | **Fun Mode — 3D Cyberpunk Portal** — interactive Three.js 10-slide presentation with live telemetry. |
| [`site/status.html`](site/status.html) | **Section 9 Status Page** — live health of platform services, extensible specialist roster, and 4-phase roadmap (with explicit snapshot fallback outside SSO). |
| [`.github/workflows/pages.yml`](.github/workflows/pages.yml) | **GitHub Pages CI** — automatically deploys `site/` on every push to `main`. |
| [`presentations/Plan_Action_Agentic_Talent_Squad_OS.pptx`](presentations/Plan_Action_Agentic_Talent_Squad_OS.pptx) | **Executive Deck (PPTX)** — Agentic Talent & Squad OS vision, BMAD → 24/7 SRE lifecycle, 5 pillars, and 4-phase roadmap. |
| [`presentations/Section9_Architecture_Cyberpunk.pptx`](presentations/Section9_Architecture_Cyberpunk.pptx) | **Section 9 Architecture Deck (PPTX)** — 5-layer overview, actors, security flows, and governance. |
| [`docs/Plan_Action_Agentic_Talent_Squad_OS.md`](docs/Plan_Action_Agentic_Talent_Squad_OS.md) | Executive action plan & target architecture reference. |
| [`docs/TEST_PLAN_V1.md`](docs/TEST_PLAN_V1.md) | **Master V1 Test Plan** — 26 structured test cases (`T-P1-01` → `T-E2E-02`) covering Security, Zero-Egress, FinOps, Skills Factory, ACL RAG, 24/7 SRE & E2E validation. |
| [`docs/ACTION_PLAN.md`](docs/ACTION_PLAN.md) | V1 Production Readiness roadmap (80% → 100%) linked to EPIC `#1` and component issues. |
| [`docs/REVIEW-PROJETS-2026-11-29.md`](docs/REVIEW-PROJETS-2026-11-29.md) | Technical review of ecosystem repositories (CI/CD, test coverage, security). |
| [`docs/architecture/section9-software-factory.excalidraw`](docs/architecture/section9-software-factory.excalidraw) | **Editable Excalidraw — Software Factory** — SDLC & Governance (BMAD → Run 24/7) with embedded SVG icons. |
| [`docs/architecture/section9-k8s-technical.excalidraw`](docs/architecture/section9-k8s-technical.excalidraw) | **Editable Excalidraw — Technical Principle (K8s / Pods)** — Cluster `jo3`, Namespaces, Jobs, NetworkPolicies, GPU Node & 4-DB RAG with 27 embedded Kubernetes icons. |
| [`docs/architecture/section9-architecture.drawio`](docs/architecture/section9-architecture.drawio) | **Editable Draw.io Architecture (2 Tabs)** — Software Factory SDLC & Technical Principle (Kubernetes Namespaces, Pods, Jobs, NetworkPolicies, GPU Node). |
| [`scripts/`](scripts/) | Diagram/deck/portrait generators (`build_excalidraw_diagrams.py`, `build_architecture_diagrams.py`, `build_pptx.py`, `build_agent_portraits.py`) and GitOps sync (`sync_to_jo3.py`). |

---

## Local Preview

```bash
python -m http.server 8080 --directory site
```

- `http://localhost:8080/` — Software Factory (Multilingual EN/FR)
- `http://localhost:8080/fr.html` — French Version
- `http://localhost:8080/cyberpunk.html` — Fun Mode · 3D Cyberpunk
- `http://localhost:8080/status.html` — Live Status Page

---

## License

MIT — Built for resilient, governed, and sovereign agentic engineering.
