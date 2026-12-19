from src.stores.vectordb.VectordbInterface import VectordbInterface
import logging
import uuid
from qdrant_client import QdrantClient, models

logger = logging.getLogger(__name__)

class Qdrantdb(VectordbInterface):
    def __init__(self, url: str):
        self.client = None
        self.url = url

    def connect(self):
        self.client = QdrantClient(url=self.url,check_compatibility=False
)
        logger.info(f"Connected to Qdrant at {self.url}")

    def disconnect(self):
        if self.client:
            self.client.close()
            self.client = None

    def is_collection_existed(self, collection_name: str) -> bool:
        return self.client.collection_exists(collection_name=collection_name)

    def list_collection(self) -> list:
        return [col.name for col in self.client.get_collections().collections]

    def delete_collection(self, collection_name: str):
        return self.client.delete_collection(collection_name=collection_name)

    def create_collection(self, collection_name: str, embedding_size: int, do_reset: bool = False):
        if do_reset:
            self.delete_collection(collection_name)
        if not self.is_collection_existed(collection_name):
            self.client.create_collection(
                collection_name=collection_name,
                vectors_config=models.VectorParams(size=embedding_size, distance=models.Distance.COSINE),
            )
            return True
        return False

    def insert_one(self, collection_name: str, text: str, vector: list, metadata: dict = None, record_id: str = None):
        if not self.is_collection_existed(collection_name):
            return False
        if record_id is None:
            record_id = str(uuid.uuid4())
        self.client.upsert(
            collection_name=collection_name,
            points=[
                models.PointStruct(
                    id=record_id,
                    vector=vector,
                    payload={"text": text, "metadata": metadata}
                )
            ]
        )
        return True

    def insert_many(self, collection_name: str, texts: list, vectors: list, metadata: list = None, record_ids: list = None, batch_size: int = 50):
        if metadata is None:
            metadata = [None] * len(texts)
        if record_ids is None:
            record_ids = [str(uuid.uuid4()) for _ in range(len(texts))]

        for i in range(0, len(texts), batch_size):
            batch_texts = texts[i:i + batch_size]
            batch_vectors = vectors[i:i + batch_size]
            batch_metadata = metadata[i:i + batch_size]
            batch_ids = record_ids[i:i + batch_size]

            batch_points = [
                models.PointStruct(
                    id=batch_ids[x],
                    vector=batch_vectors[x],
                    payload={"text": batch_texts[x], "metadata": batch_metadata[x]}
                )
                for x in range(len(batch_texts))
            ]
            self.client.upsert(collection_name=collection_name, points=batch_points)
        return True

    def search_by_vector(self, collection_name: str, vector: list, limit: int, project_id: str = None) -> list:
        query_filter = None
        if project_id is not None:
            query_filter = models.Filter(
            must=[
                models.FieldCondition(
                    key="metadata.project_id",
                    match=models.MatchValue(value=project_id)
                )
            ]
        )

        query_response = self.client.query_points(
        collection_name=collection_name,
        query=vector,          # <-- Changed from query_vector to query
        query_filter=query_filter,
        limit=limit,
        with_payload=True      # <-- Important: ensures payload is returned
    )
    
        search_result = query_response.points
    
        return [
        {
            "id": hit.id,
            "score": hit.score,
            "text": hit.payload.get("text", ""),
            "metadata": hit.payload.get("metadata", {})
        }
        for hit in search_result
    ]