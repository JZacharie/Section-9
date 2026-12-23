#!/usr/bin/env python3
"""Generate Excalidraw v2 diagram for Section 9 4-DB ERD & Transactional Outbox Architecture."""

from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from build_excalidraw_diagrams import (  # noqa: E402
    C_BG,
    C_BLUE,
    C_BLUE_BG,
    C_GREEN,
    C_GREEN_BG,
    C_INK,
    C_MUTED,
    C_ORANGE,
    C_ORANGE_BG,
    C_RED,
    C_RED_BG,
    C_SLATE,
    C_SLATE_BG,
    C_STONE,
    C_STONE_BORDER,
    C_TERRA,
    C_TERRA_BG,
    ExcalidrawScene,
    build_icon_files,
)


def build_database_erd_scene() -> dict:
    files = build_icon_files()
    s = ExcalidrawScene(files)

    # Header
    s.rect(30, 20, 1660, 74, stroke=C_STONE_BORDER, bg=C_STONE, stroke_width=2)
    s.text(
        30,
        32,
        "SECTION 9 (MNEMOSYNE) — 4-DATABASE ERD, TRANSACTIONAL OUTBOX & ZERO-DRIFT ARCHITECTURE",
        size=20.5,
        color=C_INK,
        font_family=1,
        align="center",
        width=1660,
    )
    s.text(
        30,
        63,
        "PostgreSQL 18.7 (System of Record + RLS + Partitioning + Outbox) → Zero-Downtime Qdrant Alias + Bi-Temporal Graph + ACL-Partitioned Redis",
        size=12.5,
        color=C_MUTED,
        font_family=2,
        align="center",
        width=1660,
    )

    # =========================================================================
    # LEFT ZONE: POSTGRESQL 18.7 (SYSTEM OF RECORD — ERD)
    # =========================================================================
    s.rect(30, 112, 920, 912, stroke=C_GREEN, bg=C_GREEN_BG, stroke_width=2.5, dashed=True)
    s.icon(44, 122, 36, "k8s-sts-green")
    s.text(90, 128, "POSTGRESQL 18.7 — SYSTEM OF RECORD (CNPG HA + PITR + ROW-LEVEL SECURITY)", size=14, color=C_GREEN)

    # Table helper
    def db_table(x, y, w, h, title, badge, cols_text, stroke=C_GREEN):
        s.rect(x, y, w, h, stroke=stroke, bg=C_BG, stroke_width=2)
        s.rect(x, y, w, 34, stroke=stroke, bg=C_STONE, stroke_width=1.5)
        s.text(x + 10, y + 9, f"{title}  [{badge}]", size=12.5, color=stroke, font_family=3)
        s.text(x + 10, y + 42, cols_text, size=11, color=C_INK, font_family=3)

    # Row 1: TENANTS + MISSION_CONTRACTS
    db_table(
        50,
        172,
        360,
        142,
        "tenants",
        "RLS Root",
        "PK tenant_id         TEXT\n   display_name      TEXT\n   default_policies  JSONB\n   created_at        TIMESTAMPTZ",
        stroke=C_GREEN,
    )
    db_table(
        450,
        172,
        480,
        178,
        "mission_contracts",
        "Amaraki",
        "PK mission_id        TEXT\nFK tenant_id         TEXT -> tenants\n   agent_id          TEXT  | competency TEXT\n   sensitivity       ENUM (public..confidential)\n   acl_roles         TEXT[] (GIN)\n   budget_cap_eur    NUMERIC | skills_manifest JSONB\n   status / created_at / closed_at",
        stroke=C_BLUE,
    )

    # Row 2: MEMORY_EPISODES (Partitioned) + MEMORY_FACTS (Bi-Temporal)
    db_table(
        50,
        378,
        414,
        214,
        "memory_episodes",
        "PARTITION BY MONTH",
        "PK episode_id        UUID\nPK created_at        TIMESTAMPTZ (Range Part.)\nFK tenant_id         TEXT | FK mission_id TEXT\n   agent_id          TEXT | outcome ENUM\n   sensitivity       ENUM | acl_roles TEXT[] (GIN)\n   summary           TEXT | tool_trace_ref TEXT\n   cost_eur          NUMERIC\n   schema_version    INT  | metadata JSONB (GIN)",
        stroke=C_BLUE,
    )
    db_table(
        490,
        378,
        440,
        244,
        "memory_facts",
        "Mem0 + Bi-Temporal",
        "PK fact_id           UUID\nFK tenant_id         TEXT | FK source_episode UUID\n   subject_entity    TEXT | predicate TEXT\n   object_value      TEXT | confidence REAL\n   sensitivity       ENUM | acl_roles TEXT[] (GIN)\n   valid_from        TIMESTAMPTZ (Business time)\n   valid_to          TIMESTAMPTZ (NULL = active)\n   recorded_at       TIMESTAMPTZ | invalidated_at\nFK superseded_by     UUID | version INT | JSONB",
        stroke=C_TERRA,
    )

    # Row 3: MEMORY_DECISIONS (ADRs) + MEMORY_OUTBOX (Zero-Drift)
    db_table(
        50,
        626,
        414,
        186,
        "memory_decisions",
        "ADRs",
        "PK adr_id            TEXT (e.g. ADR-042)\nFK tenant_id         TEXT | title TEXT\n   status            proposed|accepted|superseded\n   context / decision / consequences TEXT\n   sensitivity       ENUM | acl_roles TEXT[] (GIN)\n   decided_by        TEXT | version INT\nFK superseded_by     TEXT -> memory_decisions",
        stroke=C_TERRA,
    )
    db_table(
        490,
        648,
        440,
        198,
        "memory_outbox",
        "TRANSACTIONAL OUTBOX",
        "PK outbox_id         BIGSERIAL\n   aggregate_type    episode|fact|decision|acl\n   aggregate_id      TEXT | event_type TEXT\nUK idempotency_key   TEXT (Anti-duplicate)\n   payload           JSONB\n   status            pending|done|retry|dead\n   retry_count INT | next_retry_at | processed_at",
        stroke=C_RED,
    )

    # Row 4: MEMORY_AUDIT_LOG + RLS Box
    db_table(
        50,
        834,
        520,
        166,
        "memory_audit_log",
        "IMMUTABLE · PARTITION BY MONTH",
        "PK audit_id          BIGSERIAL | PK created_at TIMESTAMPTZ\n   tenant_id / mission_id / agent_id TEXT\n   action            read | write | invalidate | acl_denied\n   memory_tier       episodic|semantic|decisional|procedural\n   acl_scope TEXT | hits_returned INT | latency_ms INT",
        stroke=C_SLATE,
    )
    s.rect(590, 864, 340, 136, stroke=C_GREEN, bg=C_BG, stroke_width=1.8)
    s.text(604, 876, "PostgreSQL Engine Guarantees:", size=12.5, color=C_GREEN)
    s.text(
        604,
        898,
        "• Native RLS (s9.tenant_id + s9.acl_roles)\n• Monthly RANGE partitions -> S3/Parquet\n• Optimistic locking (version INT)\n• Extensible metadata JSONB (GIN)\n• CNPG HA + Continuous WAL PITR",
        size=11.2,
        color=C_MUTED,
    )

    # ERD Relationship Arrows inside PostgreSQL
    s.arrow([(410, 240), (448, 240)], stroke=C_GREEN, stroke_width=1.8)
    s.arrow([(230, 314), (230, 376)], stroke=C_GREEN, stroke_width=1.8)
    s.arrow([(560, 350), (560, 364), (360, 364), (360, 376)], stroke=C_BLUE, stroke_width=1.8)
    s.arrow([(464, 480), (488, 480)], stroke=C_TERRA, stroke_width=1.8)
    s.arrow([(710, 622), (710, 646)], stroke=C_RED, stroke_width=2, dashed=True)
    s.arrow([(464, 720), (488, 720)], stroke=C_RED, stroke_width=2, dashed=True)

    # =========================================================================
    # MIDDLE BRIDGE: OUTBOX PROJECTOR WORKER
    # =========================================================================
    s.card_with_icon(
        984,
        470,
        214,
        156,
        "k8s-deploy-blue",
        "Outbox Projector",
        "Async Idempotent Worker\n• LISTEN/NOTIFY + Poll\n• Exponential Retry + DLQ\n• 100% DR Replay Engine",
        stroke=C_RED,
        bg=C_RED_BG,
    )
    s.arrow([(930, 742), (1091, 742), (1091, 628)], stroke=C_RED, stroke_width=2.5, label="ACID Outbox Events", label_offset=(-145, 8))

    # =========================================================================
    # RIGHT ZONE: 3 PROJECTED STORES (ZERO-DRIFT VIEWS)
    # =========================================================================
    # 1. Qdrant
    s.rect(1234, 112, 456, 286, stroke=C_BLUE, bg=C_BLUE_BG, stroke_width=2)
    s.card_with_icon(1250, 128, 424, 72, "k8s-sts-blue", "QDRANT (VECTOR + SPARSE BM25)", "Alias: mnemosyne_live -> v2 (Zero-Downtime)\nMulti-Tenant shard_key = tenant_id", stroke=C_BLUE)
    s.rect(1250, 212, 424, 170, stroke=C_BLUE, bg=C_BG, stroke_width=1.5)
    s.text(
        1262,
        222,
        "Named Vectors:\n• dense: 1024 Cosine (BGE-M3 local)\n• bm25:  Sparse IDF (exact keywords)\n\nMandatory Indexed Payload (Pre-Filter):\n• tenant_id, memory_tier, acl_roles[]\n• is_active, valid_from, valid_to\n\nUpgrade: Index v3 -> RAGAS check -> Swap Alias",
        size=11,
        color=C_INK,
        font_family=3,
    )

    # 2. Bi-Temporal Knowledge Graph
    s.rect(1234, 418, 456, 288, stroke=C_TERRA, bg=C_TERRA_BG, stroke_width=2)
    s.card_with_icon(1250, 434, 424, 72, "k8s-sts-terra", "KNOWLEDGE GRAPH (BI-TEMPORAL)", "Zep/Graphiti + LightRAG Dual-Level\nFed by Outbox + Kusanagi K8s Probe", stroke=C_TERRA)
    s.rect(1250, 518, 424, 172, stroke=C_TERRA, bg=C_BG, stroke_width=1.5)
    s.text(
        1262,
        528,
        "Typed Nodes:\n• Service, Namespace, Agent, ADR, Incident\n\nBi-Temporal Edges (Idempotent Key):\n• (tenant, src, rel, dst, valid_from)\n• valid_to / invalidated_at (Non-destructive)\n• acl_roles[] & source_hash\n\nQuery: ?as_of=<timestamp> | local / global",
        size=11,
        color=C_INK,
        font_family=3,
    )

    # 3. Redis
    s.rect(1234, 726, 456, 298, stroke=C_ORANGE, bg=C_ORANGE_BG, stroke_width=2)
    s.card_with_icon(1250, 742, 424, 72, "k8s-sts-orange", "REDIS (WORKING MEMORY & CACHE)", "ACL-Hash Partitioned + Instant Pub/Sub\nAOF Persistence for Locks & Rate-Limits", stroke=C_ORANGE)
    s.rect(1250, 826, 424, 182, stroke=C_ORANGE, bg=C_BG, stroke_width=1.5)
    s.text(
        1262,
        836,
        "Strict Keyspace Isolation:\n• s9:wm:{mission_id}:scratchpad (TTL=Job)\n• s9:lock:mission:{repo}:{res}  (TTL 300s)\n• s9:rag:cache:{tenant}:{acl_hash}:{q}\n• s9:rl:key:{virtual_key_id}    (TTL 60s)\n\nReactive Invalidation:\n• Channel s9:acl:invalidate (< 500 ms)\n  purges stale keys on ACL/fact update",
        size=11,
        color=C_INK,
        font_family=3,
    )

    # Projector -> 3 Stores arrows
    s.arrow([(1198, 505), (1216, 505), (1216, 255), (1232, 255)], stroke=C_BLUE, stroke_width=2.2)
    s.arrow([(1198, 548), (1232, 548)], stroke=C_TERRA, stroke_width=2.2)
    s.arrow([(1198, 590), (1216, 590), (1216, 875), (1232, 875)], stroke=C_ORANGE, stroke_width=2.2, dashed=True)

    return s.to_dict()


def main() -> None:
    payload = build_database_erd_scene()
    raw = json.dumps(payload, indent=2, ensure_ascii=False)
    dst_docs = ROOT / "docs" / "architecture" / "section9-database-erd.excalidraw"
    dst_site = ROOT / "site" / "assets" / "section9-database-erd.excalidraw"
    dst_docs.write_text(raw, encoding="utf-8")
    shutil.copy2(dst_docs, dst_site)
    print(f"Generated {dst_docs} ({len(payload['elements'])} elements, {len(payload['files'])} embedded icons)")


if __name__ == "__main__":
    main()
