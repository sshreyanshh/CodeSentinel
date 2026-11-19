# API Contract

## `GET /health` and `GET /api/health`

Returns `{ "status": "ok", "service": "codesentinel" }`.

## `POST /api/analyze` (also `/analyze`)

Request: `{ "code": string }`. The source limit is 100,000 characters; invalid request data returns FastAPI's 422 validation response.

Response contains:

- `tokens`: `{kind, lexeme, span:{start:{line,column},end:{line,column}}}[]`
- `lexical.errors`: diagnostics
- `syntax.status`: `ok`, `errors`, or `skipped`; `syntax.errors`: diagnostics
- `syntax_valid`: boolean when parsing ran, otherwise `null`
- `security.findings`: advisory diagnostics
- `tree`: grammar-oriented tree or `null`
- `automaton.recognizers`: DFA state tables for the identifier and integer recognizers shown in the Automaton tab
- `summary`: token/error/finding counts
- `success`: true only if lexical and syntax errors are absent
- `syntax_valid`: true/false when parsing runs, and `null` when lexical errors make parsing unavailable

All locations are 1-based, and columns count Unicode code points. Diagnostics include `message`, `code`, `severity`, `span`, `expected`, and `found`. Lexical errors prevent parsing; a syntax error suppresses the tree. Security findings never change `success`.
