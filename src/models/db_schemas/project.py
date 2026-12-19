from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from bson.objectid import ObjectId

class Project(BaseModel):
    id: Optional[ObjectId] = Field(default=None, alias="_id")
    project_id: str

    model_config = ConfigDict(
        arbitrary_types_allowed=True, 
        populate_by_name=True
    )
    @classmethod
    def get_indexes(cls):

        return[
            {
                "key":[("project_id",1)],
                "name":"project_id_index_1",
                "unique":False
            }
        ]