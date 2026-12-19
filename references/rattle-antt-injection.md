# AnTT-Injection in `antt_block` — Machbarkeits-Spike

## Ziel

Contract-/Beweis-Koerper in Rattle-Dateien (`requires { ... }`, `ensures { ... }`,
`ghost ...: { ... }`, `prove! { ... }`) sind in der Grammatik als opake
`antt_block`-Knoten abgelegt (AnTT-Proof-Text, kein Rust). Die Frage war, ob
ast-grep dort hinein AST-faehig suchen kann — ueber `languageInjections` mit
einer zweiten dynamic language (`antt`), oder ob Regex-Regeln auf dem
`antt_block`-Knotentext der pragmatische Fallback bleiben.

## Befunde (Stand ast-grep 0.51.4, tree-sitter-rattle 0.1.6)

1. **Grammatik:** `antt_block` ist ein einzelner Knoten; der Inhalt wird vom
   externen Scanner (`src/scanner.c`) lexikalisch gefuehrt. Struktur-Queries/
   Pattern-Metas (`requires { $$$R }`, `prove! { $$$P }`) matchen darin nicht
   (0 Treffer; gemessen an `tests/fixtures/rattle_sample.rt`). `kind: antt_block`
   und `regex` auf dem Knotentext funktionieren (z. B. `regex: "≡"`).
2. **Upstream:** `anthropics/rattle` enthaelt unter `antt/editors/tree-sitter`
   eine tree-sitter-Grammatik fuer `.antt`-Dateien (Apache-2.0), die laut
   Repo-Beschreibung auch einen einzelnen Term wie in einer Rattle-Klausel
   lesen kann. Daraus liesse sich eine `antt.so` bauen und als zweite
   dynamic language registrieren.
3. **ast-grep-Seite:** `languageInjections` in `sgconfig.yml` ist als
   experimentell dokumentiert; die Kombination *custom host language* (rattle)
   plus *custom injected language* (antt) ist in unserer Konfiguration nicht
   erprobt und nicht durch stabile Doku/Tests abgedeckt. Zusaetzlich waeren zu
   pflegen: zweite .so + Manifest/Version, Injection-Regeln fuer vier
   clause-Syntaxvarianten, Testmatrix ueber `requires`/`ensures`/`ghost`/`prove!`
   und ein Verhalten fuer Fehlerfaelle (Injection-Abbruch darf Suche nicht
   stumm leeren). Aufwand: mittel bis hoch, Nutzen: derzeit nur Proof-Text-Suche.

## Entscheidung

Entscheidung: NO-GO — kein `languageInjections`/`antt.so` in dieser Runde.
Der Regex-Fallback auf `antt_block` wird getestet (`tests/test_antt_injection.py`)
und hier dokumentiert: Regeln mit `kind: antt_block` + `regex: "..."` finden
Proof-Textstellen (z. B. `≡`), ohne zweite Grammatik. Neu bewerten, wenn
ast-grep custom-host-Injections stabil dokumentiert oder Rattle eine stabile
AnTT-Bibliotheks-API bereitstellt.
