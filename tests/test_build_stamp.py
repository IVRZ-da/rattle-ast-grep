"""Stempel und Reproduzierbarkeit des Rattle-ast-grep-Library-Builds."""

from __future__ import annotations

import hashlib
import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]


def _parse_stamp(path: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if "=" not in line:
            continue
        key, value = line.split("=", 1)
        out[key.strip()] = value.strip()
    return out


def test_stamp_fields_present() -> None:
    stamp = _parse_stamp(REPO_ROOT / "rattle.so.version")
    for key in ("grammar_version", "grammar_commit", "sha256", "flags"):
        assert stamp.get(key), f"Feld fehlt: {key}"
    assert re.fullmatch(r"\d+\.\d+\.\d+", stamp["grammar_version"])
    assert re.fullmatch(r"[0-9a-f]{64}", stamp["sha256"])
    assert "-O2" in stamp["flags"]


def test_stamp_sha_matches_library() -> None:
    stamp = _parse_stamp(REPO_ROOT / "rattle.so.version")
    lib = REPO_ROOT / "rattle.so"
    data = lib.read_bytes()
    assert data[:4] == b"\x7fELF", "rattle.so ist kein ELF-Binary"
    assert len(data) > 500_000
    assert hashlib.sha256(data).hexdigest() == stamp["sha256"]


def test_build_is_reproducible(tmp_path) -> None:
    grammar = Path(
        os.environ.get("RATTLE_GRAMMAR_DIR", str(REPO_ROOT.parent / "tree-sitter-rattle"))
    )
    if not (grammar / "scripts" / "build_ast_grep_lib.sh").is_file():
        pytest.skip("tree-sitter-rattle nicht gefunden")
    if not shutil.which("gcc"):
        pytest.skip("gcc nicht installiert")
    env = os.environ.copy()
    env["GRAMMAR_DIR"] = str(grammar)
    env["CC"] = "gcc"
    result = subprocess.run(
        ["bash", str(REPO_ROOT / "scripts" / "build.sh"), str(tmp_path)],
        capture_output=True,
        text=True,
        timeout=180,
        env=env,
    )
    assert result.returncode == 0, result.stderr
    assert (tmp_path / "rattle.so").is_file()
    fresh = _parse_stamp(tmp_path / "rattle.so.version")
    shipped = _parse_stamp(REPO_ROOT / "rattle.so.version")
    # Ein paralleler Edit (z.B. README) im Grammar-Checkout markiert den Stamp
    # als "+dirty"; entscheidend sind derselbe Commit, Flags und Binary-sha.
    fresh["grammar_commit"] = fresh["grammar_commit"].removesuffix("+dirty")
    shipped["grammar_commit"] = shipped["grammar_commit"].removesuffix("+dirty")
    assert fresh == shipped
