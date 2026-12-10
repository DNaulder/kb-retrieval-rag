import pytest
from search import KeywordIndex

CHUNKS = [
    {"chunk_id": "A-01", "audience": "all", "embed_text": "connect to public wifi network", "title": "Public Wi-Fi", "heading": None},
    {"chunk_id": "B-01", "audience": "staff", "embed_text": "connect to staff wifi network", "title": "Staff Wi-Fi", "heading": None},
    {"chunk_id": "C-01", "audience": "it", "embed_text": "firewall rule wifi controller admin", "title": "Firewall", "heading": None},
]


def test_student_never_sees_restricted_chunks():
    index = KeywordIndex(CHUNKS)
    for q in ["wifi", "staff wifi", "firewall rule", "admin"]:
        for r in index.search(q, "student", k=10):
            assert r["audience"] == "all"


def test_staff_sees_staff_but_not_it():
    index = KeywordIndex(CHUNKS)
    audiences = {r["audience"] for r in index.search("wifi", "staff", k=10)}
    assert audiences == {"all", "staff"}


def test_unknown_role_fails_safely():
    with pytest.raises(KeyError):
        KeywordIndex(CHUNKS).search("wifi", "visitor")