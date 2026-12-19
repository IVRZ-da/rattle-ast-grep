"""expandoChar µ: literale Identifier wie _N/_T werden nicht als Metavariablen gelesen."""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
MANIFEST = json.loads((REPO_ROOT / "manifest.json").read_text(encoding="utf-8"))
SRC = "fn foo(x: u8) { x }\nfn _N(x: u8) { x }\nfn bar(y: u8) { _T(y) }\n"


def test_manifest_and_sgconfig_use_micro() -> None:
    assert MANIFEST["expando_char"] == "\u00b5"
    sg = (REPO_ROOT / "sgconfig.yml").read_text(encoding="utf-8")
    assert 'expandoChar: "\u00b5"' in sg


def test_python_api_literal_underscore_name_is_not_metavar(tmp_path) -> None:
    sg = pytest.importorskip("ast_grep_py")
    sg.register_dynamic_language(
        {
            MANIFEST["name"]: {
                "library_path": str(REPO_ROOT / MANIFEST["library"]),
                "extensions": list(MANIFEST["extensions"]),
                "expando_char": MANIFEST["expando_char"],
            }
        }
    )
    root = sg.SgRoot(SRC, MANIFEST["name"]).root()
    all_fns = root.find_all(pattern="fn $F($$$A) { $$$B }")
    assert len(all_fns) == 3
    literal = root.find_all(pattern="fn _N($$$A) { $$$B }")
    assert len(literal) == 1, "literales _N wurde als Metavariable gelesen"
    assert literal[0].text().split("\n")[0] == "fn _N(x: u8) { x }"


def test_cli_literal_underscore_name_is_not_metavar(tmp_path) -> None:
    env_path = f"{Path.home() / '.local' / 'bin'}:{__import__('os').environ.get('PATH', '')}"
    exe = shutil.which("ast-grep", path=env_path)
    if not exe:
        pytest.skip("ast-grep CLI nicht installiert")
    src = tmp_path / "s.rt"
    src.write_text(SRC, encoding="utf-8")
    result = subprocess.run(
        [
            exe,
            "run",
            "--pattern",
            "fn _N($$$A) { $$$B }",
            "--lang",
            MANIFEST["name"],
            "--globs",
            "*.rt",
            "-c",
            str(REPO_ROOT / MANIFEST["config"]),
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
    assert len(matches) == 1
    assert matches[0]["lines"].startswith("fn _N")
