# Implementation Plan

## Repository audit (2026-11-19)

### Existing architecture

- `frontend/` is a Vite + React + TypeScript application with Monaco, a resizable editor/results layout, theme toggle, Monaco diagnostic markers, verdict card, and tabs for errors, tokens, tree, automaton, and security.
- `frontend/src/api/client.ts` already posts `{ code }` to `/api/analyze` and expects a nested report (`tokens`, `lexical.errors`, `syntax.status/errors`, `security.findings`). `AnalyzerPage` currently has no stale-request protection and renders generic JSON-like output for tabs.
- `backend/` is only a scaffold: the API, pipeline, models, parser, tree, and security modules are empty. The lexer has a character classifier and an untracked `dfa.py` (currently empty), which must be preserved and completed.
- `docs/spec/grammar.md` describes a substantially broader grammar than the starter backend. The implementation will define and document a coherent subset, rather than claim all the documented C-like features unless implemented.
- Existing tests: one backend character-class test; frontend Vitest tests cover verdicts, markers, and source positions.

### Baseline checks

- Frontend Vitest: 12 tests passed.
- Backend checks could not start initially because `uv` attempted to write its cache under the read-only home cache. Retry with a writable cache directory.
- Frontend baseline Vitest passed (12 tests); final lint and production build pass as well.

### Implemented and verified

- Added explicit identifier/integer DFAs, positioned lexer tokens, a grammar-oriented recursive-descent parser, Unicode/bidi/mixed-script warnings, report pipeline, and validated FastAPI routes.
- Integrated request cancellation, structured token/tree views, and backend DFA data in the Automaton tab.
- Replaced the old aspirational grammar draft with the implemented subset specification.
- Expanded syntax checks for beginner console I/O, scalar types/literals, compound assignment, arithmetic/logical/relational/shift expressions, conditionals, loops, jumps, and returns; `docs/SYNTAX_CHECKS.md` lists the exact current boundary.
- Final verification after expansion: backend `uv run pytest` passes 39 tests and Ruff passes; frontend `npm test` passes 12 tests, lint passes, and production build completes. Vite continues to warn about the large Monaco bundle.

### Integration contract

- `POST /api/analyze` accepts `{ "code": string }` and returns a stable nested report matching `frontend/src/types/api.ts`.
- Positions are 1-based Unicode code-point columns, matching the existing Monaco conversion helper.
- Security findings remain warnings, independent of lexical and syntax validity.
- Parsing only runs when lexical analysis has no errors. A parse tree is returned only for valid syntax.
- `GET /api/health` reports service status. The frontend API base URL remains configurable through `VITE_API_BASE_URL`.

## Implementation sequence

1. Specify a limited Mini-C++ subset and grammar in `docs/MINI_CPP_SPECIFICATION.md`.
2. Add typed token, position, diagnostic, and report models; implement longest-match DFA-style lexical recognition using the existing character classifier file.
3. Add independent Unicode integrity checks for control/format and bidi characters plus conservative mixed-script identifier warnings.
4. Implement a recursive-descent CFG parser that consumes lexer tokens and builds a grammar-relevant tree.
5. Add the orchestration pipeline, FastAPI health/analyze routes, request validation, configurable CORS, and size limits.
6. Improve existing frontend integration: response typing, cancellation/stale-result handling, and real specialized rendering for returned tokens, tree, diagnostics, and security findings.
7. Add/update architecture, API, TOC, testing, setup, and environment documentation; run the existing and newly required verification suites and fix any failures.

## Scope and decisions

- Current subset: one `int main()` program with common scalar types, console streams, expressions, assignments, loops, conditionals, nested blocks, jumps, and returns. The exact grammar and exclusions are in `docs/MINI_CPP_SPECIFICATION.md` and `docs/SYNTAX_CHECKS.md`.
- The parse-tree nodes retain production names and terminal token leaves; this is a concrete grammar-oriented parse tree.
- No AI explanation provider is configured. Core analysis stays deterministic and independent of credentials.
- No third-party parser or Unicode confusables database will be introduced; the security scanner will describe its conservative heuristics and limits.
