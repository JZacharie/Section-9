# Section 9 (Cluster `jo3`) — Plan d'Action V1 Production Readiness

> **Date de référence :** 23/12/2026  
> **Avancement global :** **~80 % opérationnel** (Phases 1 à 4 en cours de clôture)  
> **Site public :** https://jzacharie.github.io/Section-9/  
> **EPIC Maître de suivi :** [JZacharie/Section-9#1](https://github.com/JZacharie/Section-9/issues/1)  
> **Plan de Tests Maître V1 :** [`docs/TEST_PLAN_V1.md`](TEST_PLAN_V1.md)

---

## 1. Acquis livrés (Novembre → 23 Décembre 2026)

- **Sécurité & Cluster `jo3` (Phase 1 à 90 %) :** `readOnlyRootFilesystem` + `drop ALL` caps sur tous les Jobs agents (`Amaraki #90`), NetworkPolicies Zero-Trust, PostgreSQL 18.7, Traefik 43.3, ArgoCD 3.6, `llama3.1:8b` (`ctx16384`) local souverain dans Ollama & Pylos, Secret-Guard généralisé.
- **Talent Broker & FinOps (Phase 2 à 70 %) :** Catalogue de modèles, API de pré-calcul des coûts, métriques FinOps & sélecteur UI (`Amaraki #92-93`), constructeur de contexte graphe de code & carte live (`#87-89`), nouveaux spécialistes (`agent-ishikawa`, Proxmox updater, Kusanagi tech-scout).
- **Mémoire & RAG (Phase 3 à 55 %) :** 4 moteurs actifs (Qdrant, Knowledge Graph, PG 18.7, Redis), `/api/search` configurable & benchmark (`Mnemosyne #73, #76`), compaction et isolation `amaraki-agent-memory`.
- **BMAD, Observabilité & SRE H24 (Phase 4 à 65 %) :** Workflow d'interview **BMAD + Moshi** & rapports exécutifs dans `Togusa` (23/12), dépôt dédié `JZacharie/Moshi`, tracing OTLP multi-étapes, OpenObserve RUM, dashboard FinOps / CO2, `Kusanagi #230-233`, `Iris` ARC runners.

---

## 2. Feuille de Route Active (80 % → 100 % Production V1)

| Phase | Composant | Issue GitHub | Plan de Tests | Critère de sortie (Go / No-Go) |
|---|---|---|---|---|
| **Phase 1 (90% → 100%)** | `jo3` | [JZacharie/jo3#465](https://github.com/JZacharie/jo3/issues/465) | `T-P1-01` → `T-P1-05` | 0 secret en clair · 0 egress Internet sur `s9-exec-sensitive` · Kyverno actif |
| **Phase 2 (70% → 100%)** | `Pylos` | [JZacharie/Pylos#299](https://github.com/JZacharie/Pylos/issues/299) | `T-P2-01` → `T-P2-04` | Clés virtuelles éphémères par mission · Zero-Bypass · cap FinOps strict |
| **Phase 2 (70% → 100%)** | `Amaraki` | [JZacharie/Amaraki#104](https://github.com/JZacharie/Amaraki/issues/104) | `T-P2-05` → `T-P2-08` | 100 % missions sous contrat · Skills Factory versionné & injecté |
| **Phase 3 (55% → 100%)** | `Mnemosyne` | [JZacharie/Mnemosyne#92](https://github.com/JZacharie/Mnemosyne/issues/92) | `T-P3-01` → `T-P3-04` | 0 fuite inter-périmètres ACL/RBAC · 3 mémoires séparées · p95 `< 180 ms` |
| **Phases 3 & 4** | `Kusanagi` | [JZacharie/Kusanagi#247](https://github.com/JZacharie/Kusanagi/issues/247) | `T-P4-01` → `T-P4-04` | Synchro Graphe `< 2 min` · remédiation bornée + gate Slack · Post-Mortem auto |
| **Phase 4 (65% → 100%)** | `Togusa` | [JZacharie/Togusa#7](https://github.com/JZacharie/Togusa/issues/7) | `T-P4-05` → `T-P4-07` | Flux BMAD → Contrat → Gate UAT bloquant · Dashboard Scoring RH/L&D |
| **Validation V1** | `Section-9` | [JZacharie/Section-9#1](https://github.com/JZacharie/Section-9/issues/1) | `T-E2E-01` → `T-E2E-02` | Campagne E2E complète verte (Feature BMAD→Prod & Incident Sensible H24) |

---

## 3. Planification & Estimation FinOps (Coût de Dev en Tokens)

> **Hypothèses FinOps (23/12/2026) :** Mode **Hybride Pylos** (~20–25 % Cloud Frontier avec cache-read ~75 % + ~75–80 % GPU local souverain `jo3-gpu` à 0 € d'API) comparé au **100 % Cloud Frontier** (~4,20 € / 1M tokens effectifs). Marge de sécurité `budget_cap_eur` ≈ ×1,7.

| Vague & Fenêtre | Issue | Complexité | Effort (j/h IA) | Tokens estimés | Coût Hybride Pylos | Coût 100 % Cloud | Plafond `budget_cap_eur` |
|---|---|---|---:|---:|---:|---:|---:|
| **Vague A · S1–S2** | [jo3#465](https://github.com/JZacharie/jo3/issues/465) — *Namespaces, NetPol Zero-Egress, Vault, Kyverno* | M | 1,5 j | 2,5 M | **1,20 €** | 10,50 € | 2,50 € |
| **Vague A · S1–S2** | [Pylos#299](https://github.com/JZacharie/Pylos/issues/299) — *Clés éphémères, Budget Cap, Zero-Bypass* | M+ | 2,0 j | 4,5 M | **4,50 €** | 18,90 € | 8,00 € |
| **Vague A · S2** | [Amaraki#104](https://github.com/JZacharie/Amaraki/issues/104) — *Skills Factory, Mission Contracts, Jobs* | L | 3,0 j | 6,5 M | **6,80 €** | 27,30 € | 12,00 € |
| **Vague B · S2–S3** | [Mnemosyne#96](https://github.com/JZacharie/Mnemosyne/issues/96) — *Transactional Outbox, PG 18.7 RLS, Alias, DR* | L | 3,0 j | 7,0 M | **7,20 €** | 29,40 € | 12,00 € |
| **Vague B · S3** | [Mnemosyne#92](https://github.com/JZacharie/Mnemosyne/issues/92) — *Middleware ACL/RBAC amont 4 moteurs* | M | 2,0 j | 4,0 M | **3,60 €** | 16,80 € | 6,00 € |
| **Vague B · S3–S4** | [Mnemosyne#93](https://github.com/JZacharie/Mnemosyne/issues/93) — *Hybrid Qdrant BM25, RRF k=60, Reranker, RAGAS* | M+ | 2,5 j | 5,5 M | **5,50 €** | 23,10 € | 9,00 € |
| **Vague B · S3–S4** | [Mnemosyne#94](https://github.com/JZacharie/Mnemosyne/issues/94) — *CoALA 4-Tier (PG + Redis + Mem0 facts)* | M+ | 2,5 j | 5,0 M | **5,00 €** | 21,00 € | 8,00 € |
| **Vague B · S4** | [Mnemosyne#95](https://github.com/JZacharie/Mnemosyne/issues/95) — *Bi-Temporal Memgraph + LightRAG dual-level* | M+ | 2,5 j | 5,5 M | **5,50 €** | 23,10 € | 9,00 € |
| **Vague C · S4–S5** | [Kusanagi#247](https://github.com/JZacharie/Kusanagi/issues/247) — *Sync Graphe + SRE H24 borné + Slack + PM* | M+ | 2,5 j | 5,0 M | **4,20 €** | 21,00 € | 7,00 € |
| **Vague C · S4–S5** | [Togusa#7](https://github.com/JZacharie/Togusa/issues/7) — *BMAD→Amaraki + Gate UAT + Scoring L&D* | M+ | 2,5 j | 5,5 M | **5,80 €** | 23,10 € | 9,00 € |
| **Vague D · S5** | [Section-9#1](https://github.com/JZacharie/Section-9/issues/1) — *Campagne E2E (`T-E2E-01..02`) & Go Prod* | S/M | 1,5 j | 2,0 M | **1,80 €** | 8,40 € | 3,50 € |
| **TOTAL V1** | **11 issues (80 % → 100 % Production)** | — | **25,5 j/h** | **53,0 M tokens** | **~51,10 €** *(+ ~8 € élec. GPU)* | **~222,60 €** | **86,00 €** *(−77 % via Pylos)* |

### Calendrier Macro (5 Semaines en Parallélisation Agents)
1. **Semaine 1 :** `jo3#465` + `Pylos#299` en parallèle + démarrage `Mnemosyne#96`.
2. **Semaine 2 :** `Amaraki#104` + fin `Mnemosyne#96` → **Go Gate Phase 1 & Fondation DB**.
3. **Semaine 3 :** `Mnemosyne#92` (ACL) + démarrage parallèle de `#93` (Hybrid Qdrant/Rerank) et `#94` (CoALA 4-Tiers).
4. **Semaine 4 :** `Mnemosyne#95` (Memgraph Bi-Temporel) + démarrage `Togusa#7` et `Kusanagi#247`.
5. **Semaine 5 :** Fin `Kusanagi#247` & `Togusa#7` + campagne E2E (`T-E2E-01` / `T-E2E-02`) → clôture [Section-9#1](https://github.com/JZacharie/Section-9/issues/1).
