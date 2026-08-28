from __future__ import annotations

import pytest

from app.checks.contact import ContactInfoCheck, ContactPlacementCheck
from app.checks.dates import DateRangeCheck
from app.checks.extractability import TextLayerCheck
from app.checks.sections import SectionDetectionCheck
from app.domain.document import Page, ParsedDocument, TextBlock

TURKISH_CV = """Berat Cömert
berat@example.com
+90 532 111 22 33

Özet
Backend geliştirici.

İş Deneyimi
Acme A.Ş. - Kıdemli Mühendis
Oca 2022 - Devam

Eğitim
Boğaziçi Üniversitesi
2016 - 2020

Yetenekler
Python, FastAPI
"""


def doc(text: str, **kwargs) -> ParsedDocument:
    return ParsedDocument(
        source_format="pdf", layout_text=text, naive_text=text, **kwargs
    )


def test_turkish_sections_detected():
    outcome = SectionDetectionCheck().run(doc(TURKISH_CV))
    assert set(outcome.detected["sections_found"]) == {
        "summary",
        "experience",
        "education",
        "skills",
    }
    assert outcome.score == 100


def test_english_sections_detected():
    text = "Summary\nx\nWork Experience\ny\nEducation\nz\nTechnical Skills\nw"
    outcome = SectionDetectionCheck().run(doc(text))
    assert set(outcome.detected["sections_found"]) == {
        "summary",
        "experience",
        "education",
        "skills",
    }


def test_missing_sections_produce_issues():
    outcome = SectionDetectionCheck().run(doc("Summary\nHello there"))
    assert outcome.score == 25
    assert any(s == "high" for s, _ in outcome.issues)


def test_turkish_date_range_with_devam():
    outcome = DateRangeCheck().run(doc(TURKISH_CV))
    ranges = outcome.detected["date_ranges"]
    assert {"start": "2022-01", "end": "present"} in ranges
    assert {"start": "2016", "end": "2020"} in ranges


@pytest.mark.parametrize(
    "text,expected_end",
    [
        ("Jan 2022 - Present", "present"),
        ("2019 - 2021", "2021"),
        ("03/2020 - 09/2021", "2021-09"),
    ],
)
def test_date_range_variants(text, expected_end):
    outcome = DateRangeCheck().run(doc(text))
    assert outcome.detected["date_ranges"][0]["end"] == expected_end


def test_no_dates_scores_zero():
    outcome = DateRangeCheck().run(doc("No dates whatsoever here."))
    assert outcome.score == 0
    assert outcome.issues


def test_contact_extraction():
    outcome = ContactInfoCheck().run(doc(TURKISH_CV))
    assert outcome.detected["email"] == "berat@example.com"
    assert outcome.detected["phone"]


def test_date_range_not_parsed_as_phone():
    outcome = ContactInfoCheck().run(doc("Deneyim 2016 - 2020"))
    assert outcome.detected["phone"] is None


def test_missing_email_is_critical():
    outcome = ContactInfoCheck().run(doc("No contact details at all"))
    assert any(s == "critical" for s, _ in outcome.issues)


def test_scanned_document_caps_overall():
    outcome = TextLayerCheck().run(doc("x"))
    assert outcome.score == 0
    assert outcome.overall_cap == 20


def test_contact_placement_flags_header_only_email():
    page = Page(
        number=1,
        width=595,
        height=842,
        blocks=[
            TextBlock("berat@example.com", 72, 20, 300, 35),
            TextBlock("Experience at Acme Corp", 72, 300, 400, 320),
        ],
    )
    parsed = ParsedDocument(
        source_format="pdf",
        layout_text="berat@example.com\nExperience at Acme Corp",
        naive_text="berat@example.com\nExperience at Acme Corp",
        pages=[page],
        has_layout_geometry=True,
    )
    outcome = ContactPlacementCheck().run(parsed)
    assert outcome.score == 40
    assert "header/footer" in outcome.issues[0][1]
