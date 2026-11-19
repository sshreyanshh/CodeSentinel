# CodeSentinel Frontend

React + TypeScript + Vite UI with Monaco Editor. Run `npm ci` and `npm run dev`; configure the backend root URL with `VITE_API_BASE_URL` (see `.env.example`). The UI sends source only after an explicit Analyze action and renders the backend's token, diagnostics, tree, and automata report.

## Position mapping

Backend positions are 1-based Unicode code-point columns. Monaco uses 1-based UTF-16 code-unit columns. Use `src/lib/positions.ts`'s `codePointColumnToMonaco` helper when mapping backend locations.

## Validation

- `npm test` — Vitest suite
- `npm run lint` — ESLint
- `npm run build` — TypeScript check and production build

Analysis and parsing behavior belongs in the FastAPI backend. The browser only maps and presents its report.
