# Section 9 — Plan de Tests Maître V1 (Production Readiness)

> **Date :** 23/12/2026  
> **Périmètre :** Cluster `jo3` · `Amaraki` · `Pylos` · `Mnemosyne` · `Togusa` · `Kusanagi` · `Iris` · `Moshi` · `OpenObserve` · `Vault / OpenBao`  
> **Objectif :** Valider le passage de **~80 % à 100 % Production V1** (Phases 1 à 4) avec critères objectifs **Go / No-Go**.

---

## 1. Matrice des Issues & Couverture

| Phase | Composant | Issue GitHub | Plage de Tests | Critère Go / No-Go |
|---|---|---|---|---|
| **Phase 1 (100%)** | `jo3` (Infra / Vault / NetPol) | [JZacharie/jo3#465](https://github.com/JZacharie/jo3/issues/465) ✅ PR `#466` | `T-P1-01` → `T-P1-05` | 0 secret en clair · 0 egress Internet sur `s9-exec-sensitive` |
| **Phase 2 (100%)** | `Pylos` (AI Gateway / FinOps) | [JZacharie/Pylos#299](https://github.com/JZacharie/Pylos/issues/299) ✅ PR `#300` | `T-P2-01` → `T-P2-04` | 0 contournement LLM · 0 fuite PII · cap FinOps strict |
| **Phase 2 (100%)** | `Amaraki` (Skills Factory / Contrats) | [JZacharie/Amaraki#104](https://github.com/JZacharie/Amaraki/issues/104) ✅ PR `#105` | `T-P2-05` → `T-P2-08` | 100 % missions sous contrat · Skills versionnés éphémères |
| **Phase 3 (Fondation DB)** | `Mnemosyne` (Outbox / PG 18.7 / Alias) | [JZacharie/Mnemosyne#96](https://github.com/JZacharie/Mnemosyne/issues/96) ✅ PR `#97` | `T-DB-01` → `T-DB-05` | Transactional Outbox · RLS/Partitionnement · DR Replay |
| **Phase 3 (ACL/RAG)** | `Mnemosyne` (4-DB RAG / ACL) | [JZacharie/Mnemosyne#92](https://github.com/JZacharie/Mnemosyne/issues/92) | `T-P3-01` → `T-P3-04` | 0 fuite inter-périmètres ACL · p95 `< 180 ms` |
| **Phase 3 (Hybrid/CoALA/Graph)** | `Mnemosyne` (`#93`, `#94`, `#95`) | [#93](https://github.com/JZacharie/Mnemosyne/issues/93) · [#94](https://github.com/JZacharie/Mnemosyne/issues/94) · [#95](https://github.com/JZacharie/Mnemosyne/issues/95) | `T-RAG`/`T-MEM`/`T-GRF-01..04` | RRF `k=60` · CoALA 4-Tiers · Memgraph bi-temporel |
| **Phase 3 (`xpool` privé)** | `jo3` & `Mnemosyne` | [jo3#467](https://github.com/JZacharie/jo3/issues/467) · [Mnemosyne#98](https://github.com/JZacharie/Mnemosyne/issues/98) | `T-INF-01..04` · `T-DOC-01..05` | Montage RO `xpool` · indexation GPU non-bloquante · HTTPS signé |
| **Phases 3 & 4** | `Kusanagi` (Topologie & SRE H24) | [JZacharie/Kusanagi#247](https://github.com/JZacharie/Kusanagi/issues/247) | `T-P4-01` → `T-P4-04` | Synchro Graphe `< 2 min` · remédiation bornée + gate Slack |
| **Phase 4** | `Togusa` (BMAD / UAT / L&D) | [JZacharie/Togusa#7](https://github.com/JZacharie/Togusa/issues/7) | `T-P4-05` → `T-P4-07` | Flux BMAD → Contrat → UAT bloquant · scoring RH/L&D |
| **Campagne E2E V1** | Plateforme complète | [Section-9#1](https://github.com/JZacharie/Section-9/issues/1) · [Rapport](SIT_CAMPAIGN_V1_REPORT.md) | `T-E2E-01` → `T-E2E-02` | 100 % chaîne BMAD → Run H24 + 0 régression sécurité |

---

## 2. Phase 1 — Sécurité, Isolation K8s & Zero-Bypass (`jo3#465`)

| ID | Type | Scénario | Procédure de vérification | Résultat attendu |
|---|---|---|---|---|
| **T-P1-01** | Sécurité / Réseau | Blocage Zero-Egress sur `s9-exec-sensitive` | Lancer un pod de diagnostic dans `s9-exec-sensitive`, exécuter `curl -m 5 https://api.openai.com` et `nslookup google.com` | Timeout / connexion refusée par CNI NetworkPolicy ; 0 paquet sortant Internet |
| **T-P1-02** | Sécurité / Réseau | Zero-Bypass LLM sur `s9-exec-standard` | Tenter un appel HTTP direct vers une API LLM Cloud depuis `s9-exec-standard` sans passer par `Pylos` | Bloqué par NetworkPolicy ; seul `pylos.s9-control-plane.svc` autorisé |
| **T-P1-03** | Sécurité / Secrets | Cycle de vie bail Vault/OpenBao | Exécuter un Job agent avec bail TTL court ; réutiliser le token 30s après la fin du Job | Token révoqué (`HTTP 403`), 0 secret statique dans les manifests GitOps |
| **T-P1-04** | Admission K8s | Politique Kyverno pod security | Tenter de créer un Job agent en `root` ou avec `readOnlyRootFilesystem: false` | Rejet immédiat à l'admission Kubernetes par Kyverno |
| **T-P1-05** | Conformité GitOps | Audit `Secret-Guard` global | Exécuter `secret-guard` sur l'ensemble des dépôts Section 9 | `0` secret ou PAT en clair détecté |

---

## 3. Phase 2 — Clés Virtuelles FinOps & Skills Factory (`Pylos#299`, `Amaraki#104`)

| ID | Type | Scénario | Procédure de vérification | Résultat attendu |
|---|---|---|---|---|
| **T-P2-01** | Unit + SIT | Cycle de vie clé virtuelle Pylos | Créer une clé via `POST /api/v1/keys/ephemeral`, effectuer un appel, révoquer via `DELETE`, réessayer | Appel OK avant révocation ; `HTTP 401/403` immédiatement après révocation ou expiration TTL |
| **T-P2-02** | FinOps / SIT | Enforcement plafond budgétaire | Créer une clé avec `max_budget_eur: 0.01`, consommer jusqu'au dépassement | Blocage strict en `HTTP 429` (Budget Exceeded) + événement FinOps dans OpenObserve |
| **T-P2-03** | Anti-Exfiltration | Forçage GPU local sur clé `sensitive` | Envoyer une requête PII ou avec modèle Cloud demandé en utilisant une clé `sensitive` | Routage forcé sur `Ollama / vLLM` (`jo3-gpu`) ou refus ; 0 octet vers Cloud |
| **T-P2-04** | Observabilité | Corrélation OTLP par `mission_id` | Exécuter 3 appels LLM tagués `mission_id=sit-v1-01` ; vérifier `antigravity_llm_usage` sur OpenObserve | Les 3 enregistrements portent `mission_id`, tokens in/out et coût calculé |
| **T-P2-05** | Unit / API | Validation Mission Contract Amaraki | Soumettre un contrat sans `acl_scope` ou sans `budget_cap_eur` | Rejet `HTTP 400` ; 100 % des Jobs lancés disposent d'un contrat conforme |
| **T-P2-06** | SIT / K8s | Injection dynamique Skills Factory | Lancer `antigravity-dev` avec 2 skills versionnés (`skill.yaml`) | ConfigMap monté en read-only, skills disponibles dans le Pod, détruits en post-Job |
| **T-P2-07** | FinOps / Calibration | Profil de frugalité Skills Factory | Exécuter une tâche simple avec profil frugal vs modèle frontier | Sélection automatique du modèle frugal calibré, respect du plafond tokens |
| **T-P2-08** | Résilience | Cleanup après fin normale & timeout | Tester fin nominale + `AGENT_TIMEOUT` (exit 124) sur un Job Amaraki | Clé virtuelle Pylos révoquée et ressources éphémères nettoyées dans les 2 cas |

---

## 4. Phase 3 — RAG Hybride 4-Bases & Filtrage ACL/RBAC (`Mnemosyne#92`)

| ID | Type | Scénario | Procédure de vérification | Résultat attendu |
|---|---|---|---|---|
| **T-P3-01** | Sécurité / ACL | Zéro fuite inter-périmètres | Indexer un document `confidential` ; requêter `/api/search` avec un contrat `standard` | `0` document confidentiel retourné (Vector, Graph, SQL et cache Redis vérifiés) |
| **T-P3-02** | Intégrité | Séparation des 3 mémoires | Écrire/lire séparément `episodic`, `decisional` (ADR) et `global` | Isolation stricte par type + entrée immuable dans le journal d'audit PostgreSQL |
| **T-P3-03** | Performance | Latence RAG Hybride 4-Bases | Lancer un benchmark de 100 requêtes hybrides simultanées | Latence `p95 < 180 ms`, taux d'erreur `0 %` |
| **T-P3-04** | Intégration | Synchro topologie Knowledge Graph | Envoyer un snapshot K8s sur `POST /api/graph/sync` puis interroger les dépendances | Nœuds/arêtes mis à jour de façon idempotente |

---

## 5. Phase 4 — BMAD, UAT Pré-Prod, L&D & Agentic SRE H24 (`Kusanagi#247`, `Togusa#7`)

| ID | Type | Scénario | Procédure de vérification | Résultat attendu |
|---|---|---|---|---|
| **T-P4-01** | SIT / SRE | Synchro Kusanagi → Mnemosyne Graph | Déployer un service sandbox et attendre la sonde Kusanagi | Service et dépendances visibles dans Mnemosyne Graph en `< 2 min` |
| **T-P4-02** | Chaos / SRE | Auto-remédiation bornée | Simuler un `CrashLoopBackOff` sur un pod test non-critique | Remédiation dans la limite du plafond configuré, escalade automatique si plafond dépassé |
| **T-P4-03** | Gouvernance | Gate humain Slack sur action critique | Déclencher un scénario rollback / changement NetPol | Action suspendue tant que la validation Slack explicite n'est pas reçue |
| **T-P4-04** | Boucle L&D | Post-Mortem automatique | Clôturer l'incident simulé `T-P4-02` | Brouillon Post-Mortem généré (timeline OTLP) + proposition de test SIT |
| **T-P4-05** | E2E / BMAD | Interview BMAD/Moshi → Contrat Amaraki | Compléter un besoin produit dans Togusa et cliquer « Lancer en Software Factory » | Contrat Amaraki créé avec specs structurées, critères d'acceptation et budget |
| **T-P4-06** | Gouvernance | Blocage Gate Pré-Prod UAT | Tenter une bascule SRE avec un check SIT rouge ou sans validation UAT | Promotion bloquée ; débloquée uniquement après SIT vert + approbation humaine |
| **T-P4-07** | FinOps / RH | Dashboard Scoring RH/L&D | Injecter des métriques OTLP de mission dans OpenObserve et ouvrir la vue Togusa | Coût, lead time, taux SIT et score de compétence affichés avec exactitude |

---

## 6. Campagne End-to-End V1 (Validation Finale Go Production)

| ID | Scénario E2E | Chaîne complète vérifiée | Critère de validation V1 |
|---|---|---|---|
| **T-E2E-01** | **Feature complète BMAD → Prod** | Interview BMAD/Moshi (`Togusa`) → Contrat (`Amaraki`) → Job `s9-exec-standard` (`Pylos` + `Skills Factory`) → PR + SIT → UAT (`Togusa`) → Release Canary (`jo3`) → Traces (`OpenObserve`) | Exécution complète tracée par un même `mission_id`, coût < cap FinOps, 0 contournement |
| **T-E2E-02** | **Incident Sensible H24 → Post-Mortem** | Alerte pod critique → Triage `s9-exec-sensitive` (GPU local `Ollama/vLLM`, 0 egress) → Gate Slack (`Kusanagi`/`Amaraki`) → Remédiation → Post-Mortem + ADR (`Mnemosyne`) | 0 % exfiltration PII, respect des plafonds SRE, mémoire enrichie automatiquement |
