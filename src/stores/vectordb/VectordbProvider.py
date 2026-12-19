from src.stores.vectordb.VectordbEnum import VectordbEnum
from src.stores.vectordb.VectordbInterface import VectordbInterface
from src.stores.vectordb.Qdrantdb import Qdrantdb

class VectordbProvider:
    @classmethod
    def create(cls, provider: VectordbEnum, **kwargs) -> VectordbInterface:
        if provider == VectordbEnum.QDRANT:
            return Qdrantdb(**kwargs)
        raise ValueError(f"Unsupported provider: {provider}")