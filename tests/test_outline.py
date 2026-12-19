"""Outline-Rules fuer Rattle (ast-grep outline ab CLI 0.51.3)."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest
import yaml

REPO_ROOT = Path(__file__).resolve().parents[1]
SAMPLE = """pub struct Even {
    n: u8,
}

pub fn max(x: u8, y: u8) -> u8
    requires { x > 0 }
{
    x
}

fn helper(x: u8) -> u8 {
    x
}
"""


def _cli() -> str:
    env_path = f"{Path.home() / '.local' / 'bin'}:{os.environ.get('PATH', '')}"
    exe = shutil.which("ast-grep", path=env_path)
    if not exe:
        pytest.skip("ast-grep CLI nicht installiert")
    return exe


def _collect_names(obj) -> set[str]:
    names: set[str] = set()
    if isinstance(obj, dict):
        name = obj.get("name")
        if isinstance(name, str) and name:
            names.add(name)
        for value in obj.values():
            names |= _collect_names(value)
    elif isinstance(obj, list):
        for item in obj:
            names |= _collect_names(item)
    return names


def test_config_and_manifest_declare_outline_rules() -> None:
    sg = yaml.safe_load((REPO_ROOT / "sgconfig.yml").read_text(encoding="utf-8"))
    entry = sg["customLanguages"]["rattle"]
    assert entry.get("outlineRules") == "outline/rattle.yml"
    assert (REPO_ROOT / "outline" / "rattle.yml").is_file()
    manifest = json.loads((REPO_ROOT / "manifest.json").read_text(encoding="utf-8"))
    assert manifest.get("outline") == "outline/rattle.yml"


def test_outline_cli_lists_rattle_items(tmp_path) -> None:
    exe = _cli()
    src = tmp_path / "sample.rt"
    src.write_text(SAMPLE, encoding="utf-8")
    env_path = f"{Path.home() / '.local' / 'bin'}:{os.environ.get('PATH', '')}"
    result = subprocess.run(
        [
            exe,
            "outline",
            "-c",
            str(REPO_ROOT / "sgconfig.yml"),
            "--custom-languages",
            "allow",
            "-l",
            "rattle",
            "--json=compact",
            str(src),
        ],
        capture_output=True,
        text=True,
        timeout=30,
        env={**os.environ, "PATH": env_path},
    )
    assert result.returncode == 0, result.stderr
    data = json.loads(result.stdout or "[]")
    names = _collect_names(data)
    assert {"Even", "max", "helper"} <= names, (names, result.stdout[:500])
