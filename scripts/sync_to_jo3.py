#!/usr/bin/env python3
"""Synchronise le site Section-9 vers jo3/values/ai/section9/manifests/ :

- configmap-html.yaml             : contenu de site/index.html          -> section9-html
- configmap-assets.yaml           : assets photos (jpg/png/...)         -> section9-assets
- configmap-assets-diagrams.yaml  : assets texte/diagrammes (svg,       -> section9-assets-diagrams
                                    excalidraw, drawio, js, ...)
- deployment.yaml                 : annotation checksum/configmaps       (déclenche le RollingUpdate)

Les deux ConfigMaps d'assets sont séparés car un ConfigMap Kubernetes plafonne à 1 MiB
(CM_LIMIT) : les photos (binaire, ~970 Ko) et les diagrammes (texte, ~780 Ko)
ne tiennent pas tous dans un seul objet. Le deployment les fusionne dans un emptyDir
via un conteneur d'initialisation (voir jo3/values/ai/section9/manifests/deployment.yaml).

Règles pour chaque asset référencé par les pages site/*.html :
- présent dans site/assets et <= INLINE_LIMIT octets      -> b64 frais du source ;
- > INLINE_LIMIT et déjà dans un ConfigMap existant       -> réutilisation du b64 optimisé ;
- > INLINE_LIMIT et absent des ConfigMaps                 -> "stretch" : inclus seulement
                                                             s'il reste de la marge dans le CM,
                                                             sinon ignoré avec un warning ;
- absent de site/assets mais présent dans un ConfigMap    -> réutilisation de la version existante ;
- introuvable partout                                     -> ignoré avec un warning ;
- clé du ConfigMap existant non référencée par aucune page -> supprimée (orpheline).
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import re
import sys
from pathlib import Path

import yaml

SRC = Path(__file__).resolve().parent.parent / "site"
DST = Path(__file__).resolve().parent.parent.parent / "jo3" / "values" / "ai" / "section9" / "manifests"

HTML_PAGES = ("index.html", "fr.html", "status.html", "cyberpunk.html")
ASSET_REF = re.compile(r"assets/([A-Za-z0-9._-]+)")

CM_LIMIT = 1_048_576     # limite Kubernetes d'un ConfigMap (1 MiB)
INLINE_LIMIT = 100_000   # au-delà : préfère réutiliser la version optimisée du ConfigMap
KEY_OVERHEAD = 48        # estimation coût YAML d'une clé "  nom: <b64>\n"

PHOTO_EXT = {".jpg", ".jpeg", ".png", ".gif", ".webp", ".ico", ".bmp", ".tiff"}

CM_NAME_PHOTOS = "section9-assets"
CM_NAME_DIAGRAMS = "section9-assets-diagrams"
FILE_PHOTOS = "configmap-assets.yaml"
FILE_DIAGRAMS = "configmap-assets-diagrams.yaml"


def discover_assets() -> dict[str, set[str]]:
    """Retourne {nom_asset: pages du site qui le référencent}."""
    refs: dict[str, set[str]] = {}
    for page in HTML_PAGES:
        path = SRC / page
        if not path.exists():
            continue
        for match in ASSET_REF.finditer(path.read_text(encoding="utf-8")):
            refs.setdefault(match.group(1), set()).add(page)
    return refs


def load_existing() -> dict[str, str]:
    """Fusionne le binaryData des deux ConfigMaps d'assets s'ils existent."""
    existing: dict[str, str] = {}
    for fname in (FILE_PHOTOS, FILE_DIAGRAMS):
        path = DST / fname
        if not path.exists():
            continue
        try:
            doc = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        except yaml.YAMLError:
            continue
        existing.update(doc.get("binaryData") or {})
    return existing


def partition(name: str) -> str:
    return "photos" if Path(name).suffix.lower() in PHOTO_EXT else "diagrams"


def render_cm(cm_name: str, entries: list[tuple[str, str, str]]) -> bytes:
    lines = [
        "apiVersion: v1",
        "kind: ConfigMap",
        "metadata:",
        f"  name: {cm_name}",
        "  namespace: section9",
        "  labels:",
        "    app: section9",
        "binaryData:",
    ]
    for name, b64, _origin in entries:
        lines.append(f"  {name}: {b64}")
    return ("\n".join(lines) + "\n").encode("utf-8")


def plan_partition(
    refs: dict[str, set[str]], existing: dict[str, str], excluded: set[str], part: str
) -> tuple[list[tuple[str, str, str]], list[str], bytes]:
    """Construit le plan d'un ConfigMap : (entries, warnings, cm_bytes).

    entries = (nom, b64, origine) ; origine in {source, reused, source-large}.
    Les clés existantes non maintenues dans entries sont supprimées (orphelines).
    """
    core: list[tuple[str, str, str]] = []
    stretch: list[tuple[str, str, int]] = []   # (nom, b64, taille_source)
    warnings: list[str] = []

    for name in sorted(refs):
        if partition(name) != part:
            continue
        if name in excluded:
            warnings.append(f"exclu (--exclude) : {name}")
            continue
        path = SRC / "assets" / name
        if path.exists():
            raw = path.read_bytes()
            if len(raw) <= INLINE_LIMIT:
                core.append((name, base64.b64encode(raw).decode("ascii"), "source"))
            elif name in existing:
                core.append((name, existing[name], "reused"))
                warnings.append(
                    f"{name} ({len(raw):,} B) > {INLINE_LIMIT:,} B : version optimisée du ConfigMap réutilisée"
                )
            else:
                stretch.append((name, base64.b64encode(raw).decode("ascii"), len(raw)))
        elif name in existing:
            core.append((name, existing[name], "reused"))
            warnings.append(f"{name} absent de site/assets mais présent dans un ConfigMap : version existante réutilisée")
        else:
            warnings.append(f"{name} référencé par le site mais introuvable (source et ConfigMaps) : ignoré")

    # Les "stretch" (gros fichiers hors ConfigMap) ne sont ajoutés que s'il reste de la marge.
    entries = list(core)
    size = len(render_cm(CM_NAME_DIAGRAMS if part == "diagrams" else CM_NAME_PHOTOS, core))
    for name, b64, raw in stretch:
        if size + len(b64) + KEY_OVERHEAD < CM_LIMIT:
            entries.append((name, b64, "source-large"))
            size += len(b64) + KEY_OVERHEAD
            warnings.append(f"{name} ({raw:,} B) inclus (marge CM restante)")
        else:
            warnings.append(f"{name} ({raw:,} B) trop volumineux : ignoré (budget CM atteint)")

    kept = {name for name, _, _ in entries}
    for name in sorted(set(existing) - kept):
        if name in excluded or partition(name) != part:
            continue   # géré dans l'autre ConfigMap ou déjà signalé
        warnings.append(f"supprimé du ConfigMap (non référencé par aucune page) : {name}")

    cm_bytes = render_cm(CM_NAME_DIAGRAMS if part == "diagrams" else CM_NAME_PHOTOS, entries)
    if len(cm_bytes) >= CM_LIMIT:
        raise RuntimeError(
            f"{CM_NAME_DIAGRAMS if part == 'diagrams' else CM_NAME_PHOTOS} dépasserait la limite de 1 MiB "
            f"({len(cm_bytes):,} B) même sans les stretch — utiliser --exclude"
        )
    return entries, warnings, cm_bytes


def build_html_cm_bytes() -> bytes:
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
    return ("\n".join(out) + "\n").encode("utf-8")


def sync_html() -> bytes:
    data = build_html_cm_bytes()
    (DST / "configmap-html.yaml").write_bytes(data)
    return data


def update_deployment_checksum(html_bytes: bytes, photos_bytes: bytes, diagrams_bytes: bytes) -> str:
    digest = hashlib.sha256(html_bytes + photos_bytes + diagrams_bytes).hexdigest()[:16]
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


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true", help="affiche le plan sans écrire")
    parser.add_argument("--exclude", action="append", default=[], metavar="NOM",
                        help="retire un asset des ConfigMaps pour libérer du budget (répétable)")
    args = parser.parse_args()

    if not DST.is_dir():
        print(f"ERREUR : répertoire cible introuvable : {DST}", file=sys.stderr)
        return 1

    refs = discover_assets()
    existing = load_existing()
    excluded = set(args.exclude)

    plans: dict[str, tuple[list, list, bytes]] = {}
    for part in ("photos", "diagrams"):
        try:
            plans[part] = plan_partition(refs, existing, excluded, part)
        except RuntimeError as exc:
            print(f"ERREUR : {exc}", file=sys.stderr)
            return 2

    print("=== Plan assets (2 ConfigMaps) ===")
    for part, cm_name in (("photos", CM_NAME_PHOTOS), ("diagrams", CM_NAME_DIAGRAMS)):
        entries, warnings, cm_bytes = plans[part]
        print(f"\n[{cm_name}] {len(entries)} clés, {len(cm_bytes):,} B "
              f"(limite {CM_LIMIT:,} B, marge {CM_LIMIT - len(cm_bytes):,} B)")
        for name, b64, origin in entries:
            print(f"  {origin:12} {len(b64):>8,} B  {name}")
        for warning in warnings:
            print(f"  WARN : {warning}")

    html_bytes = build_html_cm_bytes()
    photos_bytes = plans["photos"][2]
    diagrams_bytes = plans["diagrams"][2]
    digest = hashlib.sha256(html_bytes + photos_bytes + diagrams_bytes).hexdigest()[:16]

    if args.dry_run:
        print(f"\nDRY-RUN : rien écrit. checksum/configmaps cible = {digest}")
        return 0

    html_data = sync_html()
    (DST / FILE_PHOTOS).write_bytes(photos_bytes)
    (DST / FILE_DIAGRAMS).write_bytes(diagrams_bytes)
    digest = update_deployment_checksum(html_data, photos_bytes, diagrams_bytes)
    print(f"\nSync OK -> checksum/configmaps={digest} "
          f"(html={len(html_data):,} B, photos={len(photos_bytes):,} B, "
          f"diagrams={len(diagrams_bytes):,} B)")
    return 0


if __name__ == "__main__":
    sys.exit(main())