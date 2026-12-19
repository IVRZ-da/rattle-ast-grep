# Changelog

## [0.1.0] — 2026-12-19

Erstes Release des eigenstaendigen Rattle-ast-grep-Packs (`rattle-ast-grep`).

- `rattle.so` (tree-sitter-rattle 0.1.6) plus Build-Stamp `rattle.so.version`
  und reproduzierbares `scripts/build.sh`
- `manifest.json` (Schema 1) mit `library_sha256`, `rules_dir` und `outline`;
  `tools/validate_pack.py` prueft Konsistenz von Manifest, Stamp und Assets
- `sgconfig.yml`: `customLanguages.rattle` mit `expandoChar: µ` (verhindert
  `_N`/`_T`-Metavariablen-Kollisionen), `ruleDirs: [rules]`, `outlineRules`
- Rule-Pack (`rules/`): Funktionen mit/ohne Contract-Klausel, `prove!`-Block,
  `ghost`-Klausel
- Outline-Rules (`outline/rattle.yml`) fuer function, struct, enum, trait, module
  (ast-grep CLI >= 0.51.3)
- Install-Skript `scripts/install-local.sh` (Pack-Kopie nach
  `~/.local/share/code-intel/ast-grep-languages/rattle/`, Launcher
  `~/.local/bin/rattle-ast-grep`)
- AnTT-Injection-Spike dokumentiert (`references/rattle-antt-injection.md`):
  Entscheidung NO-GO fuer `languageInjections`; getesteter Regex-Fallback auf
  `antt_block`
- Testsuite fuer Manifest, Provenienz, Build-Stamp, Install, Expando-Char,
  Rules, Outline, AnTT-Fallback und CLI (`ast-grep >= 0.51.4`)

Noch keine frueheren Releases.
