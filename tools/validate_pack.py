#!/usr/bin/env python3
"""Validate the Rattle ast-grep language pack.

Checks manifest.json, rattle.so, rattle.so.version, VERSION and sgconfig.yml
against each other. Exit code 0 = pack consistent, 1 = errors printed.

Usage: python3 tools/validate_pack.py [--root PATH]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

DEFAULT_ROOT = Path(__file__).resolve().parents[1]
REQUIRED_STAMP_KEYS = ("grammar_version", "grammar_commit", "sha256", "flags")


def _parse_stamp(path: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if "=" not in line:
            continue
        key, value = line.split("=", 1)
        out[key.strip()] = value.strip()
    return out


def _safe_rel(root: Path, rel: object) -> Path | None:
    if not isinstance(rel, str) or not rel:
        return None
    p = Path(rel)
    if p.is_absolute() or ".." in p.parts:
        return None
    return root / p


def validate(root: Path) -> list[str]:
    errors: list[str] = []
    manifest_path = root / "manifest.json"
    if not manifest_path.is_file():
        return [f"manifest.json fehlt: {manifest_path}"]
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [f"manifest.json unlesbar: {exc}"]
    if not isinstance(manifest, dict):
        return ["manifest.json ist kein JSON-Objekt"]

    if manifest.get("schema") != 1:
        errors.append("manifest.schema muss 1 sein")
    name = manifest.get("name")
    if not isinstance(name, str) or not re.fullmatch(r"[a-z][a-z0-9_-]*", name):
        errors.append("manifest.name ungueltig")
        name = ""
    extensions = manifest.get("extensions")
    if (
        not isinstance(extensions, list)
        or not extensions
        or not all(isinstance(e, str) and e and "." not in e for e in extensions)
    ):
        errors.append("manifest.extensions muss eine nicht-leere Liste von Endungen sein")
    expando = manifest.get("expando_char")
    if not isinstance(expando, str) or len(expando) != 1:
        errors.append("manifest.expando_char muss genau ein Zeichen sein")

    version_file = root / "VERSION"
    if version_file.is_file():
        version = version_file.read_text(encoding="utf-8").strip()
        if manifest.get("version") != version:
            errors.append(
                f"manifest.version {manifest.get('version')!r} != VERSION {version!r}"
            )
    else:
        errors.append("VERSION fehlt")

    stamp_path = root / "rattle.so.version"
    stamp: dict[str, str] = {}
    if stamp_path.is_file():
        stamp = _parse_stamp(stamp_path)
        for key in REQUIRED_STAMP_KEYS:
            if not stamp.get(key):
                errors.append(f"rattle.so.version: Feld fehlt: {key}")
    else:
        errors.append("rattle.so.version fehlt")

    lib = _safe_rel(root, manifest.get("library"))
    if lib is None:
        errors.append("manifest.library ungueltig (relativer Pfad erwartet)")
    elif not lib.is_file():
        errors.append(f"Library fehlt: {lib}")
    else:
        digest = hashlib.sha256(lib.read_bytes()).hexdigest()
        if manifest.get("library_sha256") != digest:
            errors.append(
                "manifest.library_sha256 passt nicht zur Library "
                f"({manifest.get('library_sha256')} != {digest})"
            )
        if stamp.get("sha256") and stamp["sha256"] != digest:
            errors.append("rattle.so.version sha256 passt nicht zur Library")

    if manifest.get("grammar_version") != stamp.get("grammar_version"):
        errors.append(
            "manifest.grammar_version != rattle.so.version grammar_version "
            f"({manifest.get('grammar_version')!r} != {stamp.get('grammar_version')!r})"
        )

    config = _safe_rel(root, manifest.get("config"))
    if config is None:
        errors.append("manifest.config ungueltig")
    elif not config.is_file():
        errors.append(f"sgconfig fehlt: {config}")
    else:
        text = config.read_text(encoding="utf-8")
        if not name or f"  {name}:" not in text:
            errors.append(f"sgconfig definiert customLanguages.{name} nicht")
        if f"libraryPath: {manifest.get('library')}" not in text:
            errors.append("sgconfig libraryPath passt nicht zu manifest.library")
        if isinstance(extensions, list) and f"extensions: [{', '.join(extensions)}]" not in text:
            errors.append("sgconfig extensions passt nicht zu manifest.extensions")
        if isinstance(expando, str) and f'expandoChar: "{expando}"' not in text:
            errors.append("sgconfig expandoChar passt nicht zu manifest.expando_char")
        if name and f"languageSymbol: tree_sitter_{name}" not in text:
            errors.append("sgconfig languageSymbol fehlt oder passt nicht")

    rules_dir = manifest.get("rules_dir")
    if rules_dir is not None:
        p = _safe_rel(root, rules_dir)
        if p is None or not p.is_dir():
            errors.append(f"manifest.rules_dir fehlt oder ungueltig: {rules_dir!r}")
    outline = manifest.get("outline")
    if outline is not None:
        p = _safe_rel(root, outline)
        if p is None or not p.is_file():
            errors.append(f"manifest.outline fehlt oder ungueltig: {outline!r}")

    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=str(DEFAULT_ROOT))
    args = parser.parse_args(argv)
    root = Path(args.root).resolve()
    errors = validate(root)
    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1
    manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
    print(f"OK: pack {manifest['name']} {manifest.get('version')} konsistent")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
