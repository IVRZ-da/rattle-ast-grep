"""install-local.sh: kopiert das Pack real (keine Symlinks) und legt den Launcher an."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "scripts" / "install-local.sh"
PACK_FILES = ("manifest.json", "sgconfig.yml", "rattle.so", "rattle.so.version", "VERSION")


def _install(dest: Path, bin_dir: Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        [
            "bash",
            str(SCRIPT),
            "--dest",
            str(dest),
            "--bin-dir",
            str(bin_dir),
        ],
        capture_output=True,
        text=True,
        timeout=60,
    )


def test_install_copies_pack_and_launcher(tmp_path) -> None:
    dest = tmp_path / "data" / "rattle"
    bin_dir = tmp_path / "bin"
    result = _install(dest, bin_dir)
    assert result.returncode == 0, result.stderr
    for name in PACK_FILES:
        target = dest / name
        assert target.is_file(), f"fehlt: {target}"
        assert not target.is_symlink(), f"Symlink statt Kopie: {target}"
        assert target.read_bytes() == (REPO_ROOT / name).read_bytes() or name.endswith(
            (".json", ".yml", ".version")
        )
    launcher = bin_dir / "rattle-ast-grep"
    assert launcher.is_file() and os.access(launcher, os.X_OK)
    text = launcher.read_text(encoding="utf-8")
    assert str(dest) in text
    assert "--custom-languages allow" in text

    validate = subprocess.run(
        [
            sys.executable,
            str(REPO_ROOT / "tools" / "validate_pack.py"),
            "--root",
            str(dest),
        ],
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert validate.returncode == 0, validate.stderr


def test_install_syncs_optional_dirs_without_stale_files(tmp_path) -> None:
    dest = tmp_path / "dest"
    (dest / "rules").mkdir(parents=True)
    (dest / "rules" / "old.yml").write_text("id: stale\n", encoding="utf-8")
    (dest / "leftover.txt").write_text("stale\n", encoding="utf-8")
    result = _install(dest, tmp_path / "bin")
    assert result.returncode == 0, result.stderr
    assert not (dest / "rules" / "old.yml").exists()
    if not (REPO_ROOT / "rules").is_dir():
        assert not (dest / "rules").exists()


def test_launcher_uses_pack_config(tmp_path) -> None:
    env = os.environ.copy()
    env["PATH"] = f"{Path.home() / '.local' / 'bin'}:{env.get('PATH', '')}"
    if shutil.which("ast-grep", path=env["PATH"]) is None:
        pytest.skip("ast-grep CLI nicht installiert")
    dest = tmp_path / "pack"
    bin_dir = tmp_path / "bin"
    assert _install(dest, bin_dir).returncode == 0
    src = tmp_path / "x.rt"
    src.write_text("fn main() {\n    let a = b;\n}\n", encoding="utf-8")
    result = subprocess.run(
        [
            str(bin_dir / "rattle-ast-grep"),
            "run",
            "--pattern",
            "let $V = $E;",
            "--lang",
            "rattle",
            "--globs",
            "*.rt",
            "--json=compact",
            str(src),
        ],
        capture_output=True,
        text=True,
        timeout=30,
        env=env,
    )
    assert result.returncode == 0, result.stderr
    matches = json.loads(result.stdout or "[]")
    assert len(matches) == 1
    assert matches[0]["language"] == "rattle"
