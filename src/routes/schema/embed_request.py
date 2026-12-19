from pydantic import BaseModel
from typing import Optional

class EmbedRequest(BaseModel):
    do_reset:Optional[int]=0
    project_id: str
class SearchRequest(BaseModel):
    text:str 
    limit:Optional[int]=5