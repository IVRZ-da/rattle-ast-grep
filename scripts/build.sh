#!/usr/bin/env bash
# Build the ast-grep dynamic language library for Rattle.
#
# Usage: bash scripts/build.sh [OUT_DIR]      # default OUT_DIR = repo root
# Env:   GRAMMAR_DIR (default ../tree-sitter-rattle)
#        GRAMMAR_VERSION (default 0.1.6, must match GRAMMAR_DIR/VERSION)
#        CC (default gcc)
#
# Output: OUT_DIR/rattle.so and OUT_DIR/rattle.so.version (provenance stamp).
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OUT_DIR="${1:-$ROOT}"
GRAMMAR_DIR="${GRAMMAR_DIR:-$ROOT/../tree-sitter-rattle}"
GRAMMAR_VERSION="${GRAMMAR_VERSION:-0.1.6}"
CC="${CC:-gcc}"

if [ ! -f "$GRAMMAR_DIR/scripts/build_ast_grep_lib.sh" ]; then
    echo "build.sh: tree-sitter-rattle nicht gefunden unter $GRAMMAR_DIR" >&2
    exit 2
fi

found_version="$(tr -d '[:space:]' < "$GRAMMAR_DIR/VERSION")"
if [ "$found_version" != "$GRAMMAR_VERSION" ]; then
    echo "build.sh: tree-sitter-rattle ist $found_version, erwartet $GRAMMAR_VERSION" >&2
    exit 3
fi

mkdir -p "$OUT_DIR"
CC="$CC" bash "$GRAMMAR_DIR/scripts/build_ast_grep_lib.sh" "$OUT_DIR" >/dev/null
out="$OUT_DIR/rattle.so"
if [ ! -s "$out" ]; then
    echo "build.sh: Build lieferte keine Library: $out" >&2
    exit 4
fi

sha="$(sha256sum "$out" | awk '{print $1}')"
commit="$(git -C "$GRAMMAR_DIR" rev-parse --short=12 HEAD 2>/dev/null || echo unknown)"
if ! git -C "$GRAMMAR_DIR" diff --quiet 2>/dev/null; then
    commit="${commit}+dirty"
fi

{
    echo "grammar_version=${found_version}"
    echo "grammar_commit=${commit}"
    echo "sha256=${sha}"
    echo "flags=cc=${CC} -shared -fPIC -O2 -std=c11"
} > "$OUT_DIR/rattle.so.version"

echo "$out"
