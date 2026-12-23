#!/usr/bin/env python3
"""Synchronise section9-architecture (index.html + assets/) vers jo3/values/ai/section9/manifests/
et met à jour checksum/configmaps dans deployment.yaml pour déclencher un RollingUpdate (1 -> 2 -> 1).
"""
import base64
import hashlib
import re
from pathlib import Path

SRC = Path(__file__).resolve().parent.parent / "site"
DST = Path(__file__).resolve().parent.parent.parent / "jo3" / "values" / "ai" / "section9" / "manifests"


def sync_html() -> bytes:
    html_lines = (SRC / "index.html").read_text(encoding="utf-8").splitlines()
    out = [
        "apiVersion: v1",
        "kind: ConfigMap",
        "metadata:",
        "  name: section9-html",
        "  namespace: section9",
        "  labels:",
        "    app: section9",
        "data:",
        "  index.html: |",
    ]
    out.extend("    " + ln if ln else "" for ln in html_lines)
    data = ("\n".join(out) + "\n").encode("utf-8")
    (DST / "configmap-html.yaml").write_bytes(data)
    return data


def sync_assets() -> bytes:
    import yaml

    assets_dir = SRC / "assets"
    cm_path = DST / "configmap-assets.yaml"
    existing = yaml.safe_load(cm_path.read_text(encoding="utf-8")).get("binaryData", {})
    keep = {
        "agent-code-reviewer.jpg", "agent-incident-responder.jpg", "agent-k8s-diagnostician.jpg",
        "agent-finops.svg", "agent-news-curator.svg", "agent-security-posture.svg",
        "amaraki.jpg", "antigravity-cli.jpg", "antigravity-dev.jpg", "antigravity-pr-updater.jpg",
        "iris.jpg", "kusanagi.jpg", "mnemosyne.jpg", "moshi.jpg",
        "opencode-mail.jpg", "pylos.jpg", "worker-google.jpg",
    }
    lines = [
        "apiVersion: v1",
        "kind: ConfigMap",
        "metadata:",
        "  name: section9-assets",
        "  namespace: section9",
        "  labels:",
        "    app: section9",
        "binaryData:",
    ]
    for name in sorted(keep):
        p = assets_dir / name
        if p.exists() and p.stat().st_size <= 100_000:
            b64 = base64.b64encode(p.read_bytes()).decode("ascii")
        elif name in existing:
            b64 = existing[name]
        else:
            b64 = base64.b64encode(p.read_bytes()).decode("ascii")
        lines.append(f"  {name}: {b64}")
    data = ("\n".join(lines) + "\n").encode("utf-8")
    if len(data) >= 1_048_576:
        raise RuntimeError(f"configmap-assets.yaml dépasse 1 MiB ({len(data)} octets)")
    cm_path.write_bytes(data)
    return data


def update_deployment_checksum(html_bytes: bytes, assets_bytes: bytes) -> str:
    digest = hashlib.sha256(html_bytes + assets_bytes).hexdigest()[:16]
    dep_path = DST / "deployment.yaml"
    text = dep_path.read_text(encoding="utf-8")
    updated, count = re.subn(
        r'(checksum/configmaps:\s*)"[0-9a-f]+"',
        rf'\1"{digest}"',
        text,
    )
    if count != 1:
        raise RuntimeError("Annotation checksum/configmaps introuvable dans deployment.yaml")
    dep_path.write_text(updated, encoding="utf-8")
    return digest


def main() -> None:
    html_bytes = sync_html()
    assets_bytes = sync_assets()
    digest = update_deployment_checksum(html_bytes, assets_bytes)
    print(f"Sync OK -> checksum/configmaps={digest} (assets={len(assets_bytes)} B, html={len(html_bytes)} B)")


if __name__ == "__main__":
    main()
