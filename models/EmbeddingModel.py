from sentence_transformers import SentenceTransformer
from config import get_settings

settings = get_settings()
model = SentenceTransformer(settings.EMBEDDING_MODEL)

def embed_text(texts: list[str]) -> list[list[float]]:
    embeddings = model.encode(texts, convert_to_numpy=True, normalize_embeddings=True)
    return embeddings.tolist()

def embed_query(query: str) -> list[float]:
    return embed_text([query])[0]