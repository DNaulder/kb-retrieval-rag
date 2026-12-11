import numpy as np

from search import VISIBLE

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


def load_model_embedder(model_name=MODEL_NAME):
    from sentence_transformers import SentenceTransformer

    model = SentenceTransformer(model_name)

    def embed(texts):
        return np.asarray(model.encode(list(texts), normalize_embeddings=True))

    return embed


class EmbeddingIndex:
    def __init__(self, chunks, embed_fn, min_score=0.25):
        self.chunks = chunks
        self.embed_fn = embed_fn
        self.min_score = min_score
        self.matrix = np.asarray(embed_fn([c["embed_text"] for c in chunks]))

    def search(self, query, role, k=3):
        allowed = VISIBLE[role]  # unknown role raises KeyError
        idx = [i for i, c in enumerate(self.chunks) if c["audience"] in allowed]
        if not idx:
            return []
        q = np.asarray(self.embed_fn([query]))[0]
        scores = self.matrix[idx] @ q
        order = scores.argsort()[::-1][:k]
        return [
            {**self.chunks[idx[i]], "score": float(scores[i])}
            for i in order
            if scores[i] >= self.min_score
        ]