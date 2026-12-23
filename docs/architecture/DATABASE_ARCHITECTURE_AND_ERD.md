# Section 9 (`Mnemosyne`) — Architecture & Diagrammes de Bases de Données (4-DB Robuste & Évolutive)

> **Date :** 23/12/2026  
> **Objectif :** Garantir une architecture multi-bases **évolutive**, **sans dérive (zero split-brain)**, **zéro-downtime lors des migrations de modèles d'embedding**, et **reconstructible à 100 %** en cas d'incident.  
> **Schéma Excalidraw interactif :** [`section9-database-erd.excalidraw`](section9-database-erd.excalidraw)  
> **Spécification RAG & Mémoire associée :** [`RAG_AND_MEMORY_SPEC.md`](RAG_AND_MEMORY_SPEC.md)

---

## 1. Principe Fondateur : PostgreSQL = System of Record + Transactional Outbox

Dans une architecture **4-bases** (`PostgreSQL` + `Qdrant` + `Knowledge Graph` + `Redis`), le risque majeur en production est la **dérive entre moteurs** (un fait mis à jour en SQL mais obsolète dans Qdrant ou le Graphe, ou un cache Redis servant une donnée révoquée).

**Architecture recommandée : Single Source of Truth + Transactional Outbox Pattern**

```mermaid
flowchart LR
    API["Mnemosyne API<br/>(ACL/RBAC Guard)"] -->|"1. ACID TX (Data + Outbox + Audit)"| PG[("PostgreSQL 18.7<br/>System of Record<br/>RLS + Partitioning")]
    PG -->|"2. Poll / LISTEN-NOTIFY<br/>(Idempotency Key)"| WORKER["Outbox Projector Worker<br/>(Retry + DLQ)"]
    WORKER -->|"3a. Upsert Dense+Sparse<br/>via Collection Alias"| QD[("Qdrant<br/>mnemosyne_live -> v2")]
    WORKER -->|"3b. Bi-Temporal Upsert<br/>(Non-destructive)"| GR[("Knowledge Graph<br/>Nodes & Valid Edges")]
    WORKER -->|"3c. PUBLISH s9:acl:invalidate<br/>& Evict Stale Keys"| RD[("Redis<br/>Working Memory & Cache")]
    PG -.->|"DR / Re-index<br/>100% Rebuild"| QD
    PG -.->|"DR / Replay<br/>100% Rebuild"| GR
```

### Pourquoi cette structure est parfaitement robuste et évolutive
1. **Zéro Split-Brain :** Toute mutation métier (épisode, fait atomique, ADR, règle ACL, topologie) s'écrit en **une seule transaction ACID** dans PostgreSQL + une ligne dans `memory_outbox`.
2. **Projection asynchrone & idempotente :** Le *Outbox Projector Worker* propage les changements vers **Qdrant**, **Knowledge Graph** et **Redis** avec `idempotency_key`, backoff exponentiel et *Dead Letter Queue* (`outbox_status = 'dead'`).
3. **Reconstruction 100 % déterministe (DR) :** Qdrant, le Graphe et Redis sont des **vues projetées**. Si Qdrant doit changer de modèle d'embedding (`BGE-M3` → futur modèle) ou si un volume est perdu, un simple replay depuis PostgreSQL reconstruit l'ensemble sans perte de données.
4. **Zero-Downtime Embedding Upgrade :** Qdrant est toujours interrogé via un **Alias** (`mnemosyne_live` → `mnemosyne_knowledge_v2`). Lors d'un changement de modèle d'embedding, on indexe `mnemosyne_knowledge_v3` en parallèle, on valide le benchmark RAGAS, puis on bascule l'alias atomiquement en 0 ms.

---

## 2. Diagramme Entité-Relation (ERD) — PostgreSQL 18.7

```mermaid
erDiagram
    TENANTS ||--o{ MISSION_CONTRACTS : "owns"
    TENANTS ||--o{ MEMORY_EPISODES : "scopes"
    TENANTS ||--o{ MEMORY_FACTS : "scopes"
    TENANTS ||--o{ MEMORY_DECISIONS : "scopes"
    MISSION_CONTRACTS ||--o{ MEMORY_EPISODES : "produces"
    MEMORY_EPISODES ||--o{ MEMORY_FACTS : "extracts"
    MEMORY_FACTS ||--o| MEMORY_FACTS : "superseded_by"
    MEMORY_DECISIONS ||--o| MEMORY_DECISIONS : "superseded_by"
    MEMORY_EPISODES ||--o{ MEMORY_OUTBOX : "emits"
    MEMORY_FACTS ||--o{ MEMORY_OUTBOX : "emits"
    MEMORY_DECISIONS ||--o{ MEMORY_OUTBOX : "emits"

    TENANTS {
        text tenant_id PK
        text display_name
        jsonb default_policies
        timestamptz created_at
    }

    MISSION_CONTRACTS {
        text mission_id PK
        text tenant_id FK
        text agent_id
        text competency
        text sensitivity
        text[] acl_roles
        numeric budget_cap_eur
        jsonb skills_manifest
        text status
        timestamptz created_at
        timestamptz closed_at
    }

    MEMORY_EPISODES {
        uuid episode_id PK
        text tenant_id FK
        text mission_id FK
        text agent_id
        text sensitivity
        text[] acl_roles
        text outcome
        text summary
        text tool_trace_ref
        numeric cost_eur
        int schema_version
        jsonb metadata
        timestamptz created_at PK
    }

    MEMORY_FACTS {
        uuid fact_id PK
        text tenant_id FK
        uuid source_episode FK
        text subject_entity
        text predicate
        text object_value
        real confidence
        text sensitivity
        text[] acl_roles
        timestamptz valid_from
        timestamptz valid_to
        timestamptz recorded_at
        timestamptz invalidated_at
        uuid superseded_by FK
        int version
        jsonb metadata
    }

    MEMORY_DECISIONS {
        text adr_id PK
        text tenant_id FK
        text title
        text status
        text context
        text decision
        text consequences
        text sensitivity
        text[] acl_roles
        text decided_by
        text superseded_by FK
        int version
        timestamptz decided_at
    }

    MEMORY_OUTBOX {
        bigint outbox_id PK
        text aggregate_type
        text aggregate_id
        text event_type
        text idempotency_key UK
        jsonb payload
        text status
        int retry_count
        timestamptz next_retry_at
        timestamptz created_at
        timestamptz processed_at
    }

    MEMORY_AUDIT_LOG {
        bigint audit_id PK
        text tenant_id
        text mission_id
        text agent_id
        text action
        text memory_tier
        text acl_scope
        int hits_returned
        int latency_ms
        timestamptz created_at PK
    }
```

---

## 3. Mécanismes de Robustesse & Évolutivité par Moteur

### 3.1 PostgreSQL 18.7 — Partitionnement, RLS & Extensibilité
- **Partitionnement mensuel déclaratif :** `memory_episodes` et `memory_audit_log` sont partitionnées par `RANGE (created_at)` (1 partition/mois). Les anciennes partitions peuvent être archivées en Parquet vers S3/OpenObserve sans `VACUUM` coûteux.
- **Row-Level Security (RLS) natif :**
  ```sql
  ALTER TABLE memory_facts ENABLE ROW LEVEL SECURITY;
  CREATE POLICY s9_facts_acl_isolation ON memory_facts
    USING (
      tenant_id = current_setting('s9.tenant_id', true)
      AND acl_roles && string_to_array(current_setting('s9.acl_roles', true), ',')
    );
  ```
  Même en cas de bug dans une requête SQL applicative, PostgreSQL empêche physiquement toute lecture hors périmètre ACL.
- **Évolutivité sans friction (`schema_version` + `metadata JSONB` + `version`) :**
  - Chaque entité porte `schema_version` + `metadata JSONB` (indexé GIN) pour accueillir de nouveaux domaines métiers (*Placement Financier*, *Marketing*, *Formation*…) sans altérer le schéma cœur.
  - Verrouillage optimiste (`version INT`) pour éviter les écrasements concurrents entre agents parallèles.
- **Haute Disponibilité & PITR :** Déployé via CloudNativePG (`jo3`) avec sauvegardes continues WAL (Point-In-Time Recovery).

### 3.2 Qdrant — Sharding, Alias Zero-Downtime & Pré-Filtrage
- **Alias de collection :** `mnemosyne_live` → `mnemosyne_knowledge_v2` (basculable à chaud vers `v3` lors d'un changement de modèle d'embedding).
- **Multi-tenancy natif :** `shard_key = tenant_id` pour isoler les tenants et limiter la recherche aux shards pertinents.
- **Payload indexes obligatoires :** `tenant_id` (`keyword`), `memory_tier` (`keyword`), `acl_roles` (`keyword`), `is_active` (`bool`), `valid_from` (`datetime`), `valid_to` (`datetime`).
- **Snapshots automatiques :** Snapshots Qdrant quotidiens + capacité de **rebuild intégral** depuis `PostgreSQL` via le worker Outbox.

### 3.3 Knowledge Graph — Bi-Temporel & Idempotence
- **Clé composite idempotente :** `(tenant_id, source_node_id, relation, target_node_id, valid_from)` + `source_hash` (évite tout doublon lors des synchronisations périodiques `Kusanagi`).
- **Invalidation non-destructive :** Une relation obsolète reçoit `valid_to = now()` et `invalidated_at = now()`, permettant les audits *point-in-time* (`?as_of=...`).
- **Double alimentation contrôlée :** Topologie K8s (`Kusanagi`) + Faits/ADRs (`Outbox PostgreSQL`).

### 3.4 Redis — Partitionnement ACL & Invalidation Temps Réel
- **Isolation stricte des clés :** `s9:rag:cache:{tenant_id}:{acl_hash}:{query_hash}` — impossible qu'un agent `standard` lise une entrée mise en cache par un agent `confidential`.
- **Invalidation réactive :** À chaque écriture d'invalidation ou changement ACL dans PostgreSQL, le worker Outbox publie sur le canal `s9:acl:invalidate` pour purger immédiatement les clés concernées.
- **Séparation logique :** DB/prefix distinct pour `Working Memory` (TTL = durée du Job), `Locks` (Redlock / TTL 300s) et `Rate-Limiting FinOps` (TTL 60s).

---

## 4. Plan de Tests Robustesse & Reprise sur Incident (DR)

| ID | Scénario | Procédure | Critère Go / No-Go |
|---|---|---|---|
| **T-DB-01** | **Atomicité Transactional Outbox** | Couper Qdrant pendant 60s, écrire 10 faits dans Mnemosyne, redémarrer Qdrant | Écriture PG OK (`200`), worker Outbox rattrape automatiquement les 10 projections dans Qdrant avec `0` perte et `0` doublon |
| **T-DB-02** | **PostgreSQL RLS Enforcement** | Exécuter un `SELECT * FROM memory_facts` brut sans clause `WHERE` avec `SET LOCAL s9.acl_roles = 'standard'` | `0` ligne `confidential` ou `sensitive` visible au niveau moteur SQL |
| **T-DB-03** | **Zero-Downtime Alias Swap Qdrant** | Indexer `mnemosyne_knowledge_v3` en parallèle, basculer l'alias `mnemosyne_live` sous charge (20 req/s) | `0` erreur HTTP pendant la bascule, latence stable `< 180 ms` |
| **T-DB-04** | **DR Rebuild Complet** | Supprimer la collection Qdrant et le Graphe en pré-prod, lancer le replay Outbox depuis PostgreSQL | Reconstruction 100 % identique des vecteurs et arêtes bi-temporelles |
| **T-DB-05** | **Invalidation Cache Redis ACL** | Mettre en cache une requête RAG, invalider le fait source dans PG, relancer la requête | Cache purgé via `s9:acl:invalidate` en `< 500 ms`, nouvelle version retournée |
