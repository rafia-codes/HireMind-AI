"""Embedding generation. Uses Sentence Transformers when installed and a
stable hashing-vector fallback if the model cannot be loaded."""
import os
_model = None

def embed_texts(texts):
    global _model
    if not texts:
        return []
    try:
        if _model is None:
            from sentence_transformers import SentenceTransformer
            _model = SentenceTransformer(os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2"))
        vectors = _model.encode(texts, normalize_embeddings=True)
        return [v.tolist() for v in vectors]
    except Exception:
        # HashingVectorizer has a fixed feature space across separate calls.
        # This is a lexical fallback, NOT a semantic embedding model.
        from sklearn.feature_extraction.text import HashingVectorizer
        vectorizer = HashingVectorizer(n_features=384, alternate_sign=False, norm="l2")
        matrix = vectorizer.transform(texts).toarray()
        return [row.tolist() for row in matrix]

def embed_text(text):
    return embed_texts([text])[0]
