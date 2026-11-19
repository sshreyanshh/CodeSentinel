# CodeSentinel Backend

Run from this directory with `uv sync` followed by `uv run uvicorn app.api.main:app --reload`. OpenAPI docs are at `/docs`. Configure allowed browser origins with `CORS_ORIGINS` (comma-separated). The analyzer is independent of FastAPI in `app.pipeline.analyze_source`.

The canonical subset and API schema are documented in `../docs/MINI_CPP_SPECIFICATION.md` and `../docs/API_CONTRACT.md`.
