#!/usr/bin/env python3
"""
Generate Section 9 Architecture Diagrams:
1. Multi-tab native Draw.io file (.drawio) with official Kubernetes shapes (mxgraph.kubernetes.icon2):
   - Tab 1: Software Factory (SDLC & Governance — inspired by Atlas AI SDLC)
   - Tab 2: Technical Principle — Kubernetes & Pods Architecture (jo3 Cluster)
2. Crisp matching SVG exports for direct display on the Section 9 Portal (site/) and GitHub README.

Outputs:
  - docs/architecture/section9-architecture.drawio
  - site/assets/section9-architecture.drawio
  - docs/assets/arch_software_factory.svg
  - site/assets/arch_software_factory.svg
  - docs/assets/arch_k8s_technical.svg
  - site/assets/arch_k8s_technical.svg
"""

from __future__ import annotations

import html
import shutil
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


# ---------------------------------------------------------------------------
# Color Palette (aligned with Section 9 Warm Stone / Terracotta / Forest Green)
# ---------------------------------------------------------------------------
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

C_K8S_BLUE = "#326CE5"


# ===========================================================================
# PART 1: DRAW.IO (.drawio) XML BUILDER
# ===========================================================================
class DrawioPage:
    """Minimal, clean mxGraphModel builder for a single Draw.io diagram tab."""

    def __init__(self, page_id: str, name: str, width: int = 1600, height: int = 1040):
        self.page_id = page_id
        self.name = name
        self.width = width
        self.height = height
        self._counter = 10
        self.cells: list[str] = [
            '        <mxCell id="0" />',
            '        <mxCell id="1" parent="0" />',
        ]

    def _next_id(self, prefix: str = "c") -> str:
        self._counter += 1
        return f"{prefix}_{self._counter}"

    @staticmethod
    def _esc(val: str) -> str:
        return html.escape(val, quote=True)

    def box(
        self,
        x: int,
        y: int,
        w: int,
        h: int,
        label: str,
        *,
        fill: str = C_BG,
        stroke: str = C_STONE_BORDER,
        font_color: str = C_INK,
        font_size: int = 12,
        bold: bool = False,
        dashed: bool = False,
        rounded: bool = True,
        stroke_width: int = 2,
        align: str = "center",
        valign: str = "middle",
        spacing_top: int = 4,
        spacing_left: int = 8,
        parent: str = "1",
        cell_id: str | None = None,
    ) -> str:
        cid = cell_id or self._next_id("box")
        style_parts = [
            "rounded=1" if rounded else "rounded=0",
            "whiteSpace=wrap",
            "html=1",
            f"fillColor={fill}",
            f"strokeColor={stroke}",
            f"strokeWidth={stroke_width}",
            f"fontColor={font_color}",
            f"fontSize={font_size}",
            "fontFamily=Segoe UI",
            f"align={align}",
            f"verticalAlign={valign}",
            f"spacingTop={spacing_top}",
            f"spacingLeft={spacing_left}",
            "spacingRight=8",
            "spacingBottom=4",
        ]
        if bold:
            style_parts.append("fontStyle=1")
        if dashed:
            style_parts.append("dashed=1")
            style_parts.append("dashPattern=6 4")
        if rounded:
            style_parts.append("arcSize=8")

        style = ";".join(style_parts) + ";"
        self.cells.append(
            f'        <mxCell id="{cid}" value="{self._esc(label)}" style="{style}" vertex="1" parent="{parent}">'
            f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry" /></mxCell>'
        )
        return cid

    def k8s_icon(
        self,
        x: int,
        y: int,
        w: int,
        h: int,
        pr_icon: str,
        label: str = "",
        *,
        fill: str = C_K8S_BLUE,
        font_color: str = C_INK,
        font_size: int = 11,
        parent: str = "1",
        cell_id: str | None = None,
    ) -> str:
        """Official Draw.io Kubernetes icon (mxgraph.kubernetes.icon2)."""
        cid = cell_id or self._next_id("k8s")
        style = (
            f"aspect=fixed;sketch=0;html=1;dashed=0;whitespace=wrap;"
            f"verticalLabelPosition=bottom;verticalAlign=top;fillColor={fill};"
            f"strokeColor=#ffffff;fontColor={font_color};fontSize={font_size};"
            f"fontFamily=Segoe UI;fontStyle=1;"
            f"shape=mxgraph.kubernetes.icon2;kubernetesLabel=1;prIcon={pr_icon};"
        )
        self.cells.append(
            f'        <mxCell id="{cid}" value="{self._esc(label)}" style="{style}" vertex="1" parent="{parent}">'
            f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry" /></mxCell>'
        )
        return cid

    def pod_card(
        self,
        x: int,
        y: int,
        w: int,
        h: int,
        pr_icon: str,
        title: str,
        subtitle: str,
        *,
        badge: str = "",
        fill: str = C_BG,
        stroke: str = C_BLUE,
        icon_fill: str = C_K8S_BLUE,
        parent: str = "1",
        cell_id: str | None = None,
    ) -> str:
        """Composite Kubernetes Pod/Workload card with official K8s icon on the left."""
        badge_html = (
            f' <span style="font-size:10px;color:{stroke};font-family:Consolas,monospace;">[{badge}]</span>'
            if badge
            else ""
        )
        label = (
            f'<div style="text-align:left;padding-left:44px;">'
            f'<b style="font-size:12px;color:{C_INK};">{title}</b>{badge_html}<br/>'
            f'<span style="font-size:10.5px;color:{C_MUTED};">{subtitle}</span>'
            f"</div>"
        )
        cid = self.box(
            x,
            y,
            w,
            h,
            label,
            fill=fill,
            stroke=stroke,
            stroke_width=1.5,
            align="left",
            valign="middle",
            spacing_left=6,
            parent=parent,
            cell_id=cell_id,
        )
        # Overlay official Kubernetes icon inside the card (non-labeled)
        self.k8s_icon(
            x + 10,
            y + (h - 34) // 2,
            34,
            34,
            pr_icon,
            label="",
            fill=icon_fill,
            parent=parent,
        )
        return cid

    def edge(
        self,
        source: str,
        target: str,
        label: str = "",
        *,
        stroke: str = C_SLATE,
        stroke_width: int = 2,
        dashed: bool = False,
        waypoints: list[tuple[int, int]] | None = None,
        exit_xy: tuple[float, float] | None = None,
        entry_xy: tuple[float, float] | None = None,
        label_bg: str = C_BG,
    ) -> str:
        cid = self._next_id("edge")
        style_parts = [
            "edgeStyle=orthogonalEdgeStyle",
            "rounded=1",
            "orthogonalLoop=1",
            "jettySize=auto",
            "html=1",
            f"strokeColor={stroke}",
            f"strokeWidth={stroke_width}",
            f"fontColor={stroke}",
            "fontSize=10.5",
            "fontFamily=Segoe UI",
            "fontStyle=1",
            f"labelBackgroundColor={label_bg}",
            "endArrow=block",
            "endFill=1",
        ]
        if dashed:
            style_parts.append("dashed=1")
            style_parts.append("dashPattern=6 4")
        if exit_xy:
            style_parts.append(f"exitX={exit_xy[0]};exitY={exit_xy[1]};exitDx=0;exitDy=0")
        if entry_xy:
            style_parts.append(f"entryX={entry_xy[0]};entryY={entry_xy[1]};entryDx=0;entryDy=0")

        style = ";".join(style_parts) + ";"
        pts_xml = ""
        if waypoints:
            pts = "".join(f'<mxPoint x="{px}" y="{py}" />' for px, py in waypoints)
            pts_xml = f'<Array as="points">{pts}</Array>'

        self.cells.append(
            f'        <mxCell id="{cid}" value="{self._esc(label)}" style="{style}" edge="1" parent="1" source="{source}" target="{target}">'
            f'<mxGeometry relative="1" as="geometry">{pts_xml}</mxGeometry></mxCell>'
        )
        return cid

    def to_xml(self) -> str:
        cells_str = "\n".join(self.cells)
        return f"""  <diagram id="{self.page_id}" name="{self._esc(self.name)}">
    <mxGraphModel dx="1422" dy="794" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="{self.width}" pageHeight="{self.height}" math="0" shadow="0">
      <root>
{cells_str}
      </root>
    </mxGraphModel>
  </diagram>"""


def build_drawio_software_factory() -> DrawioPage:
    """Tab 1: Software Factory (SDLC & Governance — inspired by Atlas AI SDLC)."""
    p = DrawioPage("s9-software-factory", "1. Software Factory (BMAD → Run 24/7)", 1600, 980)

    # Background canvas header
    p.box(
        30,
        20,
        1540,
        74,
        (
            '<b style="font-size:20px;color:#26221F;">SECTION 9 — AGENTIC SOFTWARE FACTORY (SDLC &amp; GOVERNANCE)</b><br/>'
            '<span style="font-size:12.5px;color:#524A43;">Inspired by Atlas AI SDLC (sdlc.edebost.com) • '
            'From BMAD Discovery to 24/7 Agentic SRE with Human Checkpoints, Ephemeral Sandboxes &amp; 0% PII Exfiltration</span>'
        ),
        fill=C_STONE,
        stroke=C_STONE_BORDER,
        stroke_width=1.5,
    )

    # Human Governance Strip (Plane 0)
    p.box(
        30,
        112,
        1540,
        72,
        (
            '<b style="font-size:13px;color:#943E20;">PLANE 0 — HUMAN GOVERNANCE &amp; USER CONTEXT (DECISION AUTHORITY)</b><br/>'
            '<span style="font-size:11.5px;color:#524A43;">Humans own business intent, explicit Go/No-Go arbitration, Pre-Prod UAT &amp; direct voice status queries '
            '(<b>Iris / Moshi</b>) — never bypassed by agents.</span>'
        ),
        fill=C_TERRA_BG,
        stroke=C_TERRA,
        stroke_width=2,
        align="left",
        spacing_left=16,
    )

    # 5 SDLC Stages (Atlas AI SDLC pattern: Intake -> Frame -> Build -> Verify -> Ship & Follow-up)
    stages = [
        (
            "s1",
            30,
            C_ORANGE,
            C_ORANGE_BG,
            "1. INTAKE &amp; DISCOVERY",
            "BMAD Method + Signals",
            [
                ("BMAD Interview", "Human + BMAD AI + Client<br/>Needs, invariants, business rules"),
                ("Signals &amp; Triage", "Tickets, alerts, PRs, Iris/Moshi<br/>Direct voice status queries"),
                ("Enterprise Context", "Mnemosyne 4-DB RAG (ACL)<br/>ADRs, policies, domain rules"),
            ],
            "Output: Structured Spec &amp; Criteria",
        ),
        (
            "s2",
            342,
            C_TERRA,
            C_TERRA_BG,
            "2. FRAME &amp; ARBITRATE",
            "Planning &amp; Executive Gate",
            [
                ("Impact &amp; FinOps Study", "Arch, AppSec &amp; FinOps agents<br/>Costs, Terraform, risk matrix"),
                ("Executive Go / No-Go", "Sponsor / Architecture Board<br/>Decision deck &amp; locked scope"),
                ("Mission Contract", "Amaraki (Talent Broker)<br/>ACL, budget cap, Skills Factory"),
            ],
            "Gate: Explicit Human Sign-Off",
        ),
        (
            "s3",
            654,
            C_GREEN,
            C_GREEN_BG,
            "3. BUILD (SANDBOX)",
            "Ephemeral K8s / FaaS Jobs",
            [
                ("Isolated Namespaces", "Standard vs Sensitive (Zero-Egress)<br/>NetworkPolicies + ephemeral Vault"),
                ("Extensible Squad", "Dev, QA, AppSec, Business Agents<br/>Right-sized frugal Skills injected"),
                ("Sovereign AI Gateway", "Pylos LLM Router (0% PII leak)<br/>Local GPU (Ollama/vLLM) or Cloud"),
            ],
            "Output: Code, Tests, Manifests, PR",
        ),
        (
            "s4",
            966,
            C_BLUE,
            C_BLUE_BG,
            "4. VERIFY &amp; REVIEW",
            "Deterministic Gates &amp; UAT",
            [
                ("Deterministic CI / SIT", "Unit/SIT tests, linters, Trivy/CIS<br/>Any failure loops back to Build"),
                ("Review Policy (Togusa)", "Risk-based PR cockpit<br/>Code Reviewer + Human approval"),
                ("Pre-Prod UAT", "Key Users + Decision-Maker<br/>Functional &amp; UX validation"),
            ],
            "Gate: Verified + Pre-Prod Approved",
        ),
        (
            "s5",
            1278,
            C_SLATE,
            C_SLATE_BG,
            "5. SHIP &amp; 24/7 RUN",
            "Planned SRE &amp; Closed Loop",
            [
                ("Planned SRE Cutover", "Canary / Blue-Green release<br/>Runbook &amp; instant rollback ready"),
                ("24/7 Agentic SRE", "Kusanagi + Incident Responder<br/>Bounded auto-remediation"),
                ("Post-Mortem &amp; L&amp;D", "New SIT tests, skill updates<br/>Feeds back into BMAD &amp; RAG"),
            ],
            "Output: Resilient Prod + Learning",
        ),
    ]

    stage_ids: list[str] = []
    for sid, sx, color, bg, title, sub, items, footer in stages:
        # Stage container
        box_id = p.box(
            sx,
            210,
            292,
            406,
            f'<b style="font-size:13px;color:{color};">{title}</b><br/><span style="font-size:11px;color:{C_MUTED};">{sub}</span>',
            fill=bg,
            stroke=color,
            stroke_width=2,
            valign="top",
            spacing_top=10,
            cell_id=sid,
        )
        stage_ids.append(box_id)

        # 3 inner cards
        for idx, (it_title, it_desc) in enumerate(items):
            iy = 266 + idx * 92
            p.box(
                sx + 14,
                iy,
                264,
                80,
                f'<b style="font-size:11.5px;color:{C_INK};">{it_title}</b><br/><span style="font-size:10.5px;color:{C_MUTED};">{it_desc}</span>',
                fill=C_BG,
                stroke=color,
                stroke_width=1.2,
                align="left",
                spacing_left=10,
            )

        # Footer pill
        p.box(
            sx + 14,
            554,
            264,
            44,
            f'<b style="font-size:11px;color:{color};">{footer}</b>',
            fill=C_BG,
            stroke=color,
            stroke_width=1.5,
            dashed=True,
        )

    # Forward arrows between stages
    for i in range(len(stage_ids) - 1):
        p.edge(
            stage_ids[i],
            stage_ids[i + 1],
            "",
            stroke=C_INK,
            stroke_width=2.5,
            exit_xy=(1, 0.5),
            entry_xy=(0, 0.5),
        )

    # Verify -> Build feedback loop (failed check returns to agent)
    p.edge(
        "s4",
        "s3",
        "Failed check → auto-fix loop",
        stroke=C_RED,
        stroke_width=2,
        dashed=True,
        exit_xy=(0.25, 1),
        entry_xy=(0.75, 1),
        waypoints=[(1039, 648), (873, 648)],
    )

    # Cross-cutting foundation bands ("Across the Chain" from Atlas AI SDLC)
    cross_bands = [
        (
            "band_setup",
            678,
            C_BLUE,
            C_BLUE_BG,
            "SHARED SETUP &amp; FACTORY-AS-CODE (CONTROL PLANE)",
            "Versioned agent definitions, Skills Factory (frugal calibration), Amaraki mission contracts, Pylos AI Gateway routing rules, Mnemosyne ACL/RBAC &amp; Vault ephemeral leases.",
        ),
        (
            "band_trace",
            764,
            C_ORANGE,
            C_ORANGE_BG,
            "TRACEABILITY, SECURITY &amp; FINOPS (OPENOBSERVE OTLP)",
            "Every run correlated by mission ID: OTLP traces, LLM token usage &amp; FinOps cost per task (antigravity_llm_usage), tool latency (antigravity_tool_calls), test/lint metrics (ai_code_metrics).",
        ),
        (
            "band_improve",
            850,
            C_GREEN,
            C_GREEN_BG,
            "CLOSED-LOOP CONTINUOUS IMPROVEMENT (POST-MORTEM &amp; L&amp;D)",
            "Production incidents (Kusanagi) &amp; PR review findings enrich Mnemosyne ADRs, generate new deterministic SIT tests, update Skills Factory &amp; score agent competencies.",
        ),
    ]
    for bid, by, color, bg, btitle, bdesc in cross_bands:
        p.box(
            30,
            by,
            1540,
            70,
            f'<b style="font-size:12.5px;color:{color};">{btitle}</b><br/><span style="font-size:11.5px;color:{C_INK};">{bdesc}</span>',
            fill=bg,
            stroke=color,
            stroke_width=2,
            align="left",
            spacing_left=16,
            cell_id=bid,
        )

    # Closed loop arrow from Ship & Run back to Intake via Improvement band
    p.edge(
        "s5",
        "band_improve",
        "Closed-loop telemetry &amp; incidents",
        stroke=C_GREEN,
        stroke_width=2,
        dashed=True,
        exit_xy=(0.85, 1),
        entry_xy=(0.95, 0),
        waypoints=[(1526, 850)],
    )
    p.edge(
        "band_improve",
        "s1",
        "New intent / rules",
        stroke=C_GREEN,
        stroke_width=2,
        dashed=True,
        exit_xy=(0.05, 0),
        entry_xy=(0.15, 1),
        waypoints=[(74, 650)],
    )

    return p


def build_drawio_k8s_technical() -> DrawioPage:
    """Tab 2: Technical Principle — Kubernetes & Pods Architecture (jo3 Cluster)."""
    p = DrawioPage("s9-k8s-technical", "2. Technical Principle (Kubernetes & Pods)", 1720, 1120)

    # Header
    p.box(
        30,
        20,
        1660,
        68,
        (
            '<b style="font-size:20px;color:#26221F;">SECTION 9 — TECHNICAL PRINCIPLE: KUBERNETES &amp; PODS ARCHITECTURE (CLUSTER jo3)</b><br/>'
            '<span style="font-size:12.5px;color:#524A43;">Strict Namespace Isolation (Standard vs Sensitive Zero-Egress) • '
            'Ephemeral K8s Jobs / FaaS Pods • Sovereign Local GPU Node • 4-DB Hybrid RAG • Zero-Bypass AI Gateway</span>'
        ),
        fill=C_STONE,
        stroke=C_STONE_BORDER,
        stroke_width=1.5,
    )

    # =========================================================================
    # LEFT COLUMN: EXTERNAL USERS & INGRESS (PLANE 0)
    # =========================================================================
    p.box(
        30,
        108,
        250,
        320,
        '<b style="font-size:12.5px;color:#943E20;">PLANE 0 · EXTERNAL / HUMANS</b>',
        fill=C_TERRA_BG,
        stroke=C_TERRA,
        stroke_width=2,
        valign="top",
        spacing_top=8,
        cell_id="ext_zone",
    )
    user_bmad = p.box(
        48,
        148,
        214,
        64,
        '<b>Business / Sponsors / SRE</b><br/><span style="font-size:10.5px;color:#524A43;">BMAD Interviews, Go/No-Go,<br/>Pre-Prod UAT, Slack Gates</span>',
        fill=C_BG,
        stroke=C_TERRA,
        stroke_width=1.5,
        cell_id="ext_humans",
    )
    ing_pod = p.pod_card(
        48,
        232,
        214,
        66,
        "ing",
        "Ingress / SSO Gateway",
        "TLS + OIDC / RBAC auth",
        badge="Ing",
        stroke=C_TERRA,
        icon_fill=C_TERRA,
        cell_id="k8s_ing",
    )
    iris_pod = p.pod_card(
        48,
        318,
        214,
        88,
        "pod",
        "Iris &amp; Moshi",
        "Direct Voice Status Bridge<br/>BMAD ↔ Observability (RO)",
        badge="Pod",
        stroke=C_BLUE,
        icon_fill=C_BLUE,
        cell_id="pod_iris",
    )

    # =========================================================================
    # LEFT BOTTOM: EXTERNAL CLOUD SERVICES (CONTROLLED EGRESS ONLY)
    # =========================================================================
    p.box(
        30,
        452,
        250,
        290,
        '<b style="font-size:12.5px;color:#94430E;">EXTERNAL CLOUD (VIA PYLOS)</b>',
        fill=C_ORANGE_BG,
        stroke=C_ORANGE,
        stroke_width=2,
        dashed=True,
        valign="top",
        spacing_top=8,
        cell_id="ext_cloud",
    )
    cloud_llm = p.box(
        48,
        494,
        214,
        74,
        '<b>Cloud LLM APIs</b><br/><span style="font-size:10.5px;color:#524A43;">Gemini / Claude / OpenAI<br/>Standard &amp; Public workloads ONLY<br/>FinOps budget caps enforced</span>',
        fill=C_BG,
        stroke=C_ORANGE,
        stroke_width=1.5,
        cell_id="cloud_llm",
    )
    cloud_git = p.box(
        48,
        584,
        214,
        64,
        '<b>GitHub / GitOps / CI</b><br/><span style="font-size:10.5px;color:#524A43;">PRs, Issues, Actions, ArgoCD<br/>Deterministic merge gates</span>',
        fill=C_BG,
        stroke=C_ORANGE,
        stroke_width=1.5,
        cell_id="cloud_git",
    )
    cloud_slack = p.box(
        48,
        662,
        214,
        60,
        '<b>Slack / Teams Gates</b><br/><span style="font-size:10.5px;color:#524A43;">Human-in-the-loop approvals</span>',
        fill=C_BG,
        stroke=C_ORANGE,
        stroke_width=1.5,
        cell_id="cloud_slack",
    )

    # =========================================================================
    # LEFT VERY BOTTOM: SOVEREIGN GPU NODE (ON-PREM / jo3-gpu)
    # =========================================================================
    p.box(
        30,
        766,
        250,
        320,
        '<b style="font-size:12.5px;color:#8F2223;">NODE: jo3-gpu (SOVEREIGN)</b>',
        fill=C_RED_BG,
        stroke=C_RED,
        stroke_width=2.5,
        valign="top",
        spacing_top=8,
        cell_id="node_gpu",
    )
    p.k8s_icon(234, 774, 34, 34, "node", "", fill=C_RED)
    ollama_pod = p.pod_card(
        48,
        822,
        214,
        84,
        "pod",
        "Ollama / vLLM",
        "2× Sovereign Local GPUs<br/>Confidential / PII / Core Code",
        badge="GPU Pod",
        stroke=C_RED,
        icon_fill=C_RED,
        cell_id="pod_gpu",
    )
    p.box(
        48,
        926,
        214,
        72,
        '<b style="color:#8F2223;">0% Data Exfiltration</b><br/><span style="font-size:10.5px;color:#524A43;">All Sensitive namespace prompts<br/>stay 100% inside cluster jo3</span>',
        fill=C_BG,
        stroke=C_RED,
        stroke_width=1.5,
        dashed=True,
    )
    p.box(
        48,
        1010,
        214,
        58,
        '<b>GPU Metrics Exporter</b><br/><span style="font-size:10.5px;color:#524A43;">VRAM, tok/s → OpenObserve</span>',
        fill=C_BG,
        stroke=C_SLATE,
        stroke_width=1.2,
    )

    # =========================================================================
    # MAIN CLUSTER BOUNDARY: KUBERNETES CLUSTER jo3
    # =========================================================================
    p.box(
        310,
        108,
        1380,
        978,
        '<b style="font-size:13.5px;color:#326CE5;">KUBERNETES CLUSTER: jo3 (CNI + NetworkPolicies + RBAC + Kyverno)</b>',
        fill=C_BG,
        stroke=C_K8S_BLUE,
        stroke_width=2.5,
        valign="top",
        align="left",
        spacing_top=10,
        spacing_left=16,
        cell_id="k8s_cluster",
    )

    # -------------------------------------------------------------------------
    # NAMESPACE 1: s9-control-plane (PLANE 1)
    # -------------------------------------------------------------------------
    p.box(
        334,
        152,
        1332,
        228,
        '<b style="font-size:12.5px;color:#224C72;">NAMESPACE: s9-control-plane  (Plane 1 — Governance, HR, AI Gateway &amp; Memory)</b>',
        fill=C_BLUE_BG,
        stroke=C_BLUE,
        stroke_width=2,
        dashed=True,
        valign="top",
        align="left",
        spacing_top=8,
        spacing_left=44,
        cell_id="ns_control",
    )
    p.k8s_icon(342, 156, 28, 28, "ns", "", fill=C_BLUE)

    pod_amaraki = p.pod_card(
        354,
        196,
        244,
        96,
        "deploy",
        "Amaraki",
        "HR &amp; Mission Orchestrator<br/>Contracts, K8s Jobs/FaaS,<br/>Slack Human Gates",
        badge="Deploy",
        stroke=C_BLUE,
        cell_id="pod_amaraki",
    )
    pod_skills = p.pod_card(
        616,
        196,
        244,
        96,
        "cm",
        "Skills Factory",
        "Skill Builder &amp; Calibration<br/>Versioned MCPs, Runbooks,<br/>Token-Frugal Profiles",
        badge="CM/Git",
        stroke=C_GREEN,
        icon_fill=C_GREEN,
        cell_id="pod_skills",
    )
    pod_pylos = p.pod_card(
        878,
        196,
        252,
        96,
        "svc",
        "Pylos (AI Gateway)",
        "Zero-Bypass LLM Router<br/>PII Guardrails, Virtual Keys,<br/>FinOps Budget Caps",
        badge="Svc/Pod",
        stroke=C_ORANGE,
        icon_fill=C_ORANGE,
        cell_id="pod_pylos",
    )
    pod_mnemo = p.pod_card(
        1148,
        196,
        244,
        96,
        "c_role",
        "Mnemosyne",
        "Enterprise Knowledge API<br/>Strict Upstream ACL/RBAC<br/>ADRs &amp; Business Rules",
        badge="Deploy",
        stroke=C_GREEN,
        icon_fill=C_GREEN,
        cell_id="pod_mnemo",
    )
    pod_togusa = p.pod_card(
        1410,
        196,
        236,
        96,
        "deploy",
        "Togusa",
        "PR, Issue &amp; Planning Cockpit<br/>Risk-Based Review Policy<br/>Human Approval UI",
        badge="Deploy",
        stroke=C_BLUE,
        cell_id="pod_togusa",
    )

    p.box(
        354,
        310,
        1292,
        52,
        (
            '<b style="color:#224C72;">Control Plane Invariants:</b> '
            '100% of agent missions start from an <b>Amaraki Contract</b> • '
            '100% of LLM calls transit through <b>Pylos</b> (ephemeral virtual key) • '
            '100% of RAG queries filtered by <b>Mnemosyne ACL/RBAC</b>'
        ),
        fill=C_BG,
        stroke=C_BLUE,
        stroke_width=1.2,
    )

    # -------------------------------------------------------------------------
    # NAMESPACE 2A: s9-exec-standard (PLANE 2 — STANDARD EXECUTION)
    # -------------------------------------------------------------------------
    p.box(
        334,
        404,
        640,
        274,
        '<b style="font-size:12.5px;color:#1A5240;">NAMESPACE: s9-exec-standard  (Plane 2 — Ephemeral Jobs / FaaS · Standard)</b>',
        fill=C_GREEN_BG,
        stroke=C_GREEN,
        stroke_width=2,
        dashed=True,
        valign="top",
        align="left",
        spacing_top=8,
        spacing_left=44,
        cell_id="ns_std",
    )
    p.k8s_icon(342, 408, 28, 28, "ns", "", fill=C_GREEN)

    p.pod_card(
        354,
        448,
        192,
        82,
        "job",
        "antigravity-dev",
        "Feature Build &amp; SIT<br/>Hybrid Route (Pylos)",
        badge="Job",
        stroke=C_GREEN,
        icon_fill=C_GREEN,
        cell_id="job_dev",
    )
    p.pod_card(
        560,
        448,
        192,
        82,
        "job",
        "antigravity-cli / pr",
        "CI/CD &amp; PR Maint.<br/>Linters + GitOps",
        badge="Job",
        stroke=C_GREEN,
        icon_fill=C_GREEN,
        cell_id="job_cli",
    )
    p.pod_card(
        766,
        448,
        192,
        82,
        "pod",
        "Business / Watch",
        "News, Worker Google,<br/>Extensible Domain Pods",
        badge="FaaS",
        stroke=C_GREEN,
        icon_fill=C_GREEN,
        cell_id="job_biz",
    )

    # Pod anatomy + NetworkPolicy in Standard
    p.box(
        354,
        544,
        350,
        116,
        (
            '<b style="color:#1A5240;">Ephemeral Pod Anatomy (Destroyed post-Job)</b><br/>'
            '<span style="font-size:10.5px;color:#524A43;">'
            '• Mounted Skills (ConfigMap / MCP sidecar)<br/>'
            '• Ephemeral Vault Secret Lease (TTL = Job)<br/>'
            '• Pylos Virtual Key + FinOps Cap<br/>'
            '• OTLP Telemetry Exporter → OpenObserve</span>'
        ),
        fill=C_BG,
        stroke=C_GREEN,
        stroke_width=1.2,
        align="left",
        spacing_left=10,
    )
    p.pod_card(
        718,
        544,
        240,
        116,
        "netpol",
        "NetworkPolicy: Standard",
        "Egress ONLY to Pylos,<br/>Mnemosyne, Vault &amp; Git.<br/>Cloud LLMs via Pylos cap.",
        badge="NetPol",
        stroke=C_BLUE,
        icon_fill=C_BLUE,
        cell_id="netpol_std",
    )

    # -------------------------------------------------------------------------
    # NAMESPACE 2B: s9-exec-sensitive (PLANE 2 — ZERO-EGRESS EXECUTION)
    # -------------------------------------------------------------------------
    p.box(
        998,
        404,
        668,
        274,
        '<b style="font-size:12.5px;color:#8F2223;">NAMESPACE: s9-exec-sensitive  (Plane 2 — Ephemeral Jobs · ZERO INTERNET EGRESS)</b>',
        fill=C_RED_BG,
        stroke=C_RED,
        stroke_width=2.5,
        dashed=True,
        valign="top",
        align="left",
        spacing_top=8,
        spacing_left=44,
        cell_id="ns_sens",
    )
    p.k8s_icon(1006, 408, 28, 28, "ns", "", fill=C_RED)

    p.pod_card(
        1018,
        448,
        202,
        82,
        "job",
        "code-reviewer",
        "AppSec &amp; ADR Audit<br/>Strict Local GPU",
        badge="Job",
        stroke=C_RED,
        icon_fill=C_RED,
        cell_id="job_rev",
    )
    p.pod_card(
        1234,
        448,
        202,
        82,
        "job",
        "incident / k8s-diag",
        "SRE Triage &amp; Pod Diag<br/>Strict Local GPU",
        badge="Job",
        stroke=C_RED,
        icon_fill=C_RED,
        cell_id="job_sre",
    )
    p.pod_card(
        1450,
        448,
        198,
        82,
        "job",
        "sec-posture / finops",
        "Trivy, CIS, Mail PII,<br/>FinOps Controller",
        badge="Job",
        stroke=C_RED,
        icon_fill=C_RED,
        cell_id="job_sec",
    )

    p.pod_card(
        1018,
        544,
        340,
        116,
        "netpol",
        "NetworkPolicy: DENY ALL INTERNET",
        "Zero external egress enforced by CNI.<br/>Inference strictly routed via Pylos →<br/>Node jo3-gpu (Ollama / vLLM).",
        badge="ZERO-EGRESS",
        stroke=C_RED,
        icon_fill=C_RED,
        cell_id="netpol_sens",
    )
    p.box(
        1372,
        544,
        276,
        116,
        (
            '<b style="color:#8F2223;">Zero-Trust Isolation</b><br/>'
            '<span style="font-size:10.5px;color:#524A43;">'
            '• Read-only rootfs, non-root UID<br/>'
            '• Kyverno admission policies<br/>'
            '• Short-lived Vault leases only<br/>'
            '• Immutable audit in Mnemosyne</span>'
        ),
        fill=C_BG,
        stroke=C_RED,
        stroke_width=1.2,
        align="left",
        spacing_left=10,
    )

    # -------------------------------------------------------------------------
    # NAMESPACE 3: s9-data (4-DATABASE HYBRID RAG STATEFULSETS)
    # -------------------------------------------------------------------------
    p.box(
        334,
        704,
        640,
        358,
        '<b style="font-size:12.5px;color:#1A5240;">NAMESPACE: s9-data  (4-Database Hybrid RAG · StatefulSets &amp; PVs)</b>',
        fill=C_STONE,
        stroke=C_GREEN,
        stroke_width=2,
        dashed=True,
        valign="top",
        align="left",
        spacing_top=8,
        spacing_left=44,
        cell_id="ns_data",
    )
    p.k8s_icon(342, 708, 28, 28, "ns", "", fill=C_GREEN)

    p.pod_card(
        354,
        754,
        292,
        116,
        "sts",
        "Qdrant (Vector DB)",
        "DB 1 · Semantic Search<br/>Docs, ADRs, Runbooks,<br/>Incident Post-Mortems",
        badge="Sts + PV",
        stroke=C_BLUE,
        icon_fill=C_BLUE,
        cell_id="sts_qdrant",
    )
    p.pod_card(
        662,
        754,
        292,
        116,
        "sts",
        "Knowledge Graph",
        "DB 2 · Enterprise Topology<br/>Services, Teams, Deps<br/>(Fed by Kusanagi probe)",
        badge="Sts + PV",
        stroke=C_TERRA,
        icon_fill=C_TERRA,
        cell_id="sts_graph",
    )
    p.pod_card(
        354,
        890,
        292,
        116,
        "sts",
        "PostgreSQL (SQL)",
        "DB 3 · Governance &amp; Audit<br/>Contracts, Competencies,<br/>FinOps &amp; Immutable Logs",
        badge="Sts + PV",
        stroke=C_GREEN,
        icon_fill=C_GREEN,
        cell_id="sts_pg",
    )
    p.pod_card(
        662,
        890,
        292,
        116,
        "sts",
        "Redis (Short-Term Cache)",
        "DB 4 · Active Context<br/>Session State, Job Locks,<br/>Rate Limiting per Key",
        badge="Sts",
        stroke=C_ORANGE,
        icon_fill=C_ORANGE,
        cell_id="sts_redis",
    )

    p.box(
        354,
        1018,
        600,
        32,
        '<span style="font-size:10.5px;color:#524A43;"><b>3 Separated Memories:</b> Episodic (missions/incidents) • Decisional (ADRs) • Global Organization Context</span>',
        fill=C_BG,
        stroke=C_STONE_BORDER,
        stroke_width=1,
    )

    # -------------------------------------------------------------------------
    # NAMESPACE 4: s9-observability-sre (PLANE 3 — OPS, OTLP & VAULT)
    # -------------------------------------------------------------------------
    p.box(
        998,
        704,
        668,
        358,
        '<b style="font-size:12.5px;color:#4A525A;">NAMESPACE: s9-observability-sre  (Plane 3 — 24/7 SRE, OTLP &amp; Zero-Trust Vault)</b>',
        fill=C_SLATE_BG,
        stroke=C_SLATE,
        stroke_width=2,
        dashed=True,
        valign="top",
        align="left",
        spacing_top=8,
        spacing_left=44,
        cell_id="ns_obs",
    )
    p.k8s_icon(1006, 708, 28, 28, "ns", "", fill=C_SLATE)

    pod_kusanagi = p.pod_card(
        1018,
        754,
        308,
        116,
        "deploy",
        "Kusanagi (Agentic SRE)",
        "Cluster Topology Probe<br/>/api/section9/status<br/>Bounded 24/7 Auto-Remediation",
        badge="Deploy",
        stroke=C_GREEN,
        icon_fill=C_GREEN,
        cell_id="pod_kusanagi",
    )
    pod_o2 = p.pod_card(
        1342,
        754,
        306,
        116,
        "deploy",
        "OpenObserve (OTLP)",
        "Traces, antigravity_llm_usage,<br/>antigravity_tool_calls,<br/>ai_code_metrics &amp; FinOps",
        badge="OTLP",
        stroke=C_ORANGE,
        icon_fill=C_ORANGE,
        cell_id="pod_o2",
    )
    pod_vault = p.pod_card(
        1018,
        890,
        308,
        116,
        "secret",
        "Vault / OpenBao",
        "Dynamic Ephemeral Secrets<br/>Short-Lived Leases per Job<br/>0 Plaintext Secrets in Git",
        badge="Zero-Trust",
        stroke=C_RED,
        icon_fill=C_RED,
        cell_id="pod_vault",
    )
    p.box(
        1342,
        890,
        306,
        116,
        (
            '<b style="color:#4A525A;">L&amp;D &amp; HR Scoring Loop</b><br/>'
            '<span style="font-size:10.5px;color:#524A43;">'
            '• Correlates cost, latency &amp; quality<br/>'
            '• Scores agent competencies<br/>'
            '• Triggers Skills Factory tuning<br/>'
            '• Feeds Iris/Moshi live status</span>'
        ),
        fill=C_BG,
        stroke=C_SLATE,
        stroke_width=1.2,
        align="left",
        spacing_left=10,
        cell_id="box_ld",
    )
    p.box(
        1018,
        1018,
        630,
        32,
        '<span style="font-size:10.5px;color:#524A43;"><b>24/7 SRE Guardrails:</b> Action ceilings • Human-in-the-loop on critical actions • Automated Post-Mortem PRs</span>',
        fill=C_BG,
        stroke=C_STONE_BORDER,
        stroke_width=1,
    )

    # =========================================================================
    # ARCHITECTURAL CONNECTORS (FLOWS)
    # =========================================================================
    # Humans -> Ingress -> Control Plane
    p.edge(user_bmad, ing_pod, "HTTPS / OIDC", stroke=C_TERRA)
    p.edge(ing_pod, pod_amaraki, "BMAD / Missions", stroke=C_TERRA, exit_xy=(1, 0.5), entry_xy=(0, 0.5))
    p.edge(iris_pod, pod_o2, "RO Status Query", stroke=C_BLUE, dashed=True, exit_xy=(1, 0.5), entry_xy=(0.5, 1), waypoints=[(296, 362), (296, 1098), (1495, 1098)])

    # Amaraki -> Skills & Jobs
    p.edge(pod_amaraki, pod_skills, "Injects", stroke=C_GREEN, exit_xy=(1, 0.5), entry_xy=(0, 0.5))
    p.edge(pod_amaraki, "ns_std", "Spawns Job", stroke=C_BLUE, exit_xy=(0.5, 1), entry_xy=(0.2, 0))
    p.edge(pod_amaraki, "ns_sens", "Spawns Sensitive Job", stroke=C_RED, exit_xy=(0.8, 1), entry_xy=(0.15, 0))

    # Execution -> Pylos (Zero-Bypass)
    p.edge("ns_std", pod_pylos, "LLM Calls", stroke=C_ORANGE, exit_xy=(0.8, 0), entry_xy=(0.3, 1))
    p.edge("ns_sens", pod_pylos, "Sensitive LLM", stroke=C_RED, exit_xy=(0.25, 0), entry_xy=(0.7, 1))

    # Pylos -> Cloud LLMs (Standard) & Sovereign GPU (Sensitive)
    p.edge(
        pod_pylos,
        cloud_llm,
        "Standard Only (Capped)",
        stroke=C_ORANGE,
        dashed=True,
        exit_xy=(0.5, 0),
        entry_xy=(1, 0.5),
        waypoints=[(1004, 134), (296, 134), (296, 531)],
    )
    p.edge(
        pod_pylos,
        ollama_pod,
        "Sensitive / PII (100% Local)",
        stroke=C_RED,
        stroke_width=2.5,
        exit_xy=(0.35, 0),
        entry_xy=(1, 0.5),
        waypoints=[(966, 124), (288, 124), (288, 864)],
    )

    # Mnemosyne -> 4-DB RAG
    p.edge(pod_mnemo, "ns_data", "ACL/RBAC Filtered Queries", stroke=C_GREEN, exit_xy=(0.5, 1), entry_xy=(0.75, 0), waypoints=[(1270, 392), (814, 392)])

    # Togusa -> GitHub & Slack
    p.edge(pod_togusa, cloud_git, "PR / Merge", stroke=C_BLUE, dashed=True, exit_xy=(0.5, 0), entry_xy=(1, 0.5), waypoints=[(1528, 118), (292, 118), (292, 616)])
    p.edge(pod_amaraki, cloud_slack, "Human Gate", stroke=C_TERRA, dashed=True, exit_xy=(0, 0.8), entry_xy=(1, 0.5), waypoints=[(300, 272), (300, 692)])

    # Observability & Vault links
    p.edge("ns_std", pod_o2, "OTLP", stroke=C_ORANGE, dashed=True, exit_xy=(0.95, 1), entry_xy=(0.5, 0), waypoints=[(942, 692), (1495, 692)])
    p.edge("ns_sens", pod_vault, "Ephemeral Lease", stroke=C_RED, dashed=True, exit_xy=(0.5, 1), entry_xy=(0.5, 0), waypoints=[(1332, 692), (1172, 692)])
    p.edge(pod_kusanagi, "sts_graph", "Topology Feed", stroke=C_GREEN, dashed=True, exit_xy=(0, 0.5), entry_xy=(1, 0.5))

    return p


def build_drawio_xml() -> str:
    p1 = build_drawio_software_factory()
    p2 = build_drawio_k8s_technical()
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<mxfile host="app.diagrams.net" modified="2026-12-23T18:10:00.000Z" '
        'agent="Section 9 Architecture Generator" version="24.7.17" pages="2">\n'
        f"{p1.to_xml()}\n"
        f"{p2.to_xml()}\n"
        "</mxfile>\n"
    )


# ===========================================================================
# PART 2: CRISP SVG EXPORTS FOR WEB PORTAL & GITHUB README
# ===========================================================================
def build_svg_software_factory() -> str:
    """Clean, crisp SVG matching Tab 1 (Software Factory — BMAD -> Run 24/7)."""
    stages = [
        (
            36,
            C_ORANGE,
            C_ORANGE_BG,
            "1. INTAKE & DISCOVERY",
            "BMAD Method + Signals",
            [
                ("BMAD Interview", "Human + BMAD AI + Client", "Needs, invariants, rules"),
                ("Signals & Triage", "Tickets, alerts, Iris / Moshi", "Voice status queries (RO)"),
                ("Enterprise Context", "Mnemosyne 4-DB RAG (ACL)", "ADRs & domain policies"),
            ],
            "Output: Spec & Acceptance Criteria",
        ),
        (
            312,
            C_TERRA,
            C_TERRA_BG,
            "2. FRAME & ARBITRATE",
            "Planning & Executive Gate",
            [
                ("Impact & FinOps", "Arch, AppSec & FinOps", "Costs, Infra, Risk Matrix"),
                ("Executive Go/No-Go", "Sponsor / Arch Board", "Decision deck & scope"),
                ("Mission Contract", "Amaraki (Talent Broker)", "ACL, budget cap, Skills"),
            ],
            "Gate: Explicit Human Sign-Off",
        ),
        (
            588,
            C_GREEN,
            C_GREEN_BG,
            "3. BUILD (SANDBOX)",
            "Ephemeral K8s / FaaS Jobs",
            [
                ("Isolated Namespaces", "Standard vs Sensitive", "Zero-Egress + Vault lease"),
                ("Extensible Squad", "Dev, QA, AppSec, Biz", "Frugal Skills injected"),
                ("AI Gateway (Pylos)", "0% PII Exfiltration", "Local GPU or Capped Cloud"),
            ],
            "Output: Code, Tests, Manifests, PR",
        ),
        (
            864,
            C_BLUE,
            C_BLUE_BG,
            "4. VERIFY & REVIEW",
            "Deterministic Gates & UAT",
            [
                ("CI / SIT Pipeline", "Tests, linters, Trivy/CIS", "Fail → loops back to Build"),
                ("Review (Togusa)", "Risk-based PR cockpit", "Code Reviewer + Human"),
                ("Pre-Prod UAT", "Key Users & Sponsor", "Functional & UX sign-off"),
            ],
            "Gate: Verified + Pre-Prod Approved",
        ),
        (
            1140,
            C_SLATE,
            C_SLATE_BG,
            "5. SHIP & 24/7 RUN",
            "Planned SRE & Closed Loop",
            [
                ("Planned Cutover", "Canary / Blue-Green", "Runbook & rollback ready"),
                ("24/7 Agentic SRE", "Kusanagi + Responder", "Bounded auto-remediation"),
                ("Post-Mortem & L&D", "New SIT tests & Skills", "Feeds back to BMAD/RAG"),
            ],
            "Output: Resilient Prod + Learning",
        ),
    ]

    stage_svg = []
    for idx, (x, col, bg, title, sub, cards, foot) in enumerate(stages):
        g = [
            f'  <g transform="translate({x}, 182)">',
            f'    <rect width="256" height="386" rx="12" fill="{bg}" stroke="{col}" stroke-width="2"/>',
            f'    <rect x="0" y="0" width="256" height="50" rx="12" fill="{col}"/>',
            f'    <rect x="0" y="36" width="256" height="14" fill="{col}"/>',
            f'    <text x="128" y="23" text-anchor="middle" class="st-title">{html.escape(title)}</text>',
            f'    <text x="128" y="41" text-anchor="middle" class="st-sub">{html.escape(sub)}</text>',
        ]
        for ci, (ct, c1, c2) in enumerate(cards):
            cy = 64 + ci * 86
            g.append(f'    <rect x="12" y="{cy}" width="232" height="74" rx="8" fill="#FFFDFA" stroke="{col}" stroke-width="1.2"/>')
            g.append(f'    <text x="22" y="{cy + 22}" class="c-title">{html.escape(ct)}</text>')
            g.append(f'    <text x="22" y="{cy + 42}" class="c-body">{html.escape(c1)}</text>')
            g.append(f'    <text x="22" y="{cy + 59}" class="c-muted">{html.escape(c2)}</text>')

        g.append(f'    <rect x="12" y="330" width="232" height="42" rx="8" fill="#FFFDFA" stroke="{col}" stroke-width="1.5" stroke-dasharray="5 3"/>')
        g.append(f'    <text x="128" y="355" text-anchor="middle" class="pill" fill="{col}">{html.escape(foot)}</text>')
        g.append("  </g>")
        stage_svg.append("\n".join(g))

        if idx < len(stages) - 1:
            ax1 = x + 258
            ax2 = x + 274
            stage_svg.append(
                f'  <line x1="{ax1}" y1="375" x2="{ax2}" y2="375" stroke="{C_INK}" stroke-width="2.8" marker-end="url(#arr-ink)"/>'
            )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1432 860" width="1432" height="860">
  <defs>
    <style>
      .h1 {{ font-family: 'Segoe UI', -apple-system, sans-serif; font-size: 24px; font-weight: 700; fill: {C_INK}; }}
      .h2 {{ font-family: 'Segoe UI', -apple-system, sans-serif; font-size: 13.5px; font-weight: 500; fill: {C_MUTED}; }}
      .plane-t {{ font-family: 'Segoe UI', -apple-system, sans-serif; font-size: 13px; font-weight: 700; }}
      .plane-b {{ font-family: 'Segoe UI', -apple-system, sans-serif; font-size: 12px; font-weight: 400; fill: {C_INK}; }}
      .st-title {{ font-family: 'Segoe UI', -apple-system, sans-serif; font-size: 13px; font-weight: 700; fill: #FFFFFF; letter-spacing: 0.4px; }}
      .st-sub {{ font-family: 'Segoe UI', -apple-system, sans-serif; font-size: 11px; font-weight: 500; fill: #F6F4F1; }}
      .c-title {{ font-family: 'Segoe UI', -apple-system, sans-serif; font-size: 12.5px; font-weight: 700; fill: {C_INK}; }}
      .c-body {{ font-family: 'Segoe UI', -apple-system, sans-serif; font-size: 11.5px; font-weight: 500; fill: #3B3531; }}
      .c-muted {{ font-family: 'Segoe UI', -apple-system, sans-serif; font-size: 11px; font-weight: 400; fill: {C_MUTED}; }}
      .pill {{ font-family: 'Segoe UI', -apple-system, sans-serif; font-size: 11.5px; font-weight: 700; }}
      .edge-lbl {{ font-family: 'Segoe UI', -apple-system, sans-serif; font-size: 11.5px; font-weight: 700; }}
    </style>
    <marker id="arr-ink" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="{C_INK}"/>
    </marker>
    <marker id="arr-red" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="{C_RED}"/>
    </marker>
    <marker id="arr-green" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="{C_GREEN}"/>
    </marker>
  </defs>

  <rect width="1432" height="860" rx="14" fill="{C_BG}"/>

  <!-- Header -->
  <rect x="36" y="20" width="1360" height="66" rx="10" fill="{C_STONE}" stroke="{C_STONE_BORDER}" stroke-width="1.5"/>
  <text x="716" y="49" text-anchor="middle" class="h1">Section 9 — Agentic Software Factory (SDLC &amp; Governance)</text>
  <text x="716" y="72" text-anchor="middle" class="h2">Inspired by Atlas AI SDLC • From BMAD Discovery to 24/7 Agentic SRE with Human Checkpoints, Ephemeral Sandboxes &amp; 0% PII Exfiltration</text>

  <!-- Plane 0 Human Governance -->
  <rect x="36" y="102" width="1360" height="62" rx="10" fill="{C_TERRA_BG}" stroke="{C_TERRA}" stroke-width="2"/>
  <text x="54" y="126" class="plane-t" fill="{C_TERRA}">PLANE 0 — HUMAN GOVERNANCE &amp; USER CONTEXT (DECISION AUTHORITY)</text>
  <text x="54" y="148" class="plane-b">Business, Sponsors &amp; SRE own functional intent (BMAD), explicit Go/No-Go arbitration, Pre-Prod UAT &amp; direct voice status queries (Iris / Moshi).</text>

  <!-- 5 Stages -->
{chr(10).join(stage_svg)}

  <!-- Verify -> Build Auto-Fix Loop -->
  <path d="M 940 568 L 940 598 L 760 598 L 760 572" fill="none" stroke="{C_RED}" stroke-width="2.2" stroke-dasharray="6 4" marker-end="url(#arr-red)"/>
  <rect x="782" y="586" width="136" height="22" rx="5" fill="{C_BG}" stroke="{C_RED}" stroke-width="1"/>
  <text x="850" y="601" text-anchor="middle" class="edge-lbl" fill="{C_RED}">Failed check → auto-fix</text>

  <!-- Cross-cutting Foundation Bands (Across the Chain) -->
  <rect x="36" y="624" width="1360" height="62" rx="10" fill="{C_BLUE_BG}" stroke="{C_BLUE}" stroke-width="2"/>
  <text x="54" y="648" class="plane-t" fill="{C_BLUE}">SHARED SETUP &amp; FACTORY-AS-CODE (CONTROL PLANE)</text>
  <text x="54" y="670" class="plane-b">Versioned agent definitions, Skills Factory (frugal calibration), Amaraki mission contracts, Pylos AI Gateway routing rules, Mnemosyne ACL/RBAC &amp; Vault ephemeral leases.</text>

  <rect x="36" y="700" width="1360" height="62" rx="10" fill="{C_ORANGE_BG}" stroke="{C_ORANGE}" stroke-width="2"/>
  <text x="54" y="724" class="plane-t" fill="{C_ORANGE}">TRACEABILITY, SECURITY &amp; FINOPS (OPENOBSERVE OTLP)</text>
  <text x="54" y="746" class="plane-b">Every run correlated by mission ID: OTLP traces, LLM token usage &amp; FinOps cost per task (antigravity_llm_usage), tool latency (antigravity_tool_calls), test/lint metrics (ai_code_metrics).</text>

  <rect x="36" y="776" width="1360" height="62" rx="10" fill="{C_GREEN_BG}" stroke="{C_GREEN}" stroke-width="2"/>
  <text x="54" y="800" class="plane-t" fill="{C_GREEN}">CLOSED-LOOP CONTINUOUS IMPROVEMENT (POST-MORTEM &amp; L&amp;D)</text>
  <text x="54" y="822" class="plane-b">Production incidents (Kusanagi) &amp; PR reviews enrich Mnemosyne ADRs, generate new deterministic SIT tests, tune Skills Factory &amp; score agent competencies.</text>

  <!-- Closed-loop side arrows -->
  <path d="M 1356 568 L 1356 606 L 1412 606 L 1412 807 L 1400 807" fill="none" stroke="{C_GREEN}" stroke-width="2.2" stroke-dasharray="6 4" marker-end="url(#arr-green)"/>
  <path d="M 36 807 L 18 807 L 18 606 L 96 606 L 96 572" fill="none" stroke="{C_GREEN}" stroke-width="2.2" stroke-dasharray="6 4" marker-end="url(#arr-green)"/>
</svg>
"""


def _k8s_hex_badge(x: int, y: int, label: str, fill: str) -> str:
    """Crisp Kubernetes-style hexagonal resource badge (pod, ns, deploy, job, svc, sts, netpol, ing, secret)."""
    return (
        f'  <g transform="translate({x},{y})">\n'
        f'    <polygon points="16,0 31,8 31,24 16,32 1,24 1,8" fill="{fill}" stroke="#FFFFFF" stroke-width="1.5"/>\n'
        f'    <text x="16" y="20" text-anchor="middle" font-family="Consolas,monospace" font-size="8.5" font-weight="700" fill="#FFFFFF">{html.escape(label)}</text>\n'
        f"  </g>"
    )


def _svg_pod_card(
    x: int,
    y: int,
    w: int,
    h: int,
    kind: str,
    title: str,
    line1: str,
    line2: str,
    stroke: str,
    icon_fill: str,
) -> str:
    return "\n".join(
        [
            f'  <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="#FFFDFA" stroke="{stroke}" stroke-width="1.6"/>',
            _k8s_hex_badge(x + 8, y + (h - 32) // 2, kind, icon_fill),
            f'  <text x="{x + 48}" y="{y + 22}" class="p-title">{html.escape(title)}</text>',
            f'  <text x="{x + 48}" y="{y + 39}" class="p-sub">{html.escape(line1)}</text>',
            f'  <text x="{x + 48}" y="{y + 55}" class="p-muted">{html.escape(line2)}</text>',
        ]
    )


def build_svg_k8s_technical() -> str:
    """Clean, crisp SVG matching Tab 2 (Technical Principle — Kubernetes & Pods)."""
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1560 980" width="1560" height="980">',
        "  <defs>",
        "    <style>",
        f"      .h1 {{ font-family: 'Segoe UI', -apple-system, sans-serif; font-size: 22px; font-weight: 700; fill: {C_INK}; }}",
        f"      .h2 {{ font-family: 'Segoe UI', -apple-system, sans-serif; font-size: 13px; font-weight: 500; fill: {C_MUTED}; }}",
        f"      .zone-t {{ font-family: 'Segoe UI', -apple-system, sans-serif; font-size: 12.5px; font-weight: 700; letter-spacing: 0.3px; }}",
        f"      .p-title {{ font-family: 'Segoe UI', -apple-system, sans-serif; font-size: 12.5px; font-weight: 700; fill: {C_INK}; }}",
        f"      .p-sub {{ font-family: 'Segoe UI', -apple-system, sans-serif; font-size: 11px; font-weight: 500; fill: #3B3531; }}",
        f"      .p-muted {{ font-family: 'Segoe UI', -apple-system, sans-serif; font-size: 10.5px; font-weight: 400; fill: {C_MUTED}; }}",
        f"      .note {{ font-family: 'Segoe UI', -apple-system, sans-serif; font-size: 11px; font-weight: 600; fill: {C_INK}; }}",
        "      .elbl { font-family: 'Segoe UI', -apple-system, sans-serif; font-size: 10.5px; font-weight: 700; }",
        "    </style>",
        f'    <marker id="a-terra" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 1L10 5L0 9z" fill="{C_TERRA}"/></marker>',
        f'    <marker id="a-blue" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 1L10 5L0 9z" fill="{C_BLUE}"/></marker>',
        f'    <marker id="a-green" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 1L10 5L0 9z" fill="{C_GREEN}"/></marker>',
        f'    <marker id="a-orange" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 1L10 5L0 9z" fill="{C_ORANGE}"/></marker>',
        f'    <marker id="a-red" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 1L10 5L0 9z" fill="{C_RED}"/></marker>',
        "  </defs>",
        f'  <rect width="1560" height="980" rx="14" fill="{C_BG}"/>',
        # Header
        f'  <rect x="24" y="18" width="1512" height="62" rx="10" fill="{C_STONE}" stroke="{C_STONE_BORDER}" stroke-width="1.5"/>',
        '  <text x="780" y="45" text-anchor="middle" class="h1">Section 9 — Technical Principle: Kubernetes &amp; Pods Architecture (Cluster jo3)</text>',
        '  <text x="780" y="66" text-anchor="middle" class="h2">Namespace Isolation (Standard vs Sensitive Zero-Egress) • Ephemeral K8s Jobs / FaaS Pods • Sovereign Local GPU Node • 4-DB Hybrid RAG • Zero-Bypass AI Gateway</text>',
        # LEFT COLUMN: PLANE 0 (External Humans)
        f'  <rect x="24" y="98" width="244" height="278" rx="10" fill="{C_TERRA_BG}" stroke="{C_TERRA}" stroke-width="2"/>',
        f'  <text x="38" y="120" class="zone-t" fill="{C_TERRA}">PLANE 0 · EXTERNAL / HUMANS</text>',
        f'  <rect x="38" y="132" width="216" height="58" rx="8" fill="#FFFDFA" stroke="{C_TERRA}" stroke-width="1.5"/>',
        '  <text x="50" y="153" class="p-title">Business, Sponsors &amp; SRE</text>',
        '  <text x="50" y="170" class="p-sub">BMAD, Go/No-Go, UAT, Slack</text>',
        _svg_pod_card(38, 206, 216, 68, "ING", "Ingress / SSO Gateway", "TLS + OIDC / RBAC auth", "Zero-trust entry point", C_TERRA, C_TERRA),
        _svg_pod_card(38, 290, 216, 70, "POD", "Iris & Moshi", "Direct Voice Status Bridge", "BMAD ↔ Observability (RO)", C_BLUE, C_BLUE),
        # LEFT MIDDLE: EXTERNAL CLOUD
        f'  <rect x="24" y="394" width="244" height="252" rx="10" fill="{C_ORANGE_BG}" stroke="{C_ORANGE}" stroke-width="2" stroke-dasharray="6 4"/>',
        f'  <text x="38" y="416" class="zone-t" fill="{C_ORANGE}">EXTERNAL CLOUD (VIA PYLOS)</text>',
        f'  <rect x="38" y="430" width="216" height="68" rx="8" fill="#FFFDFA" stroke="{C_ORANGE}" stroke-width="1.5"/>',
        '  <text x="50" y="451" class="p-title">Cloud LLM APIs</text>',
        '  <text x="50" y="468" class="p-sub">Gemini / Claude / OpenAI</text>',
        '  <text x="50" y="484" class="p-muted">Standard/Public ONLY (FinOps cap)</text>',
        f'  <rect x="38" y="510" width="216" height="58" rx="8" fill="#FFFDFA" stroke="{C_ORANGE}" stroke-width="1.5"/>',
        '  <text x="50" y="531" class="p-title">GitHub / GitOps / CI</text>',
        '  <text x="50" y="548" class="p-sub">PRs, Actions, ArgoCD, Gates</text>',
        f'  <rect x="38" y="580" width="216" height="52" rx="8" fill="#FFFDFA" stroke="{C_ORANGE}" stroke-width="1.5"/>',
        '  <text x="50" y="601" class="p-title">Slack / Teams Gates</text>',
        '  <text x="50" y="618" class="p-sub">Human-in-the-loop approvals</text>',
        # LEFT BOTTOM: SOVEREIGN GPU NODE
        f'  <rect x="24" y="664" width="244" height="292" rx="10" fill="{C_RED_BG}" stroke="{C_RED}" stroke-width="2.5"/>',
        f'  <text x="38" y="688" class="zone-t" fill="{C_RED}">NODE: jo3-gpu (SOVEREIGN)</text>',
        _k8s_hex_badge(226, 670, "NODE", C_RED),
        _svg_pod_card(38, 708, 216, 74, "POD", "Ollama / vLLM", "2× Sovereign Local GPUs", "Confidential / PII / Core Code", C_RED, C_RED),
        f'  <rect x="38" y="798" width="216" height="72" rx="8" fill="#FFFDFA" stroke="{C_RED}" stroke-width="1.5" stroke-dasharray="5 3"/>',
        f'  <text x="146" y="822" text-anchor="middle" class="p-title" fill="{C_RED}">0% Data Exfiltration</text>',
        '  <text x="146" y="841" text-anchor="middle" class="p-sub">All Sensitive namespace prompts</text>',
        '  <text x="146" y="857" text-anchor="middle" class="p-muted">stay 100% inside cluster jo3</text>',
        f'  <rect x="38" y="884" width="216" height="56" rx="8" fill="#FFFDFA" stroke="{C_SLATE}" stroke-width="1.2"/>',
        '  <text x="50" y="906" class="p-title">GPU Metrics Exporter</text>',
        '  <text x="50" y="924" class="p-sub">VRAM, tok/s → OpenObserve</text>',
        # MAIN KUBERNETES CLUSTER BOUNDARY
        f'  <rect x="296" y="98" width="1240" height="858" rx="12" fill="#FFFDFA" stroke="{C_K8S_BLUE}" stroke-width="2.5"/>',
        f'  <text x="314" y="122" class="zone-t" fill="{C_K8S_BLUE}">KUBERNETES CLUSTER: jo3  (CNI + NetworkPolicies + RBAC + Kyverno)</text>',
        # NAMESPACE 1: s9-control-plane
        f'  <rect x="316" y="138" width="1200" height="184" rx="10" fill="{C_BLUE_BG}" stroke="{C_BLUE}" stroke-width="2" stroke-dasharray="6 4"/>',
        _k8s_hex_badge(326, 144, "NS", C_BLUE),
        f'  <text x="368" y="164" class="zone-t" fill="{C_BLUE}">NAMESPACE: s9-control-plane  (Plane 1 — Governance, HR, AI Gateway &amp; Memory)</text>',
        _svg_pod_card(332, 182, 224, 78, "DEP", "Amaraki", "HR & Mission Orchestrator", "Contracts, K8s Jobs/FaaS", C_BLUE, C_K8S_BLUE),
        _svg_pod_card(568, 182, 224, 78, "CM", "Skills Factory", "Skill Builder & Calibration", "MCPs, Runbooks, Frugality", C_GREEN, C_GREEN),
        _svg_pod_card(804, 182, 228, 78, "SVC", "Pylos (AI Gateway)", "Zero-Bypass LLM Router", "PII Guard, Keys, FinOps", C_ORANGE, C_ORANGE),
        _svg_pod_card(1044, 182, 224, 78, "RBAC", "Mnemosyne", "Enterprise Knowledge API", "Upstream ACL/RBAC Filter", C_GREEN, C_GREEN),
        _svg_pod_card(1280, 182, 220, 78, "DEP", "Togusa", "PR & Planning Cockpit", "Risk-Based Human Gates", C_BLUE, C_K8S_BLUE),
        f'  <rect x="332" y="272" width="1168" height="36" rx="6" fill="#FFFDFA" stroke="{C_BLUE}" stroke-width="1.2"/>',
        '  <text x="916" y="294" text-anchor="middle" class="note">Control Plane Invariants:  100% Missions via Amaraki Contract  •  100% LLM Calls via Pylos  •  100% RAG Filtered by Mnemosyne ACL/RBAC</text>',
        # NAMESPACE 2A: s9-exec-standard
        f'  <rect x="316" y="346" width="584" height="246" rx="10" fill="{C_GREEN_BG}" stroke="{C_GREEN}" stroke-width="2" stroke-dasharray="6 4"/>',
        _k8s_hex_badge(326, 352, "NS", C_GREEN),
        f'  <text x="368" y="372" class="zone-t" fill="{C_GREEN}">NAMESPACE: s9-exec-standard  (Plane 2 — Ephemeral Jobs / FaaS)</text>',
        _svg_pod_card(332, 392, 178, 74, "JOB", "antigravity-dev", "Build & SIT", "Hybrid (Pylos)", C_GREEN, C_GREEN),
        _svg_pod_card(520, 392, 178, 74, "JOB", "antigravity-cli", "CI/CD & PRs", "Linters + GitOps", C_GREEN, C_GREEN),
        _svg_pod_card(708, 392, 178, 74, "FAAS", "Business Pods", "News / Google", "Extensible Squad", C_GREEN, C_GREEN),
        f'  <rect x="332" y="478" width="318" height="98" rx="8" fill="#FFFDFA" stroke="{C_GREEN}" stroke-width="1.2"/>',
        f'  <text x="344" y="498" class="p-title" fill="{C_GREEN}">Ephemeral Pod Anatomy (Destroyed post-Job)</text>',
        '  <text x="344" y="516" class="p-sub">• Mounted Skills (ConfigMap / MCP sidecar)</text>',
        '  <text x="344" y="533" class="p-sub">• Ephemeral Vault Lease (TTL = Job)</text>',
        '  <text x="344" y="550" class="p-sub">• Pylos Virtual Key + FinOps Cap</text>',
        '  <text x="344" y="567" class="p-sub">• OTLP Exporter → OpenObserve</text>',
        _svg_pod_card(662, 478, 224, 98, "NP", "NetPol: Standard", "Egress ONLY to Pylos,", "Mnemosyne, Vault & Git", C_BLUE, C_BLUE),
        # NAMESPACE 2B: s9-exec-sensitive
        f'  <rect x="920" y="346" width="596" height="246" rx="10" fill="{C_RED_BG}" stroke="{C_RED}" stroke-width="2.5" stroke-dasharray="6 4"/>',
        _k8s_hex_badge(930, 352, "NS", C_RED),
        f'  <text x="972" y="372" class="zone-t" fill="{C_RED}">NAMESPACE: s9-exec-sensitive  (Plane 2 — ZERO INTERNET EGRESS)</text>',
        _svg_pod_card(936, 392, 182, 74, "JOB", "code-reviewer", "AppSec & ADRs", "Strict Local GPU", C_RED, C_RED),
        _svg_pod_card(1128, 392, 182, 74, "JOB", "incident / diag", "SRE & K8s Diag", "Strict Local GPU", C_RED, C_RED),
        _svg_pod_card(1320, 392, 180, 74, "JOB", "sec / finops", "Trivy, CIS, Mail", "Strict Local GPU", C_RED, C_RED),
        _svg_pod_card(936, 478, 306, 98, "NP", "NetPol: DENY ALL INTERNET", "Zero external egress via CNI.", "Pylos → Node jo3-gpu ONLY", C_RED, C_RED),
        f'  <rect x="1254" y="478" width="246" height="98" rx="8" fill="#FFFDFA" stroke="{C_RED}" stroke-width="1.2"/>',
        f'  <text x="1266" y="498" class="p-title" fill="{C_RED}">Zero-Trust Isolation</text>',
        '  <text x="1266" y="516" class="p-sub">• Read-only rootfs, non-root</text>',
        '  <text x="1266" y="533" class="p-sub">• Kyverno admission policies</text>',
        '  <text x="1266" y="550" class="p-sub">• Ephemeral Vault leases only</text>',
        '  <text x="1266" y="567" class="p-sub">• Immutable audit in Mnemosyne</text>',
        # NAMESPACE 3: s9-data
        f'  <rect x="316" y="616" width="584" height="320" rx="10" fill="{C_STONE}" stroke="{C_GREEN}" stroke-width="2" stroke-dasharray="6 4"/>',
        _k8s_hex_badge(326, 622, "NS", C_GREEN),
        f'  <text x="368" y="642" class="zone-t" fill="{C_GREEN}">NAMESPACE: s9-data  (4-DB Hybrid RAG · StatefulSets &amp; PVs)</text>',
        _svg_pod_card(332, 664, 270, 96, "STS", "Qdrant (Vector DB)", "DB 1 · Semantic Search", "Docs, ADRs, Runbooks, PM", C_BLUE, C_BLUE),
        _svg_pod_card(616, 664, 270, 96, "STS", "Knowledge Graph", "DB 2 · Enterprise Topology", "Services, Teams, Deps", C_TERRA, C_TERRA),
        _svg_pod_card(332, 774, 270, 96, "STS", "PostgreSQL (SQL)", "DB 3 · Governance & Audit", "Contracts, Skills, FinOps", C_GREEN, C_GREEN),
        _svg_pod_card(616, 774, 270, 96, "STS", "Redis (Cache)", "DB 4 · Short-Term Memory", "Sessions, Locks, Rate Limit", C_ORANGE, C_ORANGE),
        f'  <rect x="332" y="886" width="554" height="34" rx="6" fill="#FFFDFA" stroke="{C_STONE_BORDER}" stroke-width="1"/>',
        '  <text x="609" y="907" text-anchor="middle" class="p-sub">3 Separated Memories: Episodic (missions) • Decisional (ADRs) • Global Organization Context</text>',
        # NAMESPACE 4: s9-observability-sre
        f'  <rect x="920" y="616" width="596" height="320" rx="10" fill="{C_SLATE_BG}" stroke="{C_SLATE}" stroke-width="2" stroke-dasharray="6 4"/>',
        _k8s_hex_badge(930, 622, "NS", C_SLATE),
        f'  <text x="972" y="642" class="zone-t" fill="{C_SLATE}">NAMESPACE: s9-observability-sre  (Plane 3 — SRE, OTLP &amp; Vault)</text>',
        _svg_pod_card(936, 664, 276, 96, "DEP", "Kusanagi (Agentic SRE)", "Cluster Topology Probe", "24/7 Bounded Remediation", C_GREEN, C_GREEN),
        _svg_pod_card(1224, 664, 276, 96, "OTLP", "OpenObserve (OTLP)", "Traces, Token Usage, Costs", "Tool Calls & Code Metrics", C_ORANGE, C_ORANGE),
        _svg_pod_card(936, 774, 276, 96, "SEC", "Vault / OpenBao", "Dynamic Ephemeral Secrets", "0 Plaintext Secrets in Git", C_RED, C_RED),
        f'  <rect x="1224" y="774" width="276" height="96" rx="8" fill="#FFFDFA" stroke="{C_SLATE}" stroke-width="1.4"/>',
        f'  <text x="1238" y="796" class="p-title" fill="{C_SLATE}">L&amp;D &amp; HR Scoring Loop</text>',
        '  <text x="1238" y="815" class="p-sub">• Correlates cost, latency &amp; quality</text>',
        '  <text x="1238" y="832" class="p-sub">• Scores agent competencies</text>',
        '  <text x="1238" y="849" class="p-sub">• Tunes Skills Factory &amp; Iris/Moshi</text>',
        f'  <rect x="936" y="886" width="564" height="34" rx="6" fill="#FFFDFA" stroke="{C_STONE_BORDER}" stroke-width="1"/>',
        '  <text x="1218" y="907" text-anchor="middle" class="p-sub">24/7 SRE Guardrails: Action ceilings • Human-in-the-loop on critical • Automated Post-Mortems</text>',
        # KEY CONNECTORS
        # Humans -> Ingress -> Amaraki
        f'  <line x1="146" y1="190" x2="146" y2="204" stroke="{C_TERRA}" stroke-width="2" marker-end="url(#a-terra)"/>',
        f'  <path d="M 254 240 L 330 240" fill="none" stroke="{C_TERRA}" stroke-width="2.2" marker-end="url(#a-terra)"/>',
        # Amaraki -> Jobs
        f'  <path d="M 444 260 L 444 344" fill="none" stroke="{C_BLUE}" stroke-width="2" marker-end="url(#a-blue)"/>',
        f'  <path d="M 480 260 L 480 330 L 1030 330 L 1030 344" fill="none" stroke="{C_RED}" stroke-width="2" marker-end="url(#a-red)"/>',
        # Execution -> Pylos
        f'  <path d="M 850 346 L 850 262" fill="none" stroke="{C_ORANGE}" stroke-width="2" marker-end="url(#a-orange)"/>',
        f'  <path d="M 970 346 L 970 326 L 950 326 L 950 262" fill="none" stroke="{C_RED}" stroke-width="2.2" marker-end="url(#a-red)"/>',
        # Pylos -> Cloud LLM & Local GPU
        f'  <path d="M 918 182 L 918 128 L 284 128 L 284 464 L 256 464" fill="none" stroke="{C_ORANGE}" stroke-width="2" stroke-dasharray="5 3" marker-end="url(#a-orange)"/>',
        f'  <path d="M 896 182 L 896 118 L 276 118 L 276 745 L 256 745" fill="none" stroke="{C_RED}" stroke-width="2.5" marker-end="url(#a-red)"/>',
        # Mnemosyne -> 4-DB Data
        f'  <path d="M 1156 260 L 1156 336 L 908 336 L 908 604 L 750 604 L 750 614" fill="none" stroke="{C_GREEN}" stroke-width="2" marker-end="url(#a-green)"/>',
        # Kusanagi -> Knowledge Graph
        f'  <path d="M 936 712 L 888 712" fill="none" stroke="{C_GREEN}" stroke-width="2" stroke-dasharray="5 3" marker-end="url(#a-green)"/>',
        # Exec -> OTLP & Vault
        f'  <path d="M 1180 592 L 1180 604 L 1360 604 L 1360 662" fill="none" stroke="{C_ORANGE}" stroke-width="1.8" stroke-dasharray="5 3" marker-end="url(#a-orange)"/>',
        f'  <path d="M 1074 592 L 1074 772" fill="none" stroke="{C_RED}" stroke-width="1.8" stroke-dasharray="5 3" marker-end="url(#a-red)"/>',
        "</svg>",
    ]
    return "\n".join(parts) + "\n"


def main() -> None:
    drawio_xml = build_drawio_xml()
    # Validate XML well-formedness before writing
    ET.fromstring(drawio_xml)

    drawio_docs = ROOT / "docs" / "architecture" / "section9-architecture.drawio"
    drawio_site = ROOT / "site" / "assets" / "section9-architecture.drawio"
    drawio_docs.parent.mkdir(parents=True, exist_ok=True)
    drawio_site.parent.mkdir(parents=True, exist_ok=True)
    drawio_docs.write_text(drawio_xml, encoding="utf-8")
    shutil.copy2(drawio_docs, drawio_site)

    svg_sf = build_svg_software_factory()
    ET.fromstring(svg_sf)
    for target in (
        ROOT / "docs" / "assets" / "arch_software_factory.svg",
        ROOT / "site" / "assets" / "arch_software_factory.svg",
    ):
        target.write_text(svg_sf, encoding="utf-8")

    svg_k8s = build_svg_k8s_technical()
    ET.fromstring(svg_k8s)
    for target in (
        ROOT / "docs" / "assets" / "arch_k8s_technical.svg",
        ROOT / "site" / "assets" / "arch_k8s_technical.svg",
    ):
        target.write_text(svg_k8s, encoding="utf-8")

    print("Generated and validated:")
    print(f"  - {drawio_docs}")
    print(f"  - {drawio_site}")
    print("  - docs/assets/arch_software_factory.svg & site/assets/arch_software_factory.svg")
    print("  - docs/assets/arch_k8s_technical.svg & site/assets/arch_k8s_technical.svg")


if __name__ == "__main__":
    main()
