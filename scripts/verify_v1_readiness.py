#!/usr/bin/env python3
"""Read-only Section 9 V1 Production Readiness & SIT Gate verifier.

Checks the live GitHub state (or an offline JSON snapshot) of all child issues
tracked under EPIC JZacharie/Section-9#1, validates the dependency graph,
computes wave/phase completion, and outputs an objective GO / NO-GO decision.
"""

from __future__ import annotations

import argparse
import dataclasses
import datetime as dt
import json
import subprocess
import sys
from typing import Any


@dataclasses.dataclass(frozen=True)
class ChildIssueSpec:
    ref: str
    wave: str
    phase: str
    test_range: str
    title: str
    depends_on: tuple[str, ...] = ()
    required_for_v1: bool = True

    @property
    def repo(self) -> str:
        return self.ref.split("#", 1)[0]

    @property
    def number(self) -> int:
        return int(self.ref.split("#", 1)[1])


# Canonical child issues tracked by JZacharie/Section-9#1
V1_CHILD_ISSUES: tuple[ChildIssueSpec, ...] = (
    ChildIssueSpec(
        ref="JZacharie/jo3#465",
        wave="A",
        phase="Phase 1",
        test_range="T-P1-01..05",
        title="Namespaces s9-exec-standard/sensitive Zero-Egress, Vault leases & Kyverno",
    ),
    ChildIssueSpec(
        ref="JZacharie/Pylos#299",
        wave="A",
        phase="Phase 2",
        test_range="T-P2-01..04",
        title="Ephemeral virtual keys, Zero-Bypass & FinOps budget caps",
        depends_on=("JZacharie/jo3#465",),
    ),
    ChildIssueSpec(
        ref="JZacharie/Amaraki#104",
        wave="A",
        phase="Phase 2",
        test_range="T-P2-05..08",
        title="Versioned Skills Factory registry & Mission Contract MCP/Skill injection",
        depends_on=("JZacharie/Pylos#299",),
    ),
    ChildIssueSpec(
        ref="JZacharie/Mnemosyne#96",
        wave="B",
        phase="Phase 3",
        test_range="T-DB-01..05",
        title="Transactional Outbox, PostgreSQL 18.7 RLS/Partitioning & Qdrant Alias DR",
    ),
    ChildIssueSpec(
        ref="JZacharie/Mnemosyne#92",
        wave="B",
        phase="Phase 3",
        test_range="T-P3-01..04",
        title="Mandatory upstream ACL/RBAC filtering across 4 engines",
        depends_on=("JZacharie/Mnemosyne#96",),
    ),
    ChildIssueSpec(
        ref="JZacharie/Mnemosyne#93",
        wave="B",
        phase="Phase 3",
        test_range="T-RAG-01..04",
        title="Hybrid Dense+Sparse (BM25) Qdrant, RRF k=60, Cross-Encoder & RAGAS",
        depends_on=("JZacharie/Mnemosyne#92",),
    ),
    ChildIssueSpec(
        ref="JZacharie/Mnemosyne#94",
        wave="B",
        phase="Phase 3",
        test_range="T-MEM-01..04",
        title="4-Tier CoALA Agent Memory Schema (PG 18.7 + Redis + Mem0)",
        depends_on=("JZacharie/Mnemosyne#92",),
    ),
    ChildIssueSpec(
        ref="JZacharie/Mnemosyne#95",
        wave="B",
        phase="Phase 3",
        test_range="T-GRF-01..04",
        title="Bi-Temporal Knowledge Graph (Memgraph Zep/Graphiti + LightRAG)",
        depends_on=("JZacharie/Mnemosyne#96",),
    ),
    ChildIssueSpec(
        ref="JZacharie/Kusanagi#247",
        wave="C",
        phase="Phase 4",
        test_range="T-P4-01..04",
        title="K8s topology sync to Memgraph & bounded 24/7 Agentic SRE loop",
        depends_on=("JZacharie/Mnemosyne#95",),
    ),
    ChildIssueSpec(
        ref="JZacharie/Togusa#7",
        wave="C",
        phase="Phase 4",
        test_range="T-P4-05..07",
        title="BMAD-to-PreProd UAT gate & HR/L&D mission scoring dashboard",
        depends_on=("JZacharie/Amaraki#104",),
    ),
    ChildIssueSpec(
        ref="JZacharie/jo3#467",
        wave="C",
        phase="Phase 3 (xpool)",
        test_range="T-INF-01..04",
        title="Mount xpool/share/Documents RO in s9-exec-sensitive & HTTPS Traefik route",
        depends_on=("JZacharie/jo3#465",),
    ),
    ChildIssueSpec(
        ref="JZacharie/Mnemosyne#98",
        wave="C",
        phase="Phase 3 (xpool)",
        test_range="T-DOC-01..05",
        title="Sovereign GPU indexing of private xpool, MCP search & signed HTTPS share",
        depends_on=("JZacharie/Mnemosyne#93", "JZacharie/jo3#467"),
    ),
)

KNOWN_STATUS_LABELS = (
    "status/in-progress",
    "status/in-review",
    "status/blocked",
    "status/ready",
)


def fetch_issue_state(spec: ChildIssueSpec) -> dict[str, Any]:
    """Fetch issue state and labels via read-only `gh api` call."""
    endpoint = f"repos/{spec.repo}/issues/{spec.number}"
    proc = subprocess.run(
        ["gh", "api", endpoint, "--jq", "{state,title,labels:[.labels[].name],html_url}"],
        check=True,
        capture_output=True,
        text=True,
        timeout=30,
    )
    payload = json.loads(proc.stdout)
    return {
        "ref": spec.ref,
        "state": str(payload["state"]).lower(),
        "title": str(payload.get("title", spec.title)),
        "labels": [str(label) for label in payload.get("labels", [])],
        "url": str(payload.get("html_url", "")),
    }


def load_snapshot(path: str) -> dict[str, dict[str, Any]]:
    with open(path, encoding="utf-8") as fh:
        raw = json.load(fh)
    if isinstance(raw, dict) and "issues" in raw:
        items = raw["issues"]
    elif isinstance(raw, list):
        items = raw
    else:
        raise ValueError("Snapshot JSON must be a list of issue objects or {'issues': [...]}.")

    index: dict[str, dict[str, Any]] = {}
    for item in items:
        ref = str(item["ref"])
        index[ref] = {
            "ref": ref,
            "state": str(item["state"]).lower(),
            "title": str(item.get("title", "")),
            "labels": [str(label) for label in item.get("labels", [])],
            "url": str(item.get("url", "")),
        }
    return index


def classify_status(state: str, labels: list[str]) -> str:
    if state == "closed":
        return "closed"
    for candidate in KNOWN_STATUS_LABELS:
        if candidate in labels:
            return candidate
    return "open"


def evaluate_readiness(
    states_by_ref: dict[str, dict[str, Any]],
    e2e_results: dict[str, str] | None = None,
    specs: tuple[ChildIssueSpec, ...] = V1_CHILD_ISSUES,
    generated_at: str | None = None,
) -> dict[str, Any]:
    """Evaluate wave/phase progress, dependency drift, and GO/NO-GO gate."""
    e2e = e2e_results or {"T-E2E-01": "PENDING", "T-E2E-02": "PENDING"}
    timestamp = generated_at or dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    issue_reports: list[dict[str, Any]] = []
    missing_refs: list[str] = []
    open_blockers: list[str] = []
    unblocked_but_labeled_blocked: list[str] = []
    premature_in_progress: list[str] = []

    wave_totals: dict[str, dict[str, int]] = {}
    for spec in specs:
        entry = states_by_ref.get(spec.ref)
        if entry is None:
            missing_refs.append(spec.ref)
            state = "unknown"
            labels: list[str] = []
            url = ""
        else:
            state = str(entry["state"]).lower()
            labels = list(entry.get("labels", []))
            url = str(entry.get("url", ""))

        status = classify_status(state, labels)
        unmet_deps = [
            dep
            for dep in spec.depends_on
            if str(states_by_ref.get(dep, {}).get("state", "unknown")).lower() != "closed"
        ]
        deps_satisfied = len(unmet_deps) == 0

        if status == "status/blocked" and deps_satisfied:
            unblocked_but_labeled_blocked.append(spec.ref)
        if status in ("status/in-progress", "status/ready") and not deps_satisfied:
            premature_in_progress.append(f"{spec.ref} (waiting on {', '.join(unmet_deps)})")
        if spec.required_for_v1 and state != "closed":
            open_blockers.append(spec.ref)

        bucket = wave_totals.setdefault(spec.wave, {"total": 0, "closed": 0})
        bucket["total"] += 1
        if state == "closed":
            bucket["closed"] += 1

        issue_reports.append(
            {
                "ref": spec.ref,
                "wave": spec.wave,
                "phase": spec.phase,
                "test_range": spec.test_range,
                "state": state,
                "status": status,
                "labels": labels,
                "depends_on": list(spec.depends_on),
                "unmet_deps": unmet_deps,
                "deps_satisfied": deps_satisfied,
                "required_for_v1": spec.required_for_v1,
                "url": url,
            }
        )

    total_required = sum(1 for spec in specs if spec.required_for_v1)
    closed_required = sum(
        1
        for rep in issue_reports
        if rep["required_for_v1"] and rep["state"] == "closed"
    )
    e2e_all_pass = all(str(v).upper() == "PASS" for v in e2e.values()) and len(e2e) > 0
    go_decision = (
        len(missing_refs) == 0
        and len(open_blockers) == 0
        and e2e_all_pass
    )

    wave_summary = {
        wave: {
            "closed": counts["closed"],
            "total": counts["total"],
            "pct": round((counts["closed"] / counts["total"]) * 100, 1) if counts["total"] else 0.0,
        }
        for wave, counts in sorted(wave_totals.items())
    }

    return {
        "generated_at": timestamp,
        "epic": "JZacharie/Section-9#1",
        "decision": "GO" if go_decision else "NO-GO",
        "completion": {
            "closed": closed_required,
            "total": total_required,
            "pct": round((closed_required / total_required) * 100, 1) if total_required else 0.0,
        },
        "waves": wave_summary,
        "e2e": e2e,
        "issues": issue_reports,
        "open_blockers": open_blockers,
        "missing_refs": missing_refs,
        "drift": {
            "unblocked_but_labeled_blocked": unblocked_but_labeled_blocked,
            "premature_in_progress": premature_in_progress,
        },
    }


def render_markdown(report: dict[str, Any]) -> str:
    comp = report["completion"]
    lines = [
        f"# Section 9 V1 Production Readiness Report (`{report['generated_at']}`)",
        "",
        f"- **EPIC:** `{report['epic']}`",
        f"- **Gate Decision:** **`{report['decision']}`**",
        f"- **Child Issues Closed:** **{comp['closed']} / {comp['total']} ({comp['pct']}%)**",
        "",
        "## Progress by Wave",
        "",
        "| Wave | Closed | Total | Completion |",
        "|---|---:|---:|---:|",
    ]
    for wave, data in report["waves"].items():
        lines.append(f"| Wave {wave} | {data['closed']} | {data['total']} | {data['pct']}% |")

    lines.extend(
        [
            "",
            "## Child Issues Matrix",
            "",
            "| Wave | Phase | Issue | Tests | Status | Unmet Dependencies |",
            "|---|---|---|---|---|---|",
        ]
    )
    for item in report["issues"]:
        unmet = ", ".join(f"`{dep}`" for dep in item["unmet_deps"]) if item["unmet_deps"] else "—"
        lines.append(
            f"| {item['wave']} | {item['phase']} | `{item['ref']}` | `{item['test_range']}` | `{item['status']}` | {unmet} |"
        )

    lines.extend(["", "## E2E SIT Campaign (Wave D)", "", "| Scenario | Status |", "|---|---|"])
    for key, val in report["e2e"].items():
        lines.append(f"| `{key}` | `{val}` |")

    drift = report["drift"]
    if drift["unblocked_but_labeled_blocked"] or drift["premature_in_progress"]:
        lines.extend(["", "## Dependency Label Drift Warnings", ""])
        for ref in drift["unblocked_but_labeled_blocked"]:
            lines.append(f"- `{ref}` has all dependencies closed but is still labeled `status/blocked`.")
        for msg in drift["premature_in_progress"]:
            lines.append(f"- `{msg}` is active before its dependencies are closed.")

    return "\n".join(lines) + "\n"


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Verify Section 9 V1 Production Readiness gate.")
    parser.add_argument(
        "--snapshot",
        help="Read issue states from a local JSON snapshot instead of calling gh api.",
    )
    parser.add_argument(
        "--e2e-status",
        action="append",
        default=[],
        metavar="ID=STATUS",
        help="Override E2E scenario status (e.g. T-E2E-01=PASS). Repeatable.",
    )
    parser.add_argument("--output-json", help="Write full JSON report to this path.")
    parser.add_argument("--output-md", help="Write Markdown report to this path.")
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Exit non-zero (code 2) if decision is NO-GO.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)

    e2e_results = {"T-E2E-01": "PENDING", "T-E2E-02": "PENDING"}
    for pair in args.e2e_status:
        if "=" not in pair:
            print(f"ERROR: invalid --e2e-status value '{pair}', expected ID=STATUS", file=sys.stderr)
            return 1
        key, value = pair.split("=", 1)
        e2e_results[key.strip()] = value.strip().upper()

    try:
        if args.snapshot:
            states = load_snapshot(args.snapshot)
        else:
            states = {spec.ref: fetch_issue_state(spec) for spec in V1_CHILD_ISSUES}
    except (OSError, ValueError, json.JSONDecodeError, subprocess.SubprocessError) as exc:
        print(f"ERROR: failed to load issue states: {exc}", file=sys.stderr)
        return 1

    report = evaluate_readiness(states, e2e_results=e2e_results)
    markdown = render_markdown(report)

    if args.output_json:
        with open(args.output_json, "w", encoding="utf-8") as fh:
            json.dump(report, fh, indent=2)
            fh.write("\n")

    if args.output_md:
        with open(args.output_md, "w", encoding="utf-8") as fh:
            fh.write(markdown)

    print(markdown, end="")
    if args.strict and report["decision"] != "GO":
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
