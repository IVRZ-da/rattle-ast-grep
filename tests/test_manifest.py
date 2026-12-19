"""Manifest und sgconfig des Rattle-ast-grep-Packs."""

from __future__ import annotations

import json
import re
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parents[1]
MANIFEST = json.loads((REPO_ROOT / "manifest.json").read_text(encoding="utf-8"))
SGCONFIG = yaml.safe_load((REPO_ROOT / "sgconfig.yml").read_text(encoding="utf-8"))


def test_manifest_schema_and_files() -> None:
    assert MANIFEST["schema"] == 1
    assert MANIFEST["name"] == "rattle"
    assert MANIFEST["extensions"] == ["rt"]
    assert isinstance(MANIFEST["expando_char"], str)
    assert len(MANIFEST["expando_char"]) == 1
    assert re.fullmatch(r"[0-9a-f]{64}", MANIFEST["library_sha256"])
    assert (REPO_ROOT / MANIFEST["library"]).is_file()
    assert (REPO_ROOT / MANIFEST["config"]).is_file()
    assert MANIFEST["version"] == (REPO_ROOT / "VERSION").read_text(encoding="utf-8").strip()


def test_sgconfig_matches_manifest() -> None:
    entry = SGCONFIG["customLanguages"][MANIFEST["name"]]
    assert entry["libraryPath"] == MANIFEST["library"]
    assert entry["extensions"] == MANIFEST["extensions"]
    assert entry["expandoChar"] == MANIFEST["expando_char"]
    assert entry["languageSymbol"] == f"tree_sitter_{MANIFEST['name']}"
