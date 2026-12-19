# rattle-ast-grep

ast-grep language pack for [Rattle](https://github.com/anthropics/rattle) (`.rt`) —
a Rust-like, dependently-typed research-preview language with `requires`/`ensures`
contract clauses.

This repository owns the Rattle-specific ast-grep artifacts (shared library,
sgconfig, manifest, rule pack, outline rules and install script). The grammar
itself lives in [tree-sitter-rattle](https://github.com/IVRZ-da/tree-sitter-rattle);
the generic consumer logic lives in
[agentiker-code-intel](https://github.com/IVRZ-da/agentiker-code-intel)
(language-pack loader).

## Layout

    manifest.json        language descriptor consumed by code_intel
    sgconfig.yml         ast-grep project config (customLanguages.rattle)
    rattle.so            compiled tree-sitter shared library
    rattle.so.version    build stamp (grammar version, commit, sha256, flags)
    rules/               ast-grep YAML rules for Rattle
    outline/             outline rules (ast-grep >= 0.51.3)
    scripts/build.sh     builds rattle.so from tree-sitter-rattle
    scripts/install-local.sh  installs the pack to
                         ~/.local/share/code-intel/ast-grep-languages/rattle
    tests/               pack tests (manifest, rules, outline, CLI)

## Install

    bash scripts/install-local.sh

Copies the pack files (no symlinks) to
`~/.local/share/code-intel/ast-grep-languages/rattle/` and installs the launcher
`~/.local/bin/rattle-ast-grep`. code_intel discovers the manifest from that
directory; `CODE_INTEL_AST_GREP_LANGUAGE_DIRS` overrides the search path.

## CLI requirements

- ast-grep >= 0.51.4 (CLI); ast-grep-py >= 0.51.1 (Python binding)
- `--custom-languages allow` is required for custom native libraries on CLI >= 0.50
- `expandoChar` is `µ` (U+00B5) so literal identifiers like `_N`/`_T` are not
  mistaken for metavariables

## License

MIT (see LICENSE). Rattle language reference: Apache-2.0, Anthropic PBC.
