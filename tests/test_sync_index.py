import numpy as np
from sync_index import KnowledgeIndex

VOCAB = ["wifi", "firewall", "password"]
CALLS = []


def fake_embed(texts):
    CALLS.append(len(texts))
    out = []
    for t in texts:
        v = np.array([t.lower().count(w) for w in VOCAB], dtype=float)
        n = np.linalg.norm(v)
        out.append(v / n if n else v)
    return np.array(out)


def article(doc_id, body, audience="all"):
    return {"id": doc_id, "title": doc_id, "audience": audience,
            "last_updated": "2026-01-01", "source": f"{doc_id}.md", "body": body}


def make_index():
    CALLS.clear()
    return KnowledgeIndex(fake_embed)


def test_first_sync_adds_everything():
    index = make_index()
    report = index.sync([article("A", "wifi"), article("B", "firewall", "it")])
    assert report == {"added": ["A", "B"], "changed": [], "removed": []}


def test_unchanged_articles_are_not_re_embedded():
    index = make_index()
    arts = [article("A", "wifi")]
    index.sync(arts)
    calls_after_first = len(CALLS)
    report = index.sync(arts)
    assert report == {"added": [], "changed": [], "removed": []}
    assert len(CALLS) == calls_after_first


def test_changed_article_is_refreshed():
    index = make_index()
    index.sync([article("A", "wifi"), article("B", "password")])
    report = index.sync([article("A", "firewall"), article("B", "password")])
    assert report["changed"] == ["A"]
    assert index.search("firewall", "it")[0]["doc_id"] == "A"


def test_deleted_article_is_removed_from_results():
    index = make_index()
    index.sync([article("A", "wifi"), article("B", "wifi guide")])
    assert {r["doc_id"] for r in index.search("wifi", "it")} == {"A", "B"}
    report = index.sync([article("A", "wifi")])
    assert report["removed"] == ["B"]
    assert {r["doc_id"] for r in index.search("wifi", "it")} == {"A"}


def test_audience_change_updates_permissions():
    index = make_index()
    index.sync([article("A", "wifi", "all")])
    assert index.search("wifi", "student")
    index.sync([article("A", "wifi", "it")])
    assert index.search("wifi", "student") == []