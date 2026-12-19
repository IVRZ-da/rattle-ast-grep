#!/usr/bin/env bash
# Install the Rattle ast-grep language pack for code_intel.
#
# Usage: bash scripts/install-local.sh [--dest DIR] [--bin-dir DIR] [--no-launcher]
# Defaults:
#   dest    = ${XDG_DATA_HOME:-$HOME/.local/share}/code-intel/ast-grep-languages/rattle
#   bin-dir = $HOME/.local/bin
# Copies real files (no symlinks); optional rules/ and outline/ are synced
# without stale leftovers. Writes launcher $BIN_DIR/rattle-ast-grep.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DEST="${XDG_DATA_HOME:-$HOME/.local/share}/code-intel/ast-grep-languages/rattle"
BIN_DIR="$HOME/.local/bin"
NO_LAUNCHER=0

while [ $# -gt 0 ]; do
    case "$1" in
        --dest)
            DEST="$2"; shift 2 ;;
        --bin-dir)
            BIN_DIR="$2"; shift 2 ;;
        --no-launcher)
            NO_LAUNCHER=1; shift ;;
        -h|--help)
            echo "Usage: bash scripts/install-local.sh [--dest DIR] [--bin-dir DIR] [--no-launcher]"
            exit 0 ;;
        *)
            echo "install-local.sh: unbekanntes Argument: $1" >&2
            exit 2 ;;
    esac
done

mkdir -p "$DEST"
for f in manifest.json sgconfig.yml rattle.so rattle.so.version VERSION; do
    if [ ! -f "$ROOT/$f" ]; then
        echo "install-local.sh: fehlt $ROOT/$f" >&2
        exit 3
    fi
    cp -f "$ROOT/$f" "$DEST/$f"
done

for d in rules outline; do
    rm -rf "$DEST/$d"
    if [ -d "$ROOT/$d" ]; then
        cp -R "$ROOT/$d" "$DEST/$d"
    fi
done

chmod 0644 "$DEST/manifest.json" "$DEST/sgconfig.yml" "$DEST/rattle.so.version" "$DEST/VERSION" 2>/dev/null || true
chmod 0755 "$DEST/rattle.so" 2>/dev/null || true

if [ "$NO_LAUNCHER" -eq 0 ]; then
    mkdir -p "$BIN_DIR"
    quoted_dest="$(printf '%q' "$DEST")"
    cat > "$BIN_DIR/rattle-ast-grep" <<EOF
#!/usr/bin/env bash
set -euo pipefail
PACK_DIR=$quoted_dest
if [ \$# -eq 0 ] || [ "\${1:-}" = "-h" ] || [ "\${1:-}" = "--help" ]; then
    echo "Usage: rattle-ast-grep <run|scan|outline|test> [ast-grep args...]"
    exit 0
fi
cmd="\$1"
shift
exec ast-grep "\$cmd" -c "\$PACK_DIR/sgconfig.yml" --custom-languages allow "\$@"
EOF
    chmod 0755 "$BIN_DIR/rattle-ast-grep"
fi

echo "pack: $DEST"
if [ "$NO_LAUNCHER" -eq 0 ]; then
    echo "launcher: $BIN_DIR/rattle-ast-grep"
fi
