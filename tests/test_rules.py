"""Rule-Pack: sgconfig ruleDirs, Regeln und CLI-Scan auf Rattle-Quelltext."""

from __future__ import annotations

import json
import shutil
import subprocess
from collections import Counter
from pathlib import Path

import pytest
import yaml

REPO_ROOT = Path(__file__).resolve().parents[1]
SAMPLE = """pub fn with_contract(x: u8) -> u8
    requires { x > 0 }
    ensures { result == x }
{
    x
}

fn without_contract(x: u8) -> u8 {
    x
}

pub fn with_ghost(x: u8) -> u8
    ghost limit: { x }
{
    prove! { x == x };
    x
}
"""


def _cli() -> str:
    env_path = f"{Path.home() / '.local' / 'bin'}:{__import__('os').environ.get('PATH', '')}"
    exe = shutil.which("ast-grep", path=env_path)
    if not exe:
        pytest.skip("ast-grep CLI nicht installiert")
    return exe


def test_sgconfig_and_manifest_declare_rules_dir() -> None:
    sg = yaml.safe_load((REPO_ROOT / "sgconfig.yml").read_text(encoding="utf-8"))
    assert sg.get("ruleDirs") == ["rules"]
    manifest = json.loads((REPO_ROOT / "manifest.json").read_text(encoding="utf-8"))
    assert manifest.get("rules_dir") == "rules"
    assert (REPO_ROOT / "rules").is_dir()
    rule_ids = set()
    for path in sorted((REPO_ROOT / "rules").glob("*.yml")):
        doc = yaml.safe_load(path.read_text(encoding="utf-8"))
        rule_ids.add(doc["id"])
    assert {
        "rattle-function-without-contract",
        "rattle-function-with-contract",
        "rattle-prove-block",
        "rattle-ghost-clause",
    } <= rule_ids


def test_cli_scan_reports_rule_pack_findings(tmp_path) -> None:
    exe = _cli()
    src = tmp_path / "sample.rt"
    src.write_text(SAMPLE, encoding="utf-8")
    env_path = f"{Path.home() / '.local' / 'bin'}:{__import__('os').environ.get('PATH', '')}"
    result = subprocess.run(
        [
            exe,
            "scan",
            "-c",
            str(REPO_ROOT / "sgconfig.yml"),
            "--custom-languages",
            "allow",
            "--json=compact",
            str(src),
        ],
        capture_output=True,
        text=True,
        timeout=30,
        env={**__import__("os").environ, "PATH": env_path},
    )
    assert result.returncode == 0, result.stderr
    matches = json.loads(result.stdout or "[]")
    counts = Counter(m.get("ruleId") for m in matches)
    assert counts["rattle-function-without-contract"] == 1, counts
    assert counts["rattle-function-with-contract"] == 2, counts
    assert counts["rattle-prove-block"] == 1, counts
    assert counts["rattle-ghost-clause"] == 1, counts
