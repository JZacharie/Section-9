#!/usr/bin/env python3
"""Generate Excalidraw v2 diagram for Section 9 Hybrid RAG & 4-Tier Agent Memory Schema."""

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


def build_rag_memory_scene() -> dict:
    files = build_icon_files()
    s = ExcalidrawScene(files)

    # Header
    s.rect(30, 20, 1620, 74, stroke=C_STONE_BORDER, bg=C_STONE, stroke_width=2)
    s.text(
        30,
        32,
        "SECTION 9 (MNEMOSYNE) — HYBRID RAG PIPELINE & 4-TIER COGNITIVE AGENT MEMORY",
        size=21,
        color=C_INK,
        font_family=1,
        align="center",
        width=1620,
    )
    s.text(
        30,
        63,
        "State of the Art 2026: Qdrant Dense+Sparse (BM25) + RRF (k=60) + Local Cross-Encoder Reranker + LightRAG/Graphiti Bi-Temporal Graph + CoALA 4-Tier Memory + DB-Level ACL",
        size=12.5,
        color=C_MUTED,
        font_family=2,
        align="center",
        width=1620,
    )

    # =========================================================================
    # TOP HALF: ONLINE HYBRID RAG SERVING PLANE (LEFT -> RIGHT)
    # =========================================================================
    s.rect(30, 112, 1620, 344, stroke=C_BLUE, bg=C_BLUE_BG, stroke_width=2, dashed=True)
    s.icon(44, 122, 34, "k8s-rbac-green")
    s.text(88, 128, "ONLINE SERVING PLANE — ZERO-BYPASS ACL HYBRID RAG (Target p95 < 180 ms)", size=14, color=C_BLUE)

    # Step 1: Query + Mission Contract
    s.card_with_icon(48, 174, 236, 112, "k8s-job-green", "1. Agent Query", "Mission Contract JWT\nmission_id + acl_scope\nsensitivity (std/sens)", stroke=C_GREEN)

    # Step 2: Mandatory ACL Guard
    s.card_with_icon(314, 174, 246, 112, "k8s-rbac-green", "2. ACL / RBAC Guard", "DB-Level Pre-Filtering\nNEVER post-hoc!\nResolves allowed roles", stroke=C_RED)

    # Step 3: Parallel Retrieval (3 cards stacked)
    s.rect(590, 162, 326, 274, stroke=C_BLUE, bg=C_BG, stroke_width=2)
    s.text(604, 172, "3. Parallel Pre-Filtered Retrieval", size=13, color=C_BLUE)
    s.card_with_icon(604, 198, 298, 68, "k8s-sts-blue", "Qdrant Dense + Sparse", "BGE-M3 + BM25 (Top-50)\nFiltered by ACL payload", stroke=C_BLUE)
    s.card_with_icon(604, 276, 298, 68, "k8s-sts-terra", "Bi-Temporal Graph", "LightRAG Dual-Level\nEntities + Themes (as_of)", stroke=C_TERRA)
    s.card_with_icon(604, 354, 298, 68, "k8s-sts-orange", "Redis Working Cache", "ACL-hash partitioned\ns9:rag:cache:{acl}:{q}", stroke=C_ORANGE)

    # Step 4: RRF Fusion
    s.card_with_icon(946, 174, 206, 112, "k8s-svc-orange", "4. RRF Fusion", "Reciprocal Rank Fusion\nk = 60\nDeduplicates candidates", stroke=C_ORANGE)

    # Step 5: Sovereign Local Reranker
    s.card_with_icon(1182, 174, 224, 112, "k8s-pod-red", "5. Cross-Encoder", "bge-reranker-v2-m3\nNode jo3-gpu (Local)\nTop-50 → Top-N (5..8)", stroke=C_RED)

    # Step 6: Context + RAGAS Eval
    s.card_with_icon(1436, 174, 196, 112, "k8s-deploy-orange", "6. Context & Eval", "Citations + memory_tier\nRAGAS Triad →\nOpenObserve OTLP", stroke=C_SLATE)

    # Offline Ingestion Bar inside top zone
    s.rect(48, 316, 512, 120, stroke=C_SLATE, bg=C_BG, stroke_width=1.5, dashed=True)
    s.text(62, 326, "OFFLINE INGESTION PLANE (Async / Nightly / Post-Job)", size=12.5, color=C_SLATE)
    s.text(
        62,
        348,
        "• Semantic Chunking + Contextual Headers (ADRs, Runbooks, Docs)\n• Mem0 Atomic Fact Extraction (no raw transcript stuffing)\n• LightRAG Entity/Relation Extraction + Kusanagi K8s Topology\n• Mandatory ACL Tagging (tenant_id, sensitivity, acl_roles[])",
        size=11.5,
        color=C_MUTED,
    )

    # Reranker/Anti-Pattern Guard Note
    s.rect(946, 316, 686, 120, stroke=C_RED, bg=C_RED_BG, stroke_width=1.5, dashed=True)
    s.text(962, 326, "SECURITY & QUALITY INVARIANTS (ZERO-EXFILTRATION)", size=12.5, color=C_RED)
    s.text(
        962,
        348,
        "• 0% Post-hoc ACL filtering: every query pushes acl_roles[] into Qdrant, SQL & Graph\n• 100% Sovereign Reranking: Cross-Encoder runs strictly on local jo3-gpu (0 PII Cloud leak)\n• Non-Destructive History: facts & graph edges use valid_from / valid_to / invalidated_at\n• Continuous RAGAS Triad: Context Relevance, Groundedness & Answer Relevance in OpenObserve",
        size=11.5,
        color=C_INK,
    )

    # Online Flow Arrows
    s.arrow([(284, 230), (312, 230)], stroke=C_INK, stroke_width=2)
    s.arrow([(560, 230), (588, 230)], stroke=C_RED, stroke_width=2)
    s.arrow([(916, 230), (944, 230)], stroke=C_ORANGE, stroke_width=2)
    s.arrow([(1152, 230), (1180, 230)], stroke=C_RED, stroke_width=2)
    s.arrow([(1406, 230), (1434, 230)], stroke=C_SLATE, stroke_width=2)

    # =========================================================================
    # BOTTOM HALF: 4-TIER COGNITIVE AGENT MEMORY SCHEMA (CoALA + Mem0 + Zep)
    # =========================================================================
    s.rect(30, 480, 1620, 520, stroke=C_GREEN, bg=C_STONE, stroke_width=2)
    s.icon(44, 490, 34, "k8s-ns-green")
    s.text(88, 496, "4-TIER COGNITIVE AGENT MEMORY SCHEMA (CoALA + Mem0 Atomic Facts + Zep/Graphiti Bi-Temporal + Skills Factory)", size=14, color=C_GREEN)

    # Tier 1: Working Memory (Redis)
    s.rect(48, 542, 374, 434, stroke=C_ORANGE, bg=C_ORANGE_BG, stroke_width=2)
    s.card_with_icon(62, 558, 346, 78, "k8s-sts-orange", "TIER 1 · WORKING MEMORY", "Short-Term RAM (Redis)\nActive Session & Locks", stroke=C_ORANGE)
    s.rect(62, 650, 346, 308, stroke=C_ORANGE, bg=C_BG, stroke_width=1.5)
    s.text(74, 662, "Redis Keyspace Schema:", size=12.5, color=C_ORANGE)
    s.text(
        74,
        686,
        "• s9:wm:{mission_id}:scratchpad\n  Active plan, sliding window (TTL = Job)\n\n• s9:lock:mission:{repo}:{res}\n  Anti-collision lock (TTL 300s)\n\n• s9:rag:cache:{acl_hash}:{q}\n  ACL-partitioned RAG cache (180s)\n\n• s9:rl:key:{virtual_key_id}\n  FinOps burst rate-limit (60s)",
        size=11.5,
        color=C_INK,
        font_family=3,
    )

    # Tier 2: Episodic Memory (PG + Qdrant)
    s.rect(448, 542, 384, 434, stroke=C_BLUE, bg=C_BLUE_BG, stroke_width=2)
    s.card_with_icon(462, 558, 356, 78, "k8s-sts-blue", "TIER 2 · EPISODIC MEMORY", "PostgreSQL 18.7 + Qdrant\nMissions, Traces & Post-Mortems", stroke=C_BLUE)
    s.rect(462, 650, 356, 308, stroke=C_BLUE, bg=C_BG, stroke_width=1.5)
    s.text(474, 662, "PostgreSQL + Qdrant Schema:", size=12.5, color=C_BLUE)
    s.text(
        474,
        686,
        "• Table: memory_episodes\n  episode_id, mission_id, agent_id,\n  sensitivity, acl_roles[], outcome,\n  summary, tool_trace_ref, cost_eur\n\n• Table: memory_audit_log\n  Immutable read/write/acl_denied log\n\n• Qdrant: mnemosyne_knowledge_v2\n  dense (1024 BGE-M3) + sparse (BM25)\n  payload: memory_tier, acl_roles[],\n  is_active, citation_uri",
        size=11.5,
        color=C_INK,
        font_family=3,
    )

    # Tier 3: Semantic & Decisional (Bi-Temporal Graph + PG ADRs)
    s.rect(858, 542, 384, 434, stroke=C_TERRA, bg=C_TERRA_BG, stroke_width=2)
    s.card_with_icon(872, 558, 356, 78, "k8s-sts-terra", "TIER 3 · SEMANTIC & ADRs", "Bi-Temporal Graph (Zep/Graphiti)\n& PostgreSQL Decisions", stroke=C_TERRA)
    s.rect(872, 650, 356, 308, stroke=C_TERRA, bg=C_BG, stroke_width=1.5)
    s.text(884, 662, "Bi-Temporal Schema (Non-Destructive):", size=12.5, color=C_TERRA)
    s.text(
        884,
        686,
        "• Table: memory_facts (Mem0 EAV)\n  subject, predicate, object, conf,\n  valid_from, valid_to,\n  recorded_at, invalidated_at,\n  superseded_by\n\n• Table: memory_decisions (ADRs)\n  adr_id, status, context, decision,\n  decided_by, superseded_by\n\n• Graph Edges (Kusanagi + LightRAG)\n  DEPENDS_ON, GOVERNED_BY, CAUSED_BY\n  Query: ?as_of=<timestamp>",
        size=11.5,
        color=C_INK,
        font_family=3,
    )

    # Tier 4: Procedural Memory (Skills Factory GitOps)
    s.rect(1268, 542, 364, 434, stroke=C_GREEN, bg=C_GREEN_BG, stroke_width=2)
    s.card_with_icon(1282, 558, 336, 78, "k8s-cm-green", "TIER 4 · PROCEDURAL", "Skills Factory (GitOps)\nVersioned Rules, MCPs & Runbooks", stroke=C_GREEN)
    s.rect(1282, 650, 336, 308, stroke=C_GREEN, bg=C_BG, stroke_width=1.5)
    s.text(1294, 662, "Deterministic Versioned Registry:", size=12.5, color=C_GREEN)
    s.text(
        1294,
        686,
        "• skills/<name>/vX.Y/skill.yaml\n  MCP servers, linters, SRE runbooks,\n  coding rules, frugal model profile\n\n• Strictly separated from Episodic\n  Never polluted by raw chat logs\n\n• Injected dynamically by Amaraki\n  Read-only ConfigMap per K8s Job\n\n• Updated ONLY via PR + Review\n  (Fed by L&D / Post-Mortem loop)",
        size=11.5,
        color=C_INK,
        font_family=3,
    )

    # Links between tiers
    s.arrow([(422, 600), (446, 600)], stroke=C_SLATE, stroke_width=2)
    s.arrow([(832, 600), (856, 600)], stroke=C_SLATE, stroke_width=2)
    s.arrow([(1242, 600), (1266, 600)], stroke=C_GREEN, stroke_width=2, dashed=True)

    return s.to_dict()


def main() -> None:
    payload = build_rag_memory_scene()
    raw = json.dumps(payload, indent=2, ensure_ascii=False)
    dst_docs = ROOT / "docs" / "architecture" / "section9-rag-memory.excalidraw"
    dst_site = ROOT / "site" / "assets" / "section9-rag-memory.excalidraw"
    dst_docs.write_text(raw, encoding="utf-8")
    shutil.copy2(dst_docs, dst_site)
    print(f"Generated {dst_docs} ({len(payload['elements'])} elements, {len(payload['files'])} embedded icons)")


if __name__ == "__main__":
    main()
