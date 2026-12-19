from src.models.BaseDataModel import BaseDataModel
from src.models.db_schemas.chunk import DataChunk
from bson.objectid import ObjectId
from pymongo import InsertOne


class ChunkModel(BaseDataModel):
    def __init__(self, db_client: object):
        super().__init__(db_client=db_client)
        self.collection = self.db_client["chunks"]

    @classmethod
    async def create_instance(cls, db_client: object):
        instance = cls(db_client)
        await instance.init_collection()
        return instance

    async def init_collection(self):
        all_collections = await self.db_client.list_collection_names()
        if "chunks" not in all_collections:
            await self.db_client.create_collection("chunks")
        
        indexes = DataChunk.get_indexes()
        for index in indexes:
            await self.collection.create_index(
                index["key"],
                name=index["name"],
                unique=index["unique"]
            )

    async def create_chunk(self, chunk: DataChunk):
        result = await self.collection.insert_one(chunk.to_dict())
        chunk.id = result.inserted_id  
        return chunk

    async def get_chunk(self, chunk_id: str):
        result = await self.collection.find_one({
            "_id": ObjectId(chunk_id)
        })
        if result is None:
            return None
        return DataChunk(**result)

    async def insert_many_chunks(self, chunks: list, batch_size: int = 100):
        for i in range(0, len(chunks), batch_size):
            batch = chunks[i:i + batch_size]
            operations = [
                InsertOne(chunk.to_dict())
                for chunk in batch
            ]
            await self.collection.bulk_write(operations)
        return len(chunks)

    async def get_chunks_by_project(self, project_id: str):
        """Fetch all chunks for a given project_id"""
        cursor = self.collection.find({"project_id": project_id})
        chunks = []
        async for document in cursor:
            chunks.append(DataChunk(**document))
        return chunks