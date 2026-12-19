from src.models.EmbeddingModel import embed_text,embed_query
from src.models.ChunkModel import ChunkModel

class EmbedController:
    def __init__(self, db_client, vectordb_client, collection_name: str = "rag_chunks"):
        self.db_client = db_client
        self.vectordb_client = vectordb_client
        self.collection_name = collection_name

    async def embed_project_chunks(self, project_id: str):
        
        chunk_model = await ChunkModel.create_instance(db_client=self.db_client)
        chunks = await chunk_model.get_chunks_by_project(project_id=project_id)
        
        if not chunks:
            return {"success": False, "message": "No chunks found for this project."}

        texts = [chunk.chunk_text for chunk in chunks]
        metadata = [
            {
                "project_id": chunk.project_id,
                "source": chunk.chunk_metadata.get("source", "unknown"),
                "chunk_order": chunk.chunk_order
            }
            for chunk in chunks
        ]

        vectors = embed_text(texts)

        self.vectordb_client.create_collection(
            collection_name=self.collection_name,
            embedding_size=384,
            do_reset=False
        )

        # Store in Qdrant
        success = self.vectordb_client.insert_many(
            collection_name=self.collection_name,
            texts=texts,
            vectors=vectors,
            metadata=metadata
        )

        return {
            "success": success,
            "total_embedded": len(chunks),
            "collection": self.collection_name
        }

    async def search_chunks(self, query_text: str, limit: int = 5, project_id: str = None):
        query_vector = embed_query(query_text)

        # 2. Search Qdrant
        results = self.vectordb_client.search_by_vector(
            collection_name=self.collection_name,
            vector=query_vector,
            limit=limit,
            project_id=project_id
        )

        return {
            "success": True,
            "query": query_text,
            "results": results
        }