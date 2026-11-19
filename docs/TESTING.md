# Testing

From `backend/`: `uv run pytest` runs lexer and pipeline/API tests; `uv run ruff check .` checks style.

From `frontend/`: `npm test` runs Vitest; `npm run lint` runs ESLint; `npm run build` type-checks and creates the Vite production bundle.

Coverage includes existing character-class, marker, position, and verdict behavior plus analyzer validity, lexical/syntax separation, security warnings, HTTP health/analyze behavior, and oversized requests.
