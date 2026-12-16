from __future__ import annotations

import os
import tempfile

import pytest
import pytest_asyncio

TEST_DIR = tempfile.mkdtemp(prefix="claimscan_test_")
os.environ["DATABASE_URL"] = f"sqlite+aiosqlite:///{TEST_DIR}/test.db"
os.environ["UPLOAD_DIR"] = f"{TEST_DIR}/uploads"
os.environ["REPORT_OUTPUT_DIR"] = f"{TEST_DIR}/reports"
os.environ["GEMINI_API_KEY"] = "test-key-not-used-real-calls-are-mocked"

from httpx import ASGITransport, AsyncClient  # noqa: E402

from app.core.database import engine, init_db  # noqa: E402
from app.main import app  # noqa: E402


@pytest_asyncio.fixture
async def client():
    await init_db()
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest.fixture
def sample_pdf_bytes() -> bytes:
    # Minimal valid PDF structure (empty single page) - enough for upload validation tests
    return (
        b"%PDF-1.4\n1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj\n"
        b"2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj\n"
        b"3 0 obj<</Type/Page/Parent 2 0 R/MediaBox[0 0 200 200]>>endobj\n"
        b"xref\n0 4\ntrailer<</Size 4/Root 1 0 R>>\nstartxref\n0\n%%EOF"
    )
