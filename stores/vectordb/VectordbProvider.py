from stores.vectordb.VectordbEnum import VectordbEnum
from stores.vectordb.VectordbInterface import VectordbInterface
from stores.vectordb.Qdrantdb import Qdrantdb

class VectordbProvider:
    @classmethod
    def create(cls, provider: VectordbEnum, **kwargs) -> VectordbInterface:
        if provider == VectordbEnum.QDRANT:
            return Qdrantdb(**kwargs)
        raise ValueError(f"Unsupported provider: {provider}")