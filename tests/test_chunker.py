from chunker import chunk_article, split_long


def make_article(body):
    return {"id": "KB-999", "title": "Test", "audience": "staff",
            "last_updated": None, "source": "t.md", "body": body}


def test_headings_become_separate_chunks_with_metadata():
    a = make_article("Intro text.\n\n## First ##\nAlpha.\n\n## Second\nBeta.")
    chunks = chunk_article(a)
    assert [c["heading"] for c in chunks] == [None, "First", "Second"]
    assert all(c["audience"] == "staff" and c["doc_id"] == "KB-999" for c in chunks)


def test_article_without_headings_is_one_chunk():
    assert len(chunk_article(make_article("Just a short article."))) == 1


def test_chunk_ids_are_unique():
    chunks = chunk_article(make_article("## A\nOne.\n## B\nTwo.\n## C\nThree."))
    assert len({c["chunk_id"] for c in chunks}) == 3


def test_long_text_is_split_with_overlap():
    text = " ".join(f"w{i}" for i in range(500))
    pieces = split_long(text, max_words=200, overlap=40)
    assert len(pieces) > 1
    assert all(len(p.split()) <= 200 for p in pieces)
    assert pieces[0].split()[-40:] == pieces[1].split()[:40]