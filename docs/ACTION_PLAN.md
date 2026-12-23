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

## 3. Ordre d'Exécution Recommandé

1. **Vague A (Sécurité & Contrats) :** clôturer `jo3#465` + `Pylos#299` + `Amaraki#104` (valider `T-P1-*` et `T-P2-*`).
2. **Vague B (Connaissance & Topologie) :** clôturer `Mnemosyne#92` + volet topologie de `Kusanagi#247` (valider `T-P3-*` et `T-P4-01`).
3. **Vague C (Boucle BMAD → UAT → SRE H24) :** clôturer `Togusa#7` + volet SRE/Post-Mortem de `Kusanagi#247` (valider `T-P4-02` → `T-P4-07`).
4. **Vague D (Go Production V1) :** exécuter la campagne E2E (`T-E2E-01` et `T-E2E-02`) et clôturer [Section-9#1](https://github.com/JZacharie/Section-9/issues/1).
