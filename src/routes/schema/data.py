from pydantic import BaseModel
from typing import Optional 

class Process_Request(BaseModel):
    project_id: str      
    file_path: str
    file_id: str
    filename: str
    chunk_size: Optional[int] = 200
    overlap: Optional[int] = 50
    do_reset: Optional[int] = 0