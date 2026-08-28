from __future__ import annotations

import fitz
import pytest
from fastapi.testclient import TestClient

from app.main import create_app


@pytest.fixture
def client() -> TestClient:
    return TestClient(create_app())


def _pdf_bytes(doc: fitz.Document) -> bytes:
    data = doc.tobytes()
    doc.close()
    return data


@pytest.fixture
def single_column_pdf() -> bytes:
    doc = fitz.open()
    page = doc.new_page()
    lines = [
        "Berat Comert",
        "berat@example.com | +90 532 111 22 33",
        "linkedin.com/in/beratcomert",
        "",
        "Summary",
        "Backend developer focused on Python and distributed systems.",
        "",
        "Experience",
        "Acme Corp - Senior Engineer",
        "Jan 2022 - Present",
        "Built and operated the billing pipeline serving 2M daily events.",
        "Reduced median API latency from 400ms to 90ms across core services.",
        "Mentored three junior engineers and ran the on-call rotation.",
        "",
        "Globex - Backend Engineer",
        "2019 - 2021",
        "Designed the internal reporting service used by the finance team.",
        "Migrated the legacy monolith database to PostgreSQL with zero downtime.",
        "",
        "Education",
        "Bogazici University - Computer Engineering",
        "2016 - 2020",
        "",
        "Skills",
        "Python, FastAPI, PostgreSQL, Docker, Kubernetes",
    ]
    y = 80
    for line in lines:
        if line:
            page.insert_text((72, y), line, fontsize=11)
        y += 22
    return _pdf_bytes(doc)


@pytest.fixture
def two_column_pdf() -> bytes:
    doc = fitz.open()
    page = doc.new_page()
    left = ["Skills", "Python", "FastAPI", "Docker", "PostgreSQL"]
    right = ["Experience", "Acme Corp", "Jan 2022 - Present", "Globex", "2019 - 2021"]

    y = 120
    for line in left:
        page.insert_text((60, y), line, fontsize=11)
        y += 70

    y = 120
    for line in right:
        page.insert_text((400, y), line, fontsize=11)
        y += 70
    return _pdf_bytes(doc)


@pytest.fixture
def scanned_pdf() -> bytes:
    doc = fitz.open()
    page = doc.new_page()
    page.draw_rect(fitz.Rect(50, 50, 500, 700), color=(0, 0, 0))
    return _pdf_bytes(doc)


@pytest.fixture
def header_contact_pdf() -> bytes:
    """E-posta yalnızca sayfanın header bandında (üst %10)."""
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((72, 30), "berat@example.com | +90 532 111 22 33", fontsize=9)

    lines = [
        "Summary",
        "Backend developer with a focus on data pipelines.",
        "Experience",
        "Acme Corp - Senior Engineer",
        "Jan 2022 - Present",
        "Education",
        "Bogazici University",
        "2016 - 2020",
        "Skills",
        "Python, FastAPI, Docker",
    ]
    y = 200
    for line in lines:
        page.insert_text((72, y), line, fontsize=11)
        y += 30
    return _pdf_bytes(doc)
