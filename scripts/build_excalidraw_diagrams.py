#!/usr/bin/env python3
"""
Generate Section 9 Architecture Diagrams in native Excalidraw v2 format (.excalidraw)
with embedded Kubernetes & Infrastructure SVG icons (CNCF-style heptagon badges + glyphs):
  1. docs/architecture/section9-software-factory.excalidraw
     (+ site/assets/section9-software-factory.excalidraw)
  2. docs/architecture/section9-k8s-technical.excalidraw
     (+ site/assets/section9-k8s-technical.excalidraw)
"""

from __future__ import annotations

import base64
import json
import shutil
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
TIMESTAMP = 1798049500000  # 2026-12-23

# Section 9 Palette
C_BG = "#FFFDFA"
C_STONE = "#F3EEE7"
C_STONE_BORDER = "#C8BCB0"
C_INK = "#26221F"
C_MUTED = "#524A43"

C_TERRA = "#943E20"
C_TERRA_BG = "#F6E8E2"
C_GREEN = "#1A5240"
C_GREEN_BG = "#E5F0EC"
C_BLUE = "#224C72"
C_BLUE_BG = "#E6EFF6"
C_ORANGE = "#94430E"
C_ORANGE_BG = "#F9EDE3"
C_RED = "#8F2223"
C_RED_BG = "#F7E7E7"
C_SLATE = "#4A525A"
C_SLATE_BG = "#EEF1F4"
C_K8S = "#326CE5"


# ===========================================================================
# EMBEDDED KUBERNETES & ARCHITECTURE SVG ICONS
# ===========================================================================
def _k8s_heptagon_svg(fill: str, inner_glyph: str, tag: str) -> str:
    """Official Kubernetes-style heptagon icon with crisp white vector glyph & short label."""
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">'
        f'<polygon points="32,2 56,14 62,40 46,60 18,60 2,40 8,14" fill="{fill}" stroke="#FFFFFF" stroke-width="2.5" stroke-linejoin="round"/>'
        f'<g stroke="#FFFFFF" stroke-width="2.4" fill="none" stroke-linecap="round" stroke-linejoin="round">{inner_glyph}</g>'
        f'<text x="32" y="54" text-anchor="middle" font-family="Segoe UI,Arial,sans-serif" font-size="9.5" font-weight="700" fill="#FFFFFF">{tag}</text>'
        "</svg>"
    )


def build_icon_files() -> dict[str, dict[str, Any]]:
    """Build Excalidraw `files` dictionary with base64-encoded SVG icons."""
    svgs: dict[str, str] = {
        # K8s Namespace (dashed box)
        "k8s-ns-blue": _k8s_heptagon_svg(
            C_BLUE,
            '<rect x="19" y="15" width="26" height="24" rx="3" stroke-dasharray="4 3"/>',
            "ns",
        ),
        "k8s-ns-green": _k8s_heptagon_svg(
            C_GREEN,
            '<rect x="19" y="15" width="26" height="24" rx="3" stroke-dasharray="4 3"/>',
            "ns",
        ),
        "k8s-ns-red": _k8s_heptagon_svg(
            C_RED,
            '<rect x="19" y="15" width="26" height="24" rx="3" stroke-dasharray="4 3"/>',
            "ns",
        ),
        "k8s-ns-slate": _k8s_heptagon_svg(
            C_SLATE,
            '<rect x="19" y="15" width="26" height="24" rx="3" stroke-dasharray="4 3"/>',
            "ns",
        ),
        # K8s Pod (3D cube)
        "k8s-pod-blue": _k8s_heptagon_svg(
            C_BLUE,
            '<polygon points="32,14 45,21 45,35 32,42 19,35 19,21"/><line x1="32" y1="28" x2="32" y2="42"/><line x1="32" y1="28" x2="45" y2="21"/><line x1="32" y1="28" x2="19" y2="21"/>',
            "pod",
        ),
        "k8s-pod-green": _k8s_heptagon_svg(
            C_GREEN,
            '<polygon points="32,14 45,21 45,35 32,42 19,35 19,21"/><line x1="32" y1="28" x2="32" y2="42"/><line x1="32" y1="28" x2="45" y2="21"/><line x1="32" y1="28" x2="19" y2="21"/>',
            "faas",
        ),
        "k8s-pod-red": _k8s_heptagon_svg(
            C_RED,
            '<rect x="18" y="17" width="28" height="20" rx="3"/><line x1="24" y1="13" x2="24" y2="17"/><line x1="32" y1="13" x2="32" y2="17"/><line x1="40" y1="13" x2="40" y2="17"/><line x1="24" y1="37" x2="24" y2="41"/><line x1="32" y1="37" x2="32" y2="41"/><line x1="40" y1="37" x2="40" y2="41"/>',
            "gpu",
        ),
        # K8s Deployment
        "k8s-deploy-blue": _k8s_heptagon_svg(
            C_K8S,
            '<path d="M21,28 A11,11 0 1,1 32,39"/><polyline points="18,24 21,29 26,26"/><rect x="27" y="23" width="10" height="10" rx="1.5"/>',
            "deploy",
        ),
        "k8s-deploy-green": _k8s_heptagon_svg(
            C_GREEN,
            '<path d="M21,28 A11,11 0 1,1 32,39"/><polyline points="18,24 21,29 26,26"/><rect x="27" y="23" width="10" height="10" rx="1.5"/>',
            "deploy",
        ),
        "k8s-deploy-orange": _k8s_heptagon_svg(
            C_ORANGE,
            '<polyline points="17,34 25,24 33,30 45,17"/><polyline points="39,17 45,17 45,23"/>',
            "otlp",
        ),
        # K8s Ephemeral Job
        "k8s-job-green": _k8s_heptagon_svg(
            C_GREEN,
            '<circle cx="32" cy="27" r="11"/><polygon points="29,22 39,27 29,32" fill="#FFFFFF" stroke="none"/>',
            "job",
        ),
        "k8s-job-red": _k8s_heptagon_svg(
            C_RED,
            '<circle cx="32" cy="27" r="11"/><polygon points="29,22 39,27 29,32" fill="#FFFFFF" stroke="none"/>',
            "job",
        ),
        # K8s Service / AI Gateway
        "k8s-svc-orange": _k8s_heptagon_svg(
            C_ORANGE,
            '<circle cx="20" cy="27" r="4"/><circle cx="44" cy="19" r="4"/><circle cx="44" cy="35" r="4"/><line x1="24" y1="25" x2="40" y2="20"/><line x1="24" y1="29" x2="40" y2="34"/>',
            "svc",
        ),
        # K8s ConfigMap / Skills
        "k8s-cm-green": _k8s_heptagon_svg(
            C_GREEN,
            '<rect x="21" y="14" width="22" height="26" rx="2"/><line x1="26" y1="21" x2="38" y2="21"/><line x1="26" y1="27" x2="38" y2="27"/><line x1="26" y1="33" x2="34" y2="33"/>',
            "cm",
        ),
        # K8s RBAC / ClusterRole
        "k8s-rbac-green": _k8s_heptagon_svg(
            C_GREEN,
            '<path d="M32,14 L44,19 V29 C44,35 38,40 32,42 C26,40 20,35 20,29 V19 Z"/><polyline points="27,28 31,32 38,24"/>',
            "rbac",
        ),
        # K8s Ingress
        "k8s-ing-terra": _k8s_heptagon_svg(
            C_TERRA,
            '<line x1="16" y1="27" x2="37" y2="27"/><polyline points="31,21 37,27 31,33"/><path d="M41,16 V38"/>',
            "ing",
        ),
        # K8s NetworkPolicy
        "k8s-netpol-blue": _k8s_heptagon_svg(
            C_BLUE,
            '<rect x="19" y="18" width="26" height="19" rx="2"/><line x1="19" y1="24" x2="45" y2="24"/><line x1="19" y1="31" x2="45" y2="31"/><line x1="32" y1="18" x2="32" y2="24"/><line x1="26" y1="24" x2="26" y2="31"/><line x1="38" y1="24" x2="38" y2="31"/>',
            "netpol",
        ),
        "k8s-netpol-red": _k8s_heptagon_svg(
            C_RED,
            '<rect x="22" y="25" width="20" height="15" rx="2"/><path d="M26,25 V20 A6,6 0 0,1 38,20 V25"/>',
            "deny",
        ),
        # K8s StatefulSet / Databases
        "k8s-sts-blue": _k8s_heptagon_svg(
            C_BLUE,
            '<ellipse cx="32" cy="18" rx="12" ry="4"/><path d="M20,18 V35 C20,37.5 25.4,39.5 32,39.5 C38.6,39.5 44,37.5 44,35 V18"/><path d="M20,26.5 C20,29 25.4,31 32,31 C38.6,31 44,29 44,26.5"/>',
            "sts",
        ),
        "k8s-sts-terra": _k8s_heptagon_svg(
            C_TERRA,
            '<circle cx="32" cy="18" r="3.5"/><circle cx="21" cy="34" r="3.5"/><circle cx="43" cy="34" r="3.5"/><line x1="30" y1="21" x2="23" y2="31"/><line x1="34" y1="21" x2="41" y2="31"/><line x1="24.5" y1="34" x2="39.5" y2="34"/>',
            "graph",
        ),
        "k8s-sts-green": _k8s_heptagon_svg(
            C_GREEN,
            '<ellipse cx="32" cy="18" rx="12" ry="4"/><path d="M20,18 V35 C20,37.5 25.4,39.5 32,39.5 C38.6,39.5 44,37.5 44,35 V18"/><path d="M20,26.5 C20,29 25.4,31 32,31 C38.6,31 44,29 44,26.5"/>',
            "sql",
        ),
        "k8s-sts-orange": _k8s_heptagon_svg(
            C_ORANGE,
            '<polygon points="34,13 21,29 31,29 29,41 43,25 33,25" fill="#FFFFFF" stroke="none"/>',
            "cache",
        ),
        # K8s Secret / Vault
        "k8s-secret-red": _k8s_heptagon_svg(
            C_RED,
            '<circle cx="26" cy="27" r="6"/><line x1="32" y1="27" x2="45" y2="27"/><line x1="40" y1="27" x2="40" y2="32"/><line x1="44" y1="27" x2="44" y2="31"/>',
            "vault",
        ),
        # K8s Node
        "k8s-node-red": _k8s_heptagon_svg(
            C_RED,
            '<rect x="18" y="16" width="28" height="10" rx="2"/><rect x="18" y="29" width="28" height="10" rx="2"/><circle cx="23" cy="21" r="1.2" fill="#FFFFFF"/><circle cx="23" cy="34" r="1.2" fill="#FFFFFF"/>',
            "node",
        ),
        # Non-K8s icons (Humans, Cloud, Git, Factory, Shield)
        "icon-human": _k8s_heptagon_svg(
            C_TERRA,
            '<circle cx="32" cy="21" r="5.5"/><path d="M20,39 C20,31 44,31 44,39"/>',
            "user",
        ),
        "icon-cloud": _k8s_heptagon_svg(
            C_ORANGE,
            '<path d="M22,35 H43 A6,6 0 0,0 44,23 A9,9 0 0,0 27,21 A7,7 0 0,0 22,35 Z"/>',
            "cloud",
        ),
        "icon-git": _k8s_heptagon_svg(
            C_SLATE,
            '<circle cx="24" cy="19" r="3.5"/><circle cx="24" cy="36" r="3.5"/><circle cx="40" cy="26" r="3.5"/><line x1="24" y1="22.5" x2="24" y2="32.5"/><path d="M24,32 C24,26 40,31 40,29.5"/>',
            "git",
        ),
        "icon-factory": _k8s_heptagon_svg(
            C_GREEN,
            '<path d="M18,38 V24 L28,29 V24 L38,29 V20 H46 V38 Z"/>',
            "build",
        ),
        "icon-check": _k8s_heptagon_svg(
            C_BLUE,
            '<circle cx="32" cy="27" r="12"/><polyline points="26,27 30,31 39,22"/>',
            "verify",
        ),
        "icon-sre": _k8s_heptagon_svg(
            C_SLATE,
            '<polyline points="17,28 24,28 28,18 34,37 38,28 47,28"/>',
            "sre",
        ),
    }

    files: dict[str, dict[str, Any]] = {}
    for fid, svg in svgs.items():
        b64 = base64.b64encode(svg.encode("utf-8")).decode("ascii")
        files[fid] = {
            "mimeType": "image/svg+xml",
            "id": fid,
            "dataURL": f"data:image/svg+xml;base64,{b64}",
            "created": TIMESTAMP,
            "lastRetrieved": TIMESTAMP,
        }
    return files


# ===========================================================================
# EXCALIDRAW SCENE BUILDER
# ===========================================================================
class ExcalidrawScene:
    def __init__(self, all_files: dict[str, dict[str, Any]]):
        self.all_files = all_files
        self.used_files: set[str] = set()
        self.elements: list[dict[str, Any]] = []
        self._seq = 100

    def _next_id(self, prefix: str = "el") -> str:
        self._seq += 1
        return f"{prefix}_{self._seq}"

    def _base(
        self,
        el_type: str,
        x: float,
        y: float,
        w: float,
        h: float,
        *,
        stroke: str = C_INK,
        bg: str = "transparent",
        stroke_width: int = 2,
        stroke_style: str = "solid",
        roughness: int = 1,
        roundness: dict[str, int] | None = None,
        group_ids: list[str] | None = None,
        el_id: str | None = None,
    ) -> dict[str, Any]:
        eid = el_id or self._next_id(el_type)
        seed = (self._seq * 2654435761) & 0x7FFFFFFF
        return {
            "id": eid,
            "type": el_type,
            "x": x,
            "y": y,
            "width": w,
            "height": h,
            "angle": 0,
            "strokeColor": stroke,
            "backgroundColor": bg,
            "fillStyle": "solid",
            "strokeWidth": stroke_width,
            "strokeStyle": stroke_style,
            "roughness": roughness,
            "opacity": 100,
            "groupIds": group_ids or [],
            "frameId": None,
            "roundness": roundness,
            "seed": seed,
            "version": 1,
            "versionNonce": seed ^ 0x555555,
            "isDeleted": False,
            "boundElements": None,
            "updated": TIMESTAMP,
            "link": None,
            "locked": False,
        }

    def rect(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        *,
        stroke: str = C_STONE_BORDER,
        bg: str = C_BG,
        stroke_width: int = 2,
        dashed: bool = False,
        roughness: int = 1,
        group_ids: list[str] | None = None,
    ) -> str:
        el = self._base(
            "rectangle",
            x,
            y,
            w,
            h,
            stroke=stroke,
            bg=bg,
            stroke_width=stroke_width,
            stroke_style="dashed" if dashed else "solid",
            roughness=roughness,
            roundness={"type": 3},
            group_ids=group_ids,
        )
        self.elements.append(el)
        return el["id"]

    def text(
        self,
        x: float,
        y: float,
        content: str,
        *,
        size: int = 14,
        color: str = C_INK,
        font_family: int = 2,  # 1=Excalifont/Virgil, 2=Helvetica, 3=Cascadia
        align: str = "left",
        width: float | None = None,
        group_ids: list[str] | None = None,
    ) -> str:
        lines = content.split("\n")
        max_chars = max((len(l) for l in lines), default=1)
        est_w = width if width is not None else max(40.0, max_chars * size * 0.58)
        est_h = len(lines) * size * 1.28
        el = self._base(
            "text",
            x,
            y,
            est_w,
            est_h,
            stroke=color,
            bg="transparent",
            stroke_width=1,
            roughness=0,
            roundness=None,
            group_ids=group_ids,
        )
        el.update(
            {
                "text": content,
                "fontSize": size,
                "fontFamily": font_family,
                "textAlign": align,
                "verticalAlign": "top",
                "containerId": None,
                "originalText": content,
                "autoResize": True,
                "lineHeight": 1.25,
            }
        )
        self.elements.append(el)
        return el["id"]

    def icon(
        self,
        x: float,
        y: float,
        size: float,
        file_id: str,
        *,
        group_ids: list[str] | None = None,
    ) -> str:
        assert file_id in self.all_files, f"Unknown icon file_id: {file_id}"
        self.used_files.add(file_id)
        el = self._base(
            "image",
            x,
            y,
            size,
            size,
            stroke="transparent",
            bg="transparent",
            stroke_width=1,
            roughness=0,
            roundness=None,
            group_ids=group_ids,
        )
        el.update(
            {
                "status": "saved",
                "fileId": file_id,
                "scale": [1, 1],
            }
        )
        self.elements.append(el)
        return el["id"]

    def arrow(
        self,
        pts: list[tuple[float, float]],
        *,
        stroke: str = C_SLATE,
        stroke_width: int = 2,
        dashed: bool = False,
        label: str = "",
        label_offset: tuple[float, float] = (0, -18),
    ) -> str:
        x0, y0 = pts[0]
        rel = [[px - x0, py - y0] for px, py in pts]
        xs = [p[0] for p in rel]
        ys = [p[1] for p in rel]
        w = max(xs) - min(xs)
        h = max(ys) - min(ys)
        el = self._base(
            "arrow",
            x0,
            y0,
            w,
            h,
            stroke=stroke,
            bg="transparent",
            stroke_width=stroke_width,
            stroke_style="dashed" if dashed else "solid",
            roughness=1,
            roundness={"type": 2},
        )
        el.update(
            {
                "points": rel,
                "lastCommittedPoint": None,
                "startBinding": None,
                "endBinding": None,
                "startArrowhead": None,
                "endArrowhead": "arrow",
            }
        )
        self.elements.append(el)
        if label:
            mid = pts[len(pts) // 2]
            self.text(
                mid[0] + label_offset[0],
                mid[1] + label_offset[1],
                label,
                size=12,
                color=stroke,
                font_family=2,
            )
        return el["id"]

    def card_with_icon(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        icon_id: str,
        title: str,
        subtitle: str,
        *,
        stroke: str = C_BLUE,
        bg: str = C_BG,
    ) -> str:
        gid = self._next_id("grp")
        self.rect(x, y, w, h, stroke=stroke, bg=bg, stroke_width=2, group_ids=[gid])
        self.icon(x + 10, y + (h - 42) / 2, 42, icon_id, group_ids=[gid])
        self.text(x + 60, y + 12, title, size=14, color=C_INK, font_family=2, width=w - 70, group_ids=[gid])
        self.text(x + 60, y + 32, subtitle, size=11.5, color=C_MUTED, font_family=2, width=w - 70, group_ids=[gid])
        return gid

    def to_dict(self) -> dict[str, Any]:
        return {
            "type": "excalidraw",
            "version": 2,
            "source": "https://excalidraw.com",
            "elements": self.elements,
            "appState": {
                "gridSize": 20,
                "viewBackgroundColor": C_BG,
            },
            "files": {fid: self.all_files[fid] for fid in sorted(self.used_files)},
        }


# ===========================================================================
# DIAGRAM 1: SOFTWARE FACTORY (BMAD -> RUN 24/7)
# ===========================================================================
def build_excalidraw_software_factory(all_files: dict[str, dict[str, Any]]) -> dict[str, Any]:
    s = ExcalidrawScene(all_files)

    # Header
    s.rect(40, 20, 1520, 76, stroke=C_STONE_BORDER, bg=C_STONE, stroke_width=2)
    s.text(
        40,
        32,
        "SECTION 9 — AGENTIC SOFTWARE FACTORY (SDLC & GOVERNANCE)",
        size=22,
        color=C_INK,
        font_family=1,
        align="center",
        width=1520,
    )
    s.text(
        40,
        64,
        "Inspired by Atlas AI SDLC (sdlc.edebost.com) • From BMAD Discovery to 24/7 Agentic SRE with Human Checkpoints & 0% PII Exfiltration",
        size=13,
        color=C_MUTED,
        font_family=2,
        align="center",
        width=1520,
    )

    # Plane 0
    s.rect(40, 114, 1520, 70, stroke=C_TERRA, bg=C_TERRA_BG, stroke_width=2)
    s.icon(56, 128, 42, "icon-human")
    s.text(110, 124, "PLANE 0 — HUMAN GOVERNANCE & USER CONTEXT (DECISION AUTHORITY)", size=14, color=C_TERRA)
    s.text(
        110,
        148,
        "Business, Sponsors & SRE own functional intent (BMAD), explicit Go/No-Go arbitration, Pre-Prod UAT & direct voice status queries (Iris / Moshi).",
        size=12.5,
        color=C_INK,
    )

    # 5 SDLC Stages
    stages = [
        (
            40,
            C_ORANGE,
            C_ORANGE_BG,
            "icon-human",
            "1. INTAKE & DISCOVERY",
            "BMAD Method + Signals",
            [
                ("BMAD Interview", "Human + BMAD AI + Client\nNeeds, invariants, coding rules"),
                ("Signals & Triage", "Tickets, alerts, Iris / Moshi\nDirect voice status queries (RO)"),
                ("Enterprise Context", "Mnemosyne 4-DB RAG (ACL)\nADRs, policies, domain rules"),
            ],
            "Output: Spec & Acceptance Criteria",
        ),
        (
            348,
            C_TERRA,
            C_TERRA_BG,
            "k8s-deploy-blue",
            "2. FRAME & ARBITRATE",
            "Planning & Executive Gate",
            [
                ("Impact & FinOps Study", "Arch, AppSec & FinOps agents\nCosts, Terraform, risk matrix"),
                ("Executive Go / No-Go", "Sponsor / Architecture Board\nDecision deck & locked scope"),
                ("Mission Contract", "Amaraki (Talent Broker)\nACL, budget cap, Skills Factory"),
            ],
            "Gate: Explicit Human Sign-Off",
        ),
        (
            656,
            C_GREEN,
            C_GREEN_BG,
            "icon-factory",
            "3. BUILD (SANDBOX)",
            "Ephemeral K8s / FaaS Jobs",
            [
                ("Isolated Namespaces", "Standard vs Sensitive (Zero-Egress)\nNetworkPolicies + Vault lease"),
                ("Extensible Squad", "Dev, QA, AppSec, Business Pods\nFrugal Skills dynamically injected"),
                ("AI Gateway (Pylos)", "0% PII Exfiltration enforced\nLocal GPU (Ollama/vLLM) or Cloud"),
            ],
            "Output: Code, Tests, Manifests, PR",
        ),
        (
            964,
            C_BLUE,
            C_BLUE_BG,
            "icon-check",
            "4. VERIFY & REVIEW",
            "Deterministic Gates & UAT",
            [
                ("Deterministic CI / SIT", "Unit/SIT tests, linters, Trivy/CIS\nAny failure loops back to Build"),
                ("Review Policy (Togusa)", "Risk-based PR cockpit\nCode Reviewer + Human approval"),
                ("Pre-Prod UAT", "Key Users + Decision-Maker\nFunctional & UX validation"),
            ],
            "Gate: Verified + Pre-Prod Approved",
        ),
        (
            1272,
            C_SLATE,
            C_SLATE_BG,
            "icon-sre",
            "5. SHIP & 24/7 RUN",
            "Planned SRE & Closed Loop",
            [
                ("Planned SRE Cutover", "Canary / Blue-Green release\nRunbook & instant rollback ready"),
                ("24/7 Agentic SRE", "Kusanagi + Incident Responder\nBounded auto-remediation"),
                ("Post-Mortem & L&D", "New SIT tests, skill updates\nFeeds back to BMAD & RAG"),
            ],
            "Output: Resilient Prod + Learning",
        ),
    ]

    for idx, (sx, col, bg, ic, title, sub, items, foot) in enumerate(stages):
        s.rect(sx, 206, 288, 412, stroke=col, bg=bg, stroke_width=2)
        s.icon(sx + 12, 218, 38, ic)
        s.text(sx + 58, 218, title, size=13.5, color=col)
        s.text(sx + 58, 238, sub, size=11.5, color=C_MUTED)

        for ci, (it_t, it_d) in enumerate(items):
            iy = 270 + ci * 94
            s.rect(sx + 12, iy, 264, 82, stroke=col, bg=C_BG, stroke_width=1.5)
            s.text(sx + 22, iy + 10, it_t, size=13, color=C_INK)
            s.text(sx + 22, iy + 30, it_d, size=11, color=C_MUTED)

        s.rect(sx + 12, 558, 264, 46, stroke=col, bg=C_BG, stroke_width=1.5, dashed=True)
        s.text(sx + 12, 572, foot, size=12, color=col, align="center", width=264)

        if idx < len(stages) - 1:
            s.arrow([(sx + 290, 412), (sx + 306, 412)], stroke=C_INK, stroke_width=2)

    # Verify -> Build auto-fix loop
    s.arrow(
        [(1060, 618), (1060, 654), (840, 654), (840, 622)],
        stroke=C_RED,
        stroke_width=2,
        dashed=True,
        label="Failed check → auto-fix loop",
        label_offset=(-185, -20),
    )

    # Cross-cutting foundation bands
    bands = [
        (
            686,
            C_BLUE,
            C_BLUE_BG,
            "k8s-cm-green",
            "SHARED SETUP & FACTORY-AS-CODE (CONTROL PLANE)",
            "Versioned agent definitions, Skills Factory (frugal calibration), Amaraki mission contracts, Pylos AI Gateway rules, Mnemosyne ACL/RBAC & Vault leases.",
        ),
        (
            770,
            C_ORANGE,
            C_ORANGE_BG,
            "k8s-deploy-orange",
            "TRACEABILITY, SECURITY & FINOPS (OPENOBSERVE OTLP)",
            "Every run correlated by mission ID: OTLP traces, LLM token usage & FinOps cost (antigravity_llm_usage), tool latency (antigravity_tool_calls), test/lint metrics (ai_code_metrics).",
        ),
        (
            854,
            C_GREEN,
            C_GREEN_BG,
            "icon-sre",
            "CLOSED-LOOP CONTINUOUS IMPROVEMENT (POST-MORTEM & L&D)",
            "Production incidents (Kusanagi) & PR review findings enrich Mnemosyne ADRs, generate new deterministic SIT tests, tune Skills Factory & score agent competencies.",
        ),
    ]
    for by, col, bg, ic, btitle, bdesc in bands:
        s.rect(40, by, 1520, 68, stroke=col, bg=bg, stroke_width=2)
        s.icon(56, by + 13, 42, ic)
        s.text(110, by + 11, btitle, size=13.5, color=col)
        s.text(110, by + 35, bdesc, size=12, color=C_INK)

    # Closed loop arrows
    s.arrow([(1480, 618), (1480, 660), (1584, 660), (1584, 888), (1564, 888)], stroke=C_GREEN, stroke_width=2, dashed=True)
    s.arrow([(40, 888), (16, 888), (16, 660), (110, 660), (110, 622)], stroke=C_GREEN, stroke_width=2, dashed=True)

    return s.to_dict()


# ===========================================================================
# DIAGRAM 2: TECHNICAL PRINCIPLE — KUBERNETES & PODS (CLUSTER jo3)
# ===========================================================================
def build_excalidraw_k8s_technical(all_files: dict[str, dict[str, Any]]) -> dict[str, Any]:
    s = ExcalidrawScene(all_files)

    # Header
    s.rect(30, 20, 1660, 72, stroke=C_STONE_BORDER, bg=C_STONE, stroke_width=2)
    s.text(
        30,
        32,
        "SECTION 9 — TECHNICAL PRINCIPLE: KUBERNETES & PODS ARCHITECTURE (CLUSTER jo3)",
        size=21,
        color=C_INK,
        font_family=1,
        align="center",
        width=1660,
    )
    s.text(
        30,
        62,
        "Strict Namespace Isolation (Standard vs Sensitive Zero-Egress) • Ephemeral K8s Jobs / FaaS Pods • Sovereign Local GPU Node • 4-DB Hybrid RAG • Zero-Bypass AI Gateway",
        size=12.5,
        color=C_MUTED,
        font_family=2,
        align="center",
        width=1660,
    )

    # -------------------------------------------------------------------------
    # LEFT COLUMN: PLANE 0 (External Humans)
    # -------------------------------------------------------------------------
    s.rect(30, 110, 268, 306, stroke=C_TERRA, bg=C_TERRA_BG, stroke_width=2)
    s.text(44, 122, "PLANE 0 · EXTERNAL / HUMANS", size=13, color=C_TERRA)
    s.card_with_icon(44, 148, 240, 74, "icon-human", "Business / Sponsors / SRE", "BMAD, Go/No-Go,\nPre-Prod UAT, Slack", stroke=C_TERRA)
    s.card_with_icon(44, 236, 240, 74, "k8s-ing-terra", "Ingress / SSO Gateway", "TLS + OIDC / RBAC\nZero-trust entry point", stroke=C_TERRA)
    s.card_with_icon(44, 324, 240, 78, "k8s-pod-blue", "Iris & Moshi (Pod)", "Voice Status Bridge\nBMAD ↔ Observability (RO)", stroke=C_BLUE)

    # -------------------------------------------------------------------------
    # LEFT MIDDLE: EXTERNAL CLOUD (VIA PYLOS ONLY)
    # -------------------------------------------------------------------------
    s.rect(30, 434, 268, 276, stroke=C_ORANGE, bg=C_ORANGE_BG, stroke_width=2, dashed=True)
    s.text(44, 446, "EXTERNAL CLOUD (VIA PYLOS)", size=13, color=C_ORANGE)
    s.card_with_icon(44, 472, 240, 78, "icon-cloud", "Cloud LLM APIs", "Gemini / Claude / OpenAI\nStandard ONLY (FinOps cap)", stroke=C_ORANGE)
    s.card_with_icon(44, 562, 240, 68, "icon-git", "GitHub / GitOps / CI", "PRs, Actions, ArgoCD\nDeterministic gates", stroke=C_ORANGE)
    s.rect(44, 642, 240, 54, stroke=C_ORANGE, bg=C_BG, stroke_width=1.5)
    s.text(56, 651, "Slack / Teams Gates", size=13, color=C_INK)
    s.text(56, 670, "Human-in-the-loop approvals", size=11.5, color=C_MUTED)

    # -------------------------------------------------------------------------
    # LEFT BOTTOM: SOVEREIGN GPU NODE (jo3-gpu)
    # -------------------------------------------------------------------------
    s.rect(30, 728, 268, 336, stroke=C_RED, bg=C_RED_BG, stroke_width=2.5)
    s.icon(248, 736, 38, "k8s-node-red")
    s.text(44, 742, "NODE: jo3-gpu (SOVEREIGN)", size=13, color=C_RED)
    s.card_with_icon(44, 782, 240, 84, "k8s-pod-red", "Ollama / vLLM (GPU Pod)", "2× Sovereign Local GPUs\nConfidential / PII / Core", stroke=C_RED)
    s.rect(44, 882, 240, 82, stroke=C_RED, bg=C_BG, stroke_width=1.5, dashed=True)
    s.text(44, 896, "0% Data Exfiltration", size=13.5, color=C_RED, align="center", width=240)
    s.text(44, 918, "All Sensitive namespace prompts\nstay 100% inside cluster jo3", size=11.5, color=C_MUTED, align="center", width=240)
    s.rect(44, 980, 240, 68, stroke=C_SLATE, bg=C_BG, stroke_width=1.5)
    s.text(56, 992, "GPU Metrics Exporter", size=13, color=C_INK)
    s.text(56, 1014, "VRAM, tok/s → OpenObserve", size=11.5, color=C_MUTED)

    # -------------------------------------------------------------------------
    # MAIN KUBERNETES CLUSTER BOUNDARY
    # -------------------------------------------------------------------------
    s.rect(332, 110, 1358, 954, stroke=C_K8S, bg=C_BG, stroke_width=2.5)
    s.text(350, 122, "KUBERNETES CLUSTER: jo3  (CNI + NetworkPolicies + RBAC + Kyverno)", size=14, color=C_K8S)

    # -------------------------------------------------------------------------
    # NAMESPACE 1: s9-control-plane
    # -------------------------------------------------------------------------
    s.rect(352, 152, 1318, 212, stroke=C_BLUE, bg=C_BLUE_BG, stroke_width=2, dashed=True)
    s.icon(362, 160, 34, "k8s-ns-blue")
    s.text(404, 166, "NAMESPACE: s9-control-plane  (Plane 1 — Governance, HR, AI Gateway & Memory)", size=13.5, color=C_BLUE)

    s.card_with_icon(368, 204, 246, 92, "k8s-deploy-blue", "Amaraki (Deploy)", "HR & Mission Orchestrator\nContracts, K8s Jobs / FaaS\nSlack Human Gates", stroke=C_BLUE)
    s.card_with_icon(628, 204, 246, 92, "k8s-cm-green", "Skills Factory (CM)", "Skill Builder & Calibration\nVersioned MCPs, Runbooks\nToken-Frugal Profiles", stroke=C_GREEN)
    s.card_with_icon(888, 204, 250, 92, "k8s-svc-orange", "Pylos (AI Gateway)", "Zero-Bypass LLM Router\nPII Guardrails, Virtual Keys\nFinOps Budget Caps", stroke=C_ORANGE)
    s.card_with_icon(1152, 204, 246, 92, "k8s-rbac-green", "Mnemosyne (RBAC)", "Enterprise Knowledge API\nStrict Upstream ACL/RBAC\nADRs & Business Rules", stroke=C_GREEN)
    s.card_with_icon(1412, 204, 242, 92, "k8s-deploy-blue", "Togusa (Deploy)", "PR & Planning Cockpit\nRisk-Based Review Policy\nHuman Approval UI", stroke=C_BLUE)

    s.rect(368, 310, 1286, 40, stroke=C_BLUE, bg=C_BG, stroke_width=1.2)
    s.text(
        368,
        321,
        "Control Plane Invariants:  100% Missions via Amaraki Contract  •  100% LLM Calls via Pylos (Virtual Key)  •  100% RAG Filtered by Mnemosyne ACL/RBAC",
        size=12,
        color=C_INK,
        align="center",
        width=1286,
    )

    # -------------------------------------------------------------------------
    # NAMESPACE 2A: s9-exec-standard
    # -------------------------------------------------------------------------
    s.rect(352, 388, 640, 272, stroke=C_GREEN, bg=C_GREEN_BG, stroke_width=2, dashed=True)
    s.icon(362, 396, 34, "k8s-ns-green")
    s.text(404, 402, "NAMESPACE: s9-exec-standard  (Plane 2 — Ephemeral Jobs / FaaS)", size=13, color=C_GREEN)

    s.card_with_icon(368, 442, 196, 82, "k8s-job-green", "antigravity-dev", "Feature Build & SIT\nHybrid (Pylos)", stroke=C_GREEN)
    s.card_with_icon(574, 442, 196, 82, "k8s-job-green", "antigravity-cli", "CI/CD & PR Maint.\nLinters + GitOps", stroke=C_GREEN)
    s.card_with_icon(780, 442, 196, 82, "k8s-pod-green", "Business Pods", "News, Google Watch\nExtensible Squad", stroke=C_GREEN)

    s.rect(368, 538, 342, 108, stroke=C_GREEN, bg=C_BG, stroke_width=1.5)
    s.text(380, 548, "Ephemeral Pod Anatomy (Destroyed post-Job)", size=12.5, color=C_GREEN)
    s.text(
        380,
        570,
        "• Mounted Skills (ConfigMap / MCP sidecar)\n• Ephemeral Vault Secret Lease (TTL = Job)\n• Pylos Virtual Key + FinOps Budget Cap\n• OTLP Telemetry Exporter → OpenObserve",
        size=11.5,
        color=C_MUTED,
    )
    s.card_with_icon(722, 538, 254, 108, "k8s-netpol-blue", "NetPol: Standard", "Egress ONLY to Pylos,\nMnemosyne, Vault & Git.\nCloud LLMs via Pylos cap.", stroke=C_BLUE)

    # -------------------------------------------------------------------------
    # NAMESPACE 2B: s9-exec-sensitive (ZERO EGRESS)
    # -------------------------------------------------------------------------
    s.rect(1014, 388, 656, 272, stroke=C_RED, bg=C_RED_BG, stroke_width=2.5, dashed=True)
    s.icon(1024, 396, 34, "k8s-ns-red")
    s.text(1066, 402, "NAMESPACE: s9-exec-sensitive  (Plane 2 — ZERO INTERNET EGRESS)", size=13, color=C_RED)

    s.card_with_icon(1030, 442, 200, 82, "k8s-job-red", "code-reviewer", "AppSec & ADR Audit\nStrict Local GPU", stroke=C_RED)
    s.card_with_icon(1242, 442, 200, 82, "k8s-job-red", "incident / diag", "SRE & K8s Pod Diag\nStrict Local GPU", stroke=C_RED)
    s.card_with_icon(1454, 442, 200, 82, "k8s-job-red", "sec / finops", "Trivy, CIS, Mail PII\nStrict Local GPU", stroke=C_RED)

    s.card_with_icon(1030, 538, 340, 108, "k8s-netpol-red", "NetPol: DENY ALL INTERNET", "Zero external egress enforced by CNI.\nInference routed strictly via Pylos →\nNode jo3-gpu (Ollama / vLLM).", stroke=C_RED)
    s.rect(1382, 538, 272, 108, stroke=C_RED, bg=C_BG, stroke_width=1.5)
    s.text(1394, 548, "Zero-Trust Pod Isolation", size=12.5, color=C_RED)
    s.text(
        1394,
        570,
        "• Read-only rootfs, non-root UID\n• Kyverno admission policies\n• Ephemeral Vault leases only\n• Immutable audit in Mnemosyne",
        size=11.5,
        color=C_MUTED,
    )

    # -------------------------------------------------------------------------
    # NAMESPACE 3: s9-data (4-DB HYBRID RAG STATEFULSETS)
    # -------------------------------------------------------------------------
    s.rect(352, 686, 640, 358, stroke=C_GREEN, bg=C_STONE, stroke_width=2, dashed=True)
    s.icon(362, 694, 34, "k8s-ns-green")
    s.text(404, 700, "NAMESPACE: s9-data  (4-DB Hybrid RAG · StatefulSets & PVs)", size=13, color=C_GREEN)

    s.card_with_icon(368, 742, 294, 114, "k8s-sts-blue", "Qdrant (Vector DB)", "DB 1 · Semantic Search\nDocs, ADRs, Runbooks,\nIncident Post-Mortems", stroke=C_BLUE)
    s.card_with_icon(682, 742, 294, 114, "k8s-sts-terra", "Knowledge Graph", "DB 2 · Enterprise Topology\nServices, Teams, Deps\n(Fed by Kusanagi probe)", stroke=C_TERRA)
    s.card_with_icon(368, 874, 294, 114, "k8s-sts-green", "PostgreSQL (SQL)", "DB 3 · Governance & Audit\nContracts, Competencies,\nFinOps & Immutable Logs", stroke=C_GREEN)
    s.card_with_icon(682, 874, 294, 114, "k8s-sts-orange", "Redis (Cache)", "DB 4 · Short-Term Memory\nSession State, Job Locks,\nRate Limiting per Key", stroke=C_ORANGE)

    s.rect(368, 1000, 608, 32, stroke=C_STONE_BORDER, bg=C_BG, stroke_width=1)
    s.text(368, 1008, "3 Separated Memories: Episodic (missions) • Decisional (ADRs) • Global Org Context", size=11.5, color=C_MUTED, align="center", width=608)

    # -------------------------------------------------------------------------
    # NAMESPACE 4: s9-observability-sre (PLANE 3)
    # -------------------------------------------------------------------------
    s.rect(1014, 686, 656, 358, stroke=C_SLATE, bg=C_SLATE_BG, stroke_width=2, dashed=True)
    s.icon(1024, 694, 34, "k8s-ns-slate")
    s.text(1066, 700, "NAMESPACE: s9-observability-sre  (Plane 3 — SRE, OTLP & Vault)", size=13, color=C_SLATE)

    s.card_with_icon(1030, 742, 304, 114, "k8s-deploy-green", "Kusanagi (Agentic SRE)", "Cluster Topology Probe\n/api/section9/status\n24/7 Bounded Remediation", stroke=C_GREEN)
    s.card_with_icon(1350, 742, 304, 114, "k8s-deploy-orange", "OpenObserve (OTLP)", "Traces, Token Usage, Costs\nantigravity_llm_usage,\ntool_calls & ai_code_metrics", stroke=C_ORANGE)
    s.card_with_icon(1030, 874, 304, 114, "k8s-secret-red", "Vault / OpenBao", "Dynamic Ephemeral Secrets\nShort-Lived Leases per Job\n0 Plaintext Secrets in Git", stroke=C_RED)

    s.rect(1350, 874, 304, 114, stroke=C_SLATE, bg=C_BG, stroke_width=1.5)
    s.text(1364, 886, "L&D & HR Scoring Loop", size=13, color=C_SLATE)
    s.text(
        1364,
        908,
        "• Correlates cost, latency & quality\n• Scores agent competencies\n• Triggers Skills Factory tuning\n• Feeds Iris / Moshi live status",
        size=11.5,
        color=C_MUTED,
    )

    s.rect(1030, 1000, 624, 32, stroke=C_STONE_BORDER, bg=C_BG, stroke_width=1)
    s.text(1030, 1008, "24/7 SRE Guardrails: Action ceilings • Human-in-the-loop on critical • Automated Post-Mortems", size=11.5, color=C_MUTED, align="center", width=624)

    # -------------------------------------------------------------------------
    # ARCHITECTURAL ARROWS
    # -------------------------------------------------------------------------
    # Humans -> Ingress -> Amaraki
    s.arrow([(164, 222), (164, 234)], stroke=C_TERRA, stroke_width=2)
    s.arrow([(284, 272), (366, 272)], stroke=C_TERRA, stroke_width=2, label="HTTPS / OIDC", label_offset=(-82, -22))

    # Amaraki -> Standard & Sensitive Jobs
    s.arrow([(470, 296), (470, 386)], stroke=C_BLUE, stroke_width=2, label="Spawns Job", label_offset=(6, -45))
    s.arrow([(520, 296), (520, 372), (1120, 372), (1120, 386)], stroke=C_RED, stroke_width=2)

    # Execution -> Pylos (Zero-Bypass)
    s.arrow([(940, 388), (940, 298)], stroke=C_ORANGE, stroke_width=2)
    s.arrow([(1070, 388), (1070, 366), (1040, 366), (1040, 298)], stroke=C_RED, stroke_width=2.5)

    # Pylos -> Cloud LLM (Standard) & Local GPU (Sensitive)
    s.arrow([(1012, 204), (1012, 138), (316, 138), (316, 510), (286, 510)], stroke=C_ORANGE, stroke_width=2, dashed=True)
    s.arrow([(984, 204), (984, 128), (308, 128), (308, 824), (286, 824)], stroke=C_RED, stroke_width=2.5)

    # Mnemosyne -> 4-DB Data
    s.arrow([(1275, 296), (1275, 378), (1002, 378), (1002, 672), (760, 672), (760, 684)], stroke=C_GREEN, stroke_width=2)

    # Kusanagi -> Knowledge Graph
    s.arrow([(1030, 799), (978, 799)], stroke=C_GREEN, stroke_width=2, dashed=True)

    # Exec -> OpenObserve & Vault
    s.arrow([(1260, 660), (1260, 674), (1500, 674), (1500, 740)], stroke=C_ORANGE, stroke_width=1.8, dashed=True)
    s.arrow([(1160, 660), (1160, 872)], stroke=C_RED, stroke_width=1.8, dashed=True)

    return s.to_dict()


def main() -> None:
    all_files = build_icon_files()

    sf_doc = build_excalidraw_software_factory(all_files)
    k8s_doc = build_excalidraw_k8s_technical(all_files)

    out_dir_docs = ROOT / "docs" / "architecture"
    out_dir_site = ROOT / "site" / "assets"
    out_dir_docs.mkdir(parents=True, exist_ok=True)
    out_dir_site.mkdir(parents=True, exist_ok=True)

    for fname, payload in (
        ("section9-software-factory.excalidraw", sf_doc),
        ("section9-k8s-technical.excalidraw", k8s_doc),
    ):
        raw = json.dumps(payload, indent=2, ensure_ascii=False)
        dst_docs = out_dir_docs / fname
        dst_site = out_dir_site / fname
        dst_docs.write_text(raw, encoding="utf-8")
        shutil.copy2(dst_docs, dst_site)
        print(
            f"Generated {dst_docs} ({len(payload['elements'])} elements, {len(payload['files'])} embedded icons)"
        )


if __name__ == "__main__":
    main()
