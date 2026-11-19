import asyncio

import httpx

from app.api.main import app
from app.pipeline import analyze_source


async def request(method: str, path: str, **kwargs):
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        return await client.request(method, path, **kwargs)


def test_pipeline_valid_program_and_precedence():
    report = analyze_source("int main() { int x = 1 + 2 * 3; return x; }")
    assert report["success"] is True
    assert report["syntax"]["status"] == "ok"
    assert report["tree"]["name"] == "Program"


def test_lexical_and_syntax_errors_are_separate():
    report = analyze_source("int main() { @ return ; }")
    assert report["lexical"]["errors"]
    assert report["syntax"]["status"] == "skipped"
    assert report["syntax_valid"] is None


def test_security_warning_does_not_change_syntax_validity():
    report = analyze_source("int main() { // \u202e\n return 0;\n}")
    assert report["security"]["findings"]
    assert report["syntax"]["status"] == "ok"
    assert report["syntax_valid"] is True


def test_api_health_and_analysis():
    health = asyncio.run(request("GET", "/health"))
    assert health.json()["status"] == "ok"
    response = asyncio.run(request("POST", "/api/analyze", json={"code": "int main() { return 0; }"}))
    assert response.status_code == 200
    assert response.json()["success"] is True


def test_api_rejects_oversized_source():
    response = asyncio.run(request("POST", "/api/analyze", json={"code": "x" * 100_001}))
    assert response.status_code == 422
