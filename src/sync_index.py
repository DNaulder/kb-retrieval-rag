import hashlib

import numpy as np

from chunker import chunk_article
from search import VISIBLE


def article_hash(article):
    payload = "\n".join([
        article["id"], article["title"], article["audience"],
        str(article["last_updated"]), article["body"],
    ])
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def diff_articles(articles, known_hashes):
    current = {a["id"]: article_hash(a) for a in articles}
    added = sorted(set(current) - set(known_hashes))
    removed = sorted(set(known_hashes) - set(current))
    changed = sorted(i for i in current if i in known_hashes and current[i] != known_hashes[i])
    return added, changed, removed, current


class KnowledgeIndex:
    def __init__(self, embed_fn, min_score=0.25):
        self.embed_fn = embed_fn
        self.min_score = min_score
        self.hashes = {}    # doc_id -> content hash
        self.chunks = {}    # doc_id -> list of chunks
        self.vectors = {}   # doc_id -> array of embeddings

    def sync(self, articles):
        added, changed, removed, current = diff_articles(articles, self.hashes)
        by_id = {a["id"]: a for a in articles}

        for doc_id in removed:
            for store in (self.hashes, self.chunks, self.vectors):
                store.pop(doc_id)

        for doc_id in added + changed:
            chunks = chunk_article(by_id[doc_id])
            self.chunks[doc_id] = chunks
            self.vectors[doc_id] = np.asarray(
                self.embed_fn([c["embed_text"] for c in chunks])
            )
            self.hashes[doc_id] = current[doc_id]

        return {"added": added, "changed": changed, "removed": removed}

    def search(self, query, role, k=3):
        allowed = VISIBLE[role]  # unknown role raises KeyError
        chunks, vectors = [], []
        for doc_id, doc_chunks in self.chunks.items():
            for chunk, vec in zip(doc_chunks, self.vectors[doc_id]):
                if chunk["audience"] in allowed:
                    chunks.append(chunk)
                    vectors.append(vec)
        if not chunks:
            return []
        q = np.asarray(self.embed_fn([query]))[0]
        scores = np.asarray(vectors) @ q
        order = scores.argsort()[::-1][:k]
        return [
            {**chunks[i], "score": float(scores[i])}
            for i in order
            if scores[i] >= self.min_score
        ]