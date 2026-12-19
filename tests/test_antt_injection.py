"""AnTT-Fallback (NO-GO fuer Injection): Regex-Regeln auf antt_block."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest
import yaml

REPO_ROOT = Path(__file__).resolve().parents[1]
SPIKE_DOC = REPO_ROOT / "references" / "rattle-antt-injection.md"
SAMPLE = """fn ident(x: u8) -> u8
    requires { x ≡ x }
{
    x
}
"""


def _cli() -> str:
    env_path = f"{Path.home() / '.local' / 'bin'}:{os.environ.get('PATH', '')}"
    exe = shutil.which("ast-grep", path=env_path)
    if not exe:
        pytest.skip("ast-grep CLI nicht installiert")
    return exe


def test_decision_no_go_documented() -> None:
    text = SPIKE_DOC.read_text(encoding="utf-8")
    assert "Entscheidung: NO-GO" in text
    assert "regex" in text.lower()
    sg = yaml.safe_load((REPO_ROOT / "sgconfig.yml").read_text(encoding="utf-8"))
    assert "languageInjections" not in sg


def test_regex_rule_on_antt_block_finds_proof_text(tmp_path) -> None:
    exe = _cli()
    src = tmp_path / "sample.rt"
    src.write_text(SAMPLE, encoding="utf-8")
    env_path = f"{Path.home() / '.local' / 'bin'}:{os.environ.get('PATH', '')}"

    def scan(pattern: str) -> list[dict]:
        rule = (
            "id: antt-regex\n"
            "language: rattle\n"
            "severity: info\n"
            "message: antt text match\n"
            "rule:\n"
            "  kind: antt_block\n"
            f"  regex: {pattern!r}\n"
        )
        result = subprocess.run(
            [
                exe,
                "scan",
                "--inline-rules",
                rule,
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
            env={**os.environ, "PATH": env_path},
        )
        assert result.returncode == 0, result.stderr
        return json.loads(result.stdout or "[]")

    hits = scan("≡")
    assert len(hits) == 1, hits
    assert hits[0]["ruleId"] == "antt-regex"
    assert "≡" in hits[0]["text"]
    assert scan("nicht_da") == []
