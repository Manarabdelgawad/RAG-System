from abc import ABC, abstractmethod
from typing import List, Optional

class VectordbInterface(ABC):
    @abstractmethod
    def connect(self):
        pass
    @abstractmethod
    def disconnect(self):
        pass
    
    @abstractmethod
    def is_collection_existed(self,collection_name:str)->bool:
        pass
    @abstractmethod
    def delete_collection(self,collection_name:str)->dict:
        pass
    @abstractmethod
    def create_collection(self,collection_name:str,embedding_size:int, do_reset:bool=False):
        pass
    @abstractmethod
    def insert_one(self,collection_name:str,text:str,vector:list,
                   metadata:dict=None,
                   record_id:str=None):
        pass
    @abstractmethod
    def insert_many(self,collection_name:list[str],text:list[str],vector:list[str],
                    metadate:list=None,
                    record_ids=list,
                    batch_size:int=50
                    ):
        pass
    @abstractmethod
    def search_by_vector(self,collection_name:str,vector:list,limit:int):
        pass
