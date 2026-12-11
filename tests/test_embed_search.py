import numpy as np
import pytest
from embed_search import EmbeddingIndex

VOCAB = ["wifi", "firewall", "password"]


def fake_embed(texts):
    out = []
    for t in texts:
        v = np.array([t.lower().count(w) for w in VOCAB], dtype=float)
        n = np.linalg.norm(v)
        out.append(v / n if n else v)
    return np.array(out)


CHUNKS = [
    {"chunk_id": "A-01", "audience": "all", "embed_text": "public wifi network"},
    {"chunk_id": "B-01", "audience": "staff", "embed_text": "staff wifi network"},
    {"chunk_id": "C-01", "audience": "it", "embed_text": "firewall rule request"},
]


def test_student_never_sees_restricted_chunks():
    index = EmbeddingIndex(CHUNKS, fake_embed)
    for q in ["wifi", "staff wifi", "firewall rule", "firewall"]:
        assert all(r["audience"] == "all" for r in index.search(q, "student", k=10))


def test_it_can_see_it_chunks():
    index = EmbeddingIndex(CHUNKS, fake_embed)
    assert index.search("firewall", "it")[0]["chunk_id"] == "C-01"


def test_low_scoring_matches_are_dropped():
    index = EmbeddingIndex(CHUNKS, fake_embed)
    assert index.search("holiday policy", "it") == []


def test_unknown_role_fails_safely():
    with pytest.raises(KeyError):
        EmbeddingIndex(CHUNKS, fake_embed).search("wifi", "visitor")