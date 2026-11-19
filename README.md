# CodeSentinel

CodeSentinel is a Theory of Computation based analyzer for a documented Mini-C++ subset. It scans source integrity, tokenizes with a finite-state lexer, validates syntax using a CFG parser, and returns a grammar-oriented parse tree.

## Requirements

- Python 3.14 and `uv`
- Node.js 22 and npm

## Run locally

Backend (from repository root):

```bash
cd backend
uv sync
uv run uvicorn app.api.main:app --reload
```

API docs are at `http://localhost:8000/docs`; health is available at `/health` and `/api/health`.

Frontend:

```bash
cd frontend
npm ci
npm run dev
```

Copy `frontend/.env.example` to `frontend/.env.local` to override `VITE_API_BASE_URL`. The default is `http://localhost:8000`. Set backend `CORS_ORIGINS` to a comma-separated list of allowed origins; defaults allow the local Vite origins.

## API

`POST /api/analyze` accepts `{"code":"int main() { return 0; }"}`. It returns tokens, lexical errors, syntax status/errors, security findings, parse tree (only when parsing succeeds), summary counts, and an overall `success` flag. `success` means no lexical or syntax errors; security findings are warnings and do not make it false. Source input is limited to 100,000 characters.

See [docs/SYNTAX_CHECKS.md](docs/SYNTAX_CHECKS.md) for the complete syntax checklist, plus [docs/API_CONTRACT.md](docs/API_CONTRACT.md), [docs/MINI_CPP_SPECIFICATION.md](docs/MINI_CPP_SPECIFICATION.md), and [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Verification

```bash
cd backend && uv run pytest && uv run ruff check .
cd frontend && npm test && npm run lint && npm run build
```

The core analyzer does not require AI credentials. Unicode warnings are conservative heuristics, not proof of malicious intent or comprehensive spoofing protection. Supported syntax and exclusions are documented in the language specification.
