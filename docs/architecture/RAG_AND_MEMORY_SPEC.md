# Section 9 (`Mnemosyne`) — Architecture RAG Hybride & Schémas de Mémoire Agentique

> **Date :** 23/12/2026  
> **État de l'art analysé (2025–2026) :** Hybrid RAG (`Qdrant` Dense + Sparse BM25, `RRF k=60`, `Cross-Encoder Reranking`, `LightRAG` dual-level, DB-level ACL/RBAC) & Architecture Cognitive de Mémoire Agentique (**CoALA** + **Mem0** atomic facts + **Zep / Graphiti** bi-temporal graph + **Letta / MemGPT** working memory paging).  
> **Schéma Excalidraw éditable :** [`section9-rag-memory.excalidraw`](section9-rag-memory.excalidraw)

---

## 1. Synthèse de l'État de l'Art & Choix Section 9

| Dimension | Best Practice Industrie (2025–2026) | Implémentation cible Section 9 (`Mnemosyne`) |
|---|---|---|
| **Retrieval Hybride** | Dense (`BGE-M3`) + Sparse lexical (`BM25`) natifs dans un même moteur + **RRF (`k=60`)** | **Qdrant** (named vectors `dense` + `sparse` dans la même collection, zéro désynchronisation) |
| **Précision / Reranking** | Top-$K=50$ → **Cross-Encoder** (`bge-reranker-v2-m3`) → Top-$N=5..8$ avec citations | Cross-Encoder hébergé sur **GPU local souverain** (`jo3-gpu`) via `Pylos` (0 % exfiltration) |
| **Graphe de Connaissances** | **LightRAG** (dual-level : entités locales + thèmes globaux) + **Zep / Graphiti** (bi-temporel) | Knowledge Graph avec **invalidation non-destructive** (`valid_from`, `valid_to`, `invalidated_at`) |
| **Sécurité ACL/RBAC** | **Pré-filtrage strict au niveau base de données** (jamais en post-filtrage applicatif) | Filtre `must` Qdrant + Row-Level Security / predicates SQL & Graph basés sur le `Mission Contract` |
| **Taxonomie Mémoire** | **CoALA 4-Tiers** : Working (RAM) / Episodic / Semantic-Decisional / Procedural | **Redis** (Working) · **PG 18.7 + Qdrant** (Episodic) · **Graph + PG ADRs** (Semantic) · **Skills Factory GitOps** (Procedural) |
| **Anti-Context-Stuffing** | Extraction de **faits atomiques** (pattern **Mem0**) plutôt que stockage de transcripts bruts | Pipeline d'extraction + déduplication + compaction (`amaraki-agent-memory` + Mnemosyne) |
| **Évaluation Continue** | **RAG Triad (RAGAS)** : *Context Relevance*, *Groundedness*, *Answer Relevance* | Évaluation CI/nightly envoyée dans **OpenObserve** (`ai_code_metrics` / `antigravity_events`) |

---

## 2. Pipeline RAG Hybride (Ingestion Offline vs Serving Online)

```text
[ OFFLINE INGESTION PLANE ]
Docs / ADRs / Runbooks / Post-Mortems / K8s Topology (Kusanagi)
   ├──> Semantic Chunking + Contextual Headers (doc title, section, ADR id)
   ├──> Atomic Fact & Entity-Relation Extraction (Mem0 + LightRAG dual-level)
   ├──> Mandatory ACL/RBAC Tagging (tenant_id, sensitivity, acl_roles[], memory_tier)
   └──> Parallel Indexing:
          • Qdrant (named dense BGE-M3 + native sparse BM25 + payload indexes)
          • Knowledge Graph (Bi-Temporal nodes & edges: valid_from / valid_to)
          • PostgreSQL 18.7 (Source of truth, ADRs, audit log)

[ ONLINE SERVING PLANE (p95 < 180 ms) ]
Agent Query + Amaraki Mission Contract (mission_id, acl_scope, sensitivity)
   ├──> 1. Mandatory ACL/RBAC Guard (resolves allowed scopes BEFORE any DB call)
   ├──> 2. Working Memory Check (Redis ACL-scoped session cache)
   ├──> 3. Parallel Pre-Filtered Retrieval:
   │       • Qdrant Dense ANN (Top-50) + Sparse BM25 (Top-50) [filtered by ACL payload]
   │       • Knowledge Graph Dual-Level (Entity 1-2 hops + Thematic summary) [as_of=now()]
   ├──> 4. Reciprocal Rank Fusion (RRF, k=60)
   ├──> 5. Local Cross-Encoder Reranking (bge-reranker-v2-m3 on jo3-gpu) → Top-N (5..8)
   └──> 6. Compact Context Assembly (citations + memory_tier) + OTLP Trace (OpenObserve)
```

---

## 3. Schémas Concrets de la Mémoire 4-Tiers

### 3.1 PostgreSQL 18.7 — Source de Vérité (Épisodique, Faits Atomiques, Décisionnel & Audit)

```sql
-- Enumérations de gouvernance & taxonomie CoALA
CREATE TYPE memory_tier AS ENUM ('episodic', 'semantic', 'decisional', 'procedural');
CREATE TYPE sensitivity_level AS ENUM ('public', 'standard', 'sensitive', 'confidential');

-- 1. Mémoire Épisodique (missions, incidents, trajectoires d'outils, post-mortems)
CREATE TABLE memory_episodes (
    episode_id       UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    mission_id       TEXT NOT NULL,
    agent_id         TEXT NOT NULL,
    tenant_id        TEXT NOT NULL DEFAULT 'section9',
    sensitivity      sensitivity_level NOT NULL,
    acl_roles        TEXT[] NOT NULL,
    outcome          TEXT NOT NULL CHECK (outcome IN ('success', 'partial', 'failed', 'escalated')),
    summary          TEXT NOT NULL,
    tool_trace_ref   TEXT,          -- Lien vers trace_id OpenObserve
    cost_eur         NUMERIC(10,5) DEFAULT 0,
    created_at       TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX idx_episodes_acl ON memory_episodes USING GIN (acl_roles);
CREATE INDEX idx_episodes_mission ON memory_episodes (mission_id, created_at DESC);

-- 2. Faits Atomiques Sémantiques (Pattern Mem0 + Bi-Temporel Zep/Graphiti)
CREATE TABLE memory_facts (
    fact_id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    subject_entity   TEXT NOT NULL,
    predicate        TEXT NOT NULL,
    object_value     TEXT NOT NULL,
    source_episode   UUID REFERENCES memory_episodes(episode_id),
    confidence       REAL NOT NULL CHECK (confidence BETWEEN 0.0 AND 1.0),
    sensitivity      sensitivity_level NOT NULL,
    acl_roles        TEXT[] NOT NULL,
    valid_from       TIMESTAMPTZ NOT NULL DEFAULT now(),  -- Temps métier (quand le fait devient vrai)
    valid_to         TIMESTAMPTZ,                         -- NULL = toujours vrai aujourd'hui
    recorded_at      TIMESTAMPTZ NOT NULL DEFAULT now(),  -- Temps système (ingestion)
    invalidated_at   TIMESTAMPTZ,                         -- Invalidation non-destructive
    superseded_by    UUID REFERENCES memory_facts(fact_id)
);
CREATE INDEX idx_facts_active ON memory_facts (subject_entity, predicate) WHERE valid_to IS NULL AND invalidated_at IS NULL;
CREATE INDEX idx_facts_acl ON memory_facts USING GIN (acl_roles);

-- 3. Mémoire Décisionnelle (ADRs & Arbitrages Architecture / Business)
CREATE TABLE memory_decisions (
    adr_id           TEXT PRIMARY KEY,                    -- ex: ADR-042
    title            TEXT NOT NULL,
    status           TEXT NOT NULL CHECK (status IN ('proposed', 'accepted', 'deprecated', 'superseded')),
    context          TEXT NOT NULL,
    decision         TEXT NOT NULL,
    consequences     TEXT NOT NULL,
    sensitivity      sensitivity_level NOT NULL DEFAULT 'standard',
    acl_roles        TEXT[] NOT NULL,
    decided_by       TEXT NOT NULL,                       -- Humain / Board
    decided_at       TIMESTAMPTZ NOT NULL DEFAULT now(),
    superseded_by    TEXT REFERENCES memory_decisions(adr_id)
);

-- 4. Piste d'Audit Immuable (Zero-Bypass & Compliance)
CREATE TABLE memory_audit_log (
    audit_id         BIGSERIAL PRIMARY KEY,
    mission_id       TEXT NOT NULL,
    agent_id         TEXT NOT NULL,
    action           TEXT NOT NULL CHECK (action IN ('read', 'write', 'invalidate', 'acl_denied')),
    memory_tier      memory_tier NOT NULL,
    acl_scope        TEXT NOT NULL,
    hits_returned    INT DEFAULT 0,
    latency_ms       INT,
    created_at       TIMESTAMPTZ NOT NULL DEFAULT now()
);
```

### 3.2 Qdrant — Collection Hybride Dense + Sparse (BM25) avec Pré-Filtrage ACL

```json
{
  "collection_name": "mnemosyne_knowledge_v2",
  "vectors": {
    "dense": {
      "size": 1024,
      "distance": "Cosine"
    }
  },
  "sparse_vectors": {
    "bm25": {
      "modifier": "idf"
    }
  },
  "payload_schema": {
    "doc_id": "keyword",
    "memory_tier": "keyword",
    "tenant_id": "keyword",
    "sensitivity": "keyword",
    "acl_roles": "keyword",
    "valid_from": "datetime",
    "valid_to": "datetime",
    "is_active": "bool",
    "source_repo": "keyword",
    "citation_uri": "keyword",
    "chunk_text": "text"
  }
}
```

**Filtre obligatoire exécuté DANS Qdrant (jamais en post-filtrage) :**
```json
{
  "must": [
    { "key": "tenant_id", "match": { "value": "section9" } },
    { "key": "is_active", "match": { "value": true } },
    { "key": "acl_roles", "match": { "any": ["standard", "public"] } }
  ]
}
```

### 3.3 Knowledge Graph Bi-Temporel (Pattern Zep / Graphiti + LightRAG)

- **Nœuds typés :** `Service`, `Namespace`, `Agent`, `ADR`, `Incident`, `BusinessRule`, `Team`, `Repository`
- **Propriétés obligatoires sur chaque Arête (Edge) :**
  - `relation`: `DEPENDS_ON` | `GOVERNED_BY` | `DEPLOYED_IN` | `CAUSED_BY` | `MITIGATED_BY` | `SUPERSEDES`
  - `sensitivity`: `public | standard | sensitive | confidential`
  - `acl_roles`: `string[]`
  - `valid_from`: ISO-8601 (temps métier)
  - `valid_to`: ISO-8601 | `null` (temps métier — `null` = actif)
  - `recorded_at`: ISO-8601 (temps système)
  - `invalidated_at`: ISO-8601 | `null` (**invalidation non-destructive** lors d'un changement de topologie ou de règle)
- **Requêtes supportées :**
  - *État courant :* `WHERE edge.valid_to IS NULL AND edge.invalidated_at IS NULL AND edge.acl_roles INTERSECTS $contract_roles`
  - *Point-in-time (Audit / Post-Mortem) :* `WHERE edge.valid_from <= $as_of AND (edge.valid_to IS NULL OR edge.valid_to > $as_of)`

### 3.4 Redis — Working Memory & Cache Court-Terme (Tier 1)

| Pattern de Clé | TTL | Usage |
|---|---|---|
| `s9:wm:{mission_id}:scratchpad` | TTL du Job (`active_deadline_seconds`) | Mémoire de travail active (plan courant, étapes validées, fenêtre glissante) |
| `s9:lock:mission:{repo}:{resource}` | 300 s (renouvelable) | Verrou distribué anti-collision entre agents parallèles |
| `s9:rag:cache:{acl_hash}:{query_hash}` | 180 s | Cache de résultats RAG strictement partitionné par hash ACL (0 fuite inter-scopes) |
| `s9:rl:key:{virtual_key_id}` | 60 s | Rate-limiting & compteur burst FinOps par clé virtuelle Pylos |

### 3.5 Mémoire Procédurale (Tier 4 — Skills Factory GitOps)
- **Stockage :** Dépôt Git versionné (`skills/<name>/vX.Y/skill.yaml`, serveurs MCP, runbooks SRE, règles de code).
- **Règle d'or :** Jamais mélangée dans l'index vectoriel épisodique ; injectée de façon déterministe par `Amaraki` dans le Pod éphémère selon le contrat de mission, puis mise à jour uniquement via PR + revue (boucle L&D).

---

## 4. Anti-Patterns Explicitement Bannis
1. **Context Stuffing :** interdiction d'injecter des transcripts bruts multi-sessions ; uniquement des faits atomiques (`memory_facts`) + top-$N$ rerankés (`N <= 8`).
2. **Post-Filtrage ACL :** interdiction absolue de filtrer les permissions dans le code applicatif après la requête DB.
3. **Écrasement Destructif :** interdiction de `DELETE` / `UPDATE` destructifs sur les faits ou relations du graphe ; toujours invalider (`valid_to` / `invalidated_at`) pour préserver l'auditabilité.
4. **Index Monolithique :** interdiction de mélanger logs épisodiques bruts, ADRs et règles procédurales dans un même espace non typé.
