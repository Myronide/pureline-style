# Changelog

All notable changes to the Pureline Code Style specification are documented in this file.

## Versioning Policy

- **Patch** (`x.y.z`): Clarifications, improved examples, typo fixes, and tooling notes without changing rule semantics.
- **Minor** (`x.y`): New rules, new language/framework profiles, or new core topics. **Existing rule IDs are never renumbered**, and review heuristics are never turned into hard build violations.
- **Major** (`x.0`): Breaking changes to established core defaults or rule semantics.

---

## 2.0

- **Breaking — Removed language and framework profiles:** Removed 8 profiles to focus Pureline on 19 actively maintained stacks: Angular (`PL-NG-001`–`PL-NG-009`), C# (`PL-CS-001`–`PL-CS-009`), GDScript (`PL-GD-001`–`PL-GD-010`), Kotlin (`PL-KT-001`–`PL-KT-011`), Lua (`PL-LUA-001`–`PL-LUA-012`), QML (`PL-QML-001`–`PL-QML-011`), Swift (`PL-SW-001`–`PL-SW-011`), and V (`PL-V-001`–`PL-V-010`).
- **Core and tooling cleanup:** Removed references to the dropped profiles from the shared core guides, folder density defaults, tooling lists, suppression examples, and `scripts/pureline_spec.py`.
- **Specification bump:** Updated generated specification to `PURELINE_SPECIFICATION_2.0.md` (272 rules across 19 profiles).

## 1.8

- **Core completeness:** Added stable rule IDs to existing core guides (`PL-FMT-002`, `PL-ARCH-002`–`PL-ARCH-003`, `PL-STATE-001`–`PL-STATE-002`, `PL-PERF-001`) and extended `PL-CORE` with `PL-CORE-023`–`PL-CORE-025`.
- **New core guides:** Added dedicated cross-language guides for [Error Handling](docs/code-style/core/error-handling.md) (`PL-ERR-001`–`PL-ERR-003`), [Lifecycle and Concurrency](docs/code-style/core/lifecycle-and-concurrency.md) (`PL-LIFE-001`–`PL-LIFE-003`), [Testing](docs/code-style/core/testing.md) (`PL-TEST-001`–`PL-TEST-002`), and [Security Boundaries](docs/code-style/core/security-boundaries.md) (`PL-SEC-001`–`PL-SEC-002`).
- **Canonical formatter precedence:** Established `PL-FMT-002` in the shared core so official formatters take precedence over manual horizontal line packing (`PL-FMT-001`).
- **Severity, enforcement, and suppression standard:** Defined rule severity classes (`required`, `recommended`, `heuristic`), enforcement modes, and the cross-language `pureline-ignore <RULE-ID>: <reason>` suppression directive in [tooling.md](docs/code-style/tooling.md).
- **Profile taxonomy:** Grouped profiles into Programming Languages, Web & UI Markup, Frameworks (with explicit `extends`), and Incubating Languages in [docs/code-style/README.md](docs/code-style/README.md).
- **Single source of truth & parity:** Added [scripts/pureline_spec.py](scripts/pureline_spec.py) to generate `PURELINE_SPECIFICATION_1.8.md` from `docs/code-style/` and audit rule IDs, indexes, links, and sync. Completed tooling and density rules for Java (`PL-JAVA-011`), JavaScript (`PL-JS-008`), TypeScript (`PL-TS-008`), Go (`PL-GO-010`–`PL-GO-011`), Crystal (`PL-CR-009`), and React (`PL-REACT-015`).

## 1.7

- Added 17 language and framework profiles: Python (`PL-PY-001`–`PL-PY-012`), QML (`PL-QML-001`–`PL-QML-011`), Astro (`PL-AS-001`–`PL-AS-009`), HTML (`PL-HTML-001`–`PL-HTML-009`), CSS (`PL-CSS-001`–`PL-CSS-012`), C# (`PL-CS-001`–`PL-CS-009`), Angular (`PL-NG-001`–`PL-NG-009`), Vue (`PL-VUE-001`–`PL-VUE-010`), GDScript (`PL-GD-001`–`PL-GD-010`), C (`PL-C-001`–`PL-C-009`), C++ (`PL-CPP-001`–`PL-CPP-008`), Lua (`PL-LUA-001`–`PL-LUA-012`), Dart (`PL-DART-001`–`PL-DART-012`), Flutter (`PL-FLUT-001`–`PL-FLUT-010`), V (`PL-V-001`–`PL-V-010`), Swift (`PL-SW-001`–`PL-SW-011`), and Kotlin (`PL-KT-001`–`PL-KT-011`).
- Added side-by-side Pureline syntax comparisons (`✓ Pureline`) across all language profiles.

## 1.6

- Added the Novus (`PL-NV-001`–`PL-NV-013`) and React (`PL-REACT-001`–`PL-REACT-014`) profiles.
- Extended the Rust profile with `PL-RS-021`–`PL-RS-024` and a test exemption in `PL-RS-004`.

## 1.5

- Added the Rust profile (`PL-RS-001`–`PL-RS-020`).
- Organized the specification into modular topic and language Markdown files under `docs/code-style/`.

## 1.4

- Added `PL-CORE-022` and `PL-STRUCT-003` (**Cohesion over Size**), establishing line-count ranges as review heuristics rather than hard violations.
