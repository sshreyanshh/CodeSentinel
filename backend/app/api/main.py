from __future__ import annotations

import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from app.pipeline import analyze_source

app = FastAPI(title="CodeSentinel API", version="1.0.0", description="Mini-C++ lexical, syntax, and source-integrity analyzer")
origins = [origin.strip() for origin in os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(",") if origin.strip()]
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_methods=["GET", "POST"], allow_headers=["Content-Type"])


class AnalyzeRequest(BaseModel):
    code: str = Field(max_length=100_000)


class PositionModel(BaseModel):
    line: int
    column: int


class SpanModel(BaseModel):
    start: PositionModel
    end: PositionModel


class TokenModel(BaseModel):
    kind: str
    lexeme: str
    span: SpanModel


class DiagnosticModel(BaseModel):
    message: str
    span: SpanModel
    code: str
    severity: str
    expected: list[str] = Field(default_factory=list)
    found: str | None = None


class TreeModel(BaseModel):
    name: str
    children: list[TreeModel]
    span: SpanModel | None = None
    lexeme: str | None = None


class SyntaxResult(BaseModel):
    status: str
    errors: list[DiagnosticModel]


class AnalysisResponse(BaseModel):
    tokens: list[TokenModel]
    lexical: dict[str, list[DiagnosticModel]]
    syntax: SyntaxResult
    syntax_valid: bool | None
    security: dict[str, list[DiagnosticModel]]
    tree: TreeModel | None
    automaton: dict[str, list[dict]]
    summary: dict[str, int]
    success: bool


TreeModel.model_rebuild()


@app.get("/health")
@app.get("/api/health")
async def health() -> dict[str, str]:
    return {"status": "ok", "service": "codesentinel"}


@app.post("/analyze", response_model=AnalysisResponse)
@app.post("/api/analyze", response_model=AnalysisResponse)
async def analyze(request: AnalyzeRequest) -> dict:
    return analyze_source(request.code)
