#!/usr/bin/env python3
"""Unit tests for scripts/verify_v1_readiness.py."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import verify_v1_readiness as v1  # noqa: E402


def _make_states(closed_refs: set[str], extra_labels: dict[str, list[str]] | None = None) -> dict[str, dict]:
    extra = extra_labels or {}
    out: dict[str, dict] = {}
    for spec in v1.V1_CHILD_ISSUES:
        is_closed = spec.ref in closed_refs
        out[spec.ref] = {
            "ref": spec.ref,
            "state": "closed" if is_closed else "open",
            "title": spec.title,
            "labels": [] if is_closed else extra.get(spec.ref, ["status/ready"]),
            "url": f"https://github.com/{spec.repo}/issues/{spec.number}",
        }
    return out


class TestVerifyV1Readiness(unittest.TestCase):
    def test_no_go_when_wave_b_and_c_open(self) -> None:
        closed = {
            "JZacharie/jo3#465",
            "JZacharie/Pylos#299",
            "JZacharie/Amaraki#104",
            "JZacharie/Mnemosyne#96",
        }
        states = _make_states(
            closed,
            extra_labels={
                "JZacharie/Mnemosyne#92": ["status/in-progress"],
                "JZacharie/Mnemosyne#93": ["status/blocked"],
                "JZacharie/Mnemosyne#94": ["status/blocked"],
                "JZacharie/Mnemosyne#95": ["status/ready"],
                "JZacharie/Kusanagi#247": ["status/blocked"],
                "JZacharie/Togusa#7": ["status/in-progress"],
                "JZacharie/jo3#467": ["status/ready"],
                "JZacharie/Mnemosyne#98": ["status/blocked"],
            },
        )
        report = v1.evaluate_readiness(states, generated_at="2026-12-24T01:25:00Z")
        self.assertEqual(report["decision"], "NO-GO")
        self.assertEqual(report["completion"]["closed"], 4)
        self.assertEqual(report["completion"]["total"], 12)
        self.assertEqual(report["waves"]["A"]["pct"], 100.0)
        self.assertEqual(report["waves"]["B"]["closed"], 1)
        self.assertEqual(report["waves"]["C"]["closed"], 0)
        self.assertEqual(len(report["open_blockers"]), 8)
        self.assertEqual(report["drift"]["unblocked_but_labeled_blocked"], [])
        self.assertEqual(report["drift"]["premature_in_progress"], [])

    def test_go_only_when_all_issues_closed_and_e2e_pass(self) -> None:
        all_refs = {spec.ref for spec in v1.V1_CHILD_ISSUES}
        states = _make_states(all_refs)

        pending = v1.evaluate_readiness(states)
        self.assertEqual(pending["decision"], "NO-GO")

        partial = v1.evaluate_readiness(states, e2e_results={"T-E2E-01": "PASS", "T-E2E-02": "FAIL"})
        self.assertEqual(partial["decision"], "NO-GO")

        full = v1.evaluate_readiness(states, e2e_results={"T-E2E-01": "PASS", "T-E2E-02": "PASS"})
        self.assertEqual(full["decision"], "GO")
        self.assertEqual(full["completion"]["pct"], 100.0)

    def test_detects_dependency_label_drift(self) -> None:
        closed = {"JZacharie/jo3#465", "JZacharie/Mnemosyne#96"}
        states = _make_states(
            closed,
            extra_labels={
                "JZacharie/Mnemosyne#92": ["status/blocked"],  # deps satisfied!
                "JZacharie/Kusanagi#247": ["status/in-progress"],  # Mnemosyne#95 still open!
            },
        )
        report = v1.evaluate_readiness(states)
        self.assertIn("JZacharie/Mnemosyne#92", report["drift"]["unblocked_but_labeled_blocked"])
        self.assertTrue(
            any("JZacharie/Kusanagi#247" in msg for msg in report["drift"]["premature_in_progress"])
        )

    def test_missing_ref_forces_no_go(self) -> None:
        all_refs = {spec.ref for spec in v1.V1_CHILD_ISSUES}
        states = _make_states(all_refs)
        del states["JZacharie/jo3#467"]
        report = v1.evaluate_readiness(states, e2e_results={"T-E2E-01": "PASS", "T-E2E-02": "PASS"})
        self.assertEqual(report["decision"], "NO-GO")
        self.assertEqual(report["missing_refs"], ["JZacharie/jo3#467"])

    def test_cli_offline_snapshot_and_strict_exit(self) -> None:
        closed = {"JZacharie/jo3#465"}
        states = _make_states(closed)
        with tempfile.TemporaryDirectory() as tmp:
            snap_path = Path(tmp) / "snapshot.json"
            out_json = Path(tmp) / "report.json"
            out_md = Path(tmp) / "report.md"
            snap_path.write_text(json.dumps({"issues": list(states.values())}), encoding="utf-8")

            rc = v1.main(
                [
                    "--snapshot",
                    str(snap_path),
                    "--output-json",
                    str(out_json),
                    "--output-md",
                    str(out_md),
                    "--strict",
                ]
            )
            self.assertEqual(rc, 2)
            parsed = json.loads(out_json.read_text(encoding="utf-8"))
            self.assertEqual(parsed["decision"], "NO-GO")
            md_text = out_md.read_text(encoding="utf-8")
            self.assertIn("Gate Decision:", md_text)
            self.assertIn("Wave A", md_text)


if __name__ == "__main__":
    unittest.main()
