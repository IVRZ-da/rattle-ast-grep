"""Provenienz: Manifest, Build-Stempel und validate_pack.py muessen zusammenpassen."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
MANIFEST = json.loads((REPO_ROOT / "manifest.json").read_text(encoding="utf-8"))


def _stamp() -> dict[str, str]:
    out = {}
    for line in (REPO_ROOT / "rattle.so.version").read_text(encoding="utf-8").splitlines():
        if "=" in line:
            key, value = line.split("=", 1)
            out[key.strip()] = value.strip()
    return out


def test_manifest_matches_stamp() -> None:
    stamp = _stamp()
    assert MANIFEST["library_sha256"] == stamp["sha256"]
    assert MANIFEST["grammar_version"] == stamp["grammar_version"]
    assert stamp.get("grammar_commit")
    assert "-O2" in stamp["flags"]


def test_validate_pack_script_passes() -> None:
    result = subprocess.run(
        [sys.executable, str(REPO_ROOT / "tools" / "validate_pack.py")],
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert result.returncode == 0, result.stderr
    assert "OK: pack rattle" in result.stdout


def test_validate_pack_detects_tampered_sha(tmp_path) -> None:
    for name in ("manifest.json", "sgconfig.yml", "VERSION", "rattle.so.version"):
        shutil.copy2(REPO_ROOT / name, tmp_path / name)
    shutil.copy2(REPO_ROOT / "rattle.so", tmp_path / "rattle.so")
    manifest = json.loads((tmp_path / "manifest.json").read_text(encoding="utf-8"))
    manifest["library_sha256"] = "0" * 64
    (tmp_path / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    result = subprocess.run(
        [sys.executable, str(REPO_ROOT / "tools" / "validate_pack.py"), "--root", str(tmp_path)],
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert result.returncode == 1
    assert "library_sha256" in result.stderr
