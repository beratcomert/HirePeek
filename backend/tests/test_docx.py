from __future__ import annotations

import io

import docx
import pytest

DOCX_TYPE = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"


@pytest.fixture
def table_docx() -> bytes:
    document = docx.Document()
    document.add_paragraph("Berat Comert")
    document.add_paragraph("berat@example.com | +90 532 111 22 33")
    document.add_paragraph("Summary")
    document.add_paragraph("Backend developer.")

    document.add_paragraph("Experience")
    table = document.add_table(rows=2, cols=2)
    table.cell(0, 0).text = "Acme Corp - Senior Engineer"
    table.cell(0, 1).text = "Jan 2022 - Present"
    table.cell(1, 0).text = "Globex - Engineer"
    table.cell(1, 1).text = "2019 - 2021"

    document.add_paragraph("Education")
    document.add_paragraph("Bogazici University, 2016 - 2020")
    document.add_paragraph("Skills")
    document.add_paragraph("Python, FastAPI, Docker")

    buffer = io.BytesIO()
    document.save(buffer)
    return buffer.getvalue()


def test_docx_table_content_warns(client, table_docx):
    response = client.post(
        "/analyze", files={"file": ("cv.docx", table_docx, DOCX_TYPE)}
    )
    assert response.status_code == 200

    body = response.json()
    messages = " ".join(i["message"] for i in body["issues"])
    assert "tablo" in messages
    assert body["scores"]["layout"] < 100

    # Tablodaki iş deneyimi naif çıkarımda kaybolur — ATS görünümü bunu göstermeli.
    assert "Acme Corp" not in body["ats_view"]


def test_corrupt_docx_returns_422(client):
    response = client.post(
        "/analyze", files={"file": ("cv.docx", b"not a docx", DOCX_TYPE)}
    )
    assert response.status_code == 422
