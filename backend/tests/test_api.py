from __future__ import annotations

PDF = "application/pdf"


def _post(client, name, data, content_type=PDF):
    return client.post("/analyze", files={"file": (name, data, content_type)})


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_clean_pdf_scores_high(client, single_column_pdf):
    response = _post(client, "cv.pdf", single_column_pdf)
    assert response.status_code == 200

    body = response.json()
    assert body["overall_score"] >= 80
    assert body["scores"]["extractability"] == 100
    assert body["detected"]["email"] == "berat@example.com"
    assert set(body["detected"]["sections_found"]) == {
        "summary",
        "experience",
        "education",
        "skills",
    }
    assert body["ats_view"].strip()


def test_scanned_pdf_is_critical_and_low(client, scanned_pdf):
    response = _post(client, "scan.pdf", scanned_pdf)
    assert response.status_code == 200

    body = response.json()
    assert body["scores"]["extractability"] == 0
    assert body["overall_score"] <= 20
    assert body["issues"][0]["severity"] == "critical"


def test_two_column_pdf_warns(client, two_column_pdf):
    body = _post(client, "cv.pdf", two_column_pdf).json()
    messages = " ".join(i["message"] for i in body["issues"])
    assert "kolonlu" in messages
    assert body["scores"]["layout"] < 100


def test_header_only_contact_warns(client, header_contact_pdf):
    body = _post(client, "cv.pdf", header_contact_pdf).json()
    messages = " ".join(i["message"] for i in body["issues"])
    assert "header/footer" in messages


def test_unsupported_format_returns_415(client):
    response = _post(client, "cv.txt", b"hello", "text/plain")
    assert response.status_code == 415
    assert "Desteklenmeyen" in response.json()["message"]


def test_corrupt_pdf_returns_422_not_500(client):
    response = _post(client, "cv.pdf", b"this is definitely not a pdf")
    assert response.status_code == 422
    assert response.json()["message"]


def test_empty_file_returns_422(client):
    response = _post(client, "cv.pdf", b"")
    assert response.status_code == 422


def test_issues_sorted_by_severity(client, scanned_pdf):
    body = _post(client, "scan.pdf", scanned_pdf).json()
    order = {"critical": 0, "high": 1, "medium": 2, "low": 3}
    severities = [order[i["severity"]] for i in body["issues"]]
    assert severities == sorted(severities)
