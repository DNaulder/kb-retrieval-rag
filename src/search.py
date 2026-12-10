from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

VISIBLE = {
    "student": {"all"},
    "staff": {"all", "staff"},
    "it": {"all", "staff", "it"},
}


class KeywordIndex:
    def __init__(self, chunks):
        self.chunks = chunks
        self.vectorizer = TfidfVectorizer(
            stop_words="english", ngram_range=(1, 2), sublinear_tf=True
        )
        self.matrix = self.vectorizer.fit_transform([c["embed_text"] for c in chunks])

    def search(self, query, role, k=3):
        allowed = VISIBLE[role]  # an unknown role raises KeyError, so it fails safely
        idx = [i for i, c in enumerate(self.chunks) if c["audience"] in allowed]
        if not idx:
            return []
        q = self.vectorizer.transform([query])
        scores = cosine_similarity(q, self.matrix[idx]).ravel()
        order = scores.argsort()[::-1][:k]
        return [
            {**self.chunks[idx[i]], "score": float(scores[i])}
            for i in order
            if scores[i] > 0
        ]


if __name__ == "__main__":
    from loader import load_articles
    from chunker import chunk_all

    index = KeywordIndex(chunk_all(load_articles()))
    tests = [
        ("student", "how do I connect to wifi"),
        ("staff", "how do I connect to wifi"),
        ("student", "how are production servers patched"),
        ("it", "how are production servers patched"),
    ]
    for role, q in tests:
        print(f"\n[{role}] {q}")
        for r in index.search(q, role):
            print(f'  {r["score"]:.2f}  {r["chunk_id"]}  {r["title"]} / {r["heading"]}')