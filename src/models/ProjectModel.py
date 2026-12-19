from src.models.BaseDataModel import BaseDataModel
from src.models.db_schemas.project import Project # <--- Updated import
from bson.objectid import ObjectId

class ProjectModel(BaseDataModel):
    def __init__(self, db_client: object):
        super().__init__(db_client=db_client)
        self.collection = self.db_client["projects"]

    @classmethod
    async def create_instance(cls,db_client:object):
        instance=cls(db_client)
        await instance.init_collection()
        return instance 
    
    async def init_collection(self):
        all_collections=await self.db_client.list_collection_names()
        if "projects" not in all_collections:
            await self.db_client.create_collection("projects")
            indexes=Project.get_indexes()
            for index in indexes:
                await self.collection.create_index(
                    index["key"],
                    name=index["name"],
                    unique=index["unique"]
                )


    async def create_or_get(self, project_id: str):
        record = await self.collection.find_one({"project_id": project_id})
        
        if record is None:
            new_project = Project(project_id=project_id)
            result = await self.collection.insert_one(new_project.model_dump(by_alias=True, exclude_none=True))
            new_project.id = result.inserted_id
            return new_project
            
        return Project(**record)

    async def get_all_projects(self, page: int = 1, page_size: int = 10):
        total_documents = await self.collection.count_documents({})
        total_pages = (total_documents + page_size - 1) // page_size
        
        cursor = self.collection.find().skip((page - 1) * page_size).limit(page_size)
        projects = []
        async for document in cursor:
            projects.append(Project(**document))
            
        return projects, total_pages