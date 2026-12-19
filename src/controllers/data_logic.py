from fastapi import UploadFile
from config import get_settings
import os
import uuid
from pathlib import Path
from src.models.enums.response_enum import ResponseEnum
from langchain_community.document_loaders import TextLoader, PyPDFLoader, Docx2txtLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

class DataController:
    def __init__(self):
        settings = get_settings() 
        self.file_allowed_extentions = settings.FILE_ALLOWED_EXTENSIONS
        self.max_size_file = settings.FILE_MAX_SIZE

    def validate_file(self, file: UploadFile):
        if not file.filename:
            return False, ResponseEnum.FILE_NOT_FOUND.value

        extension = os.path.splitext(file.filename)[1].replace(".", "").lower()
        if extension not in self.file_allowed_extentions:
            return False, ResponseEnum.FILE_NOT_ALLOWED_EXTENSION.value

        if file.size > self.max_size_file * 1024 * 1024:
            return False, ResponseEnum.FILE_SIZE_EXCEEDED.value

        return True, ResponseEnum.FILE_VALDATION_SUCCESS.value

    def generate_unique_filepath(self, file_name: str):
        base_dir = Path("assets") / "uploads"
        base_dir.mkdir(parents=True, exist_ok=True)

        name, ext = os.path.splitext(file_name)
        file_id = uuid.uuid4().hex[:8]
        unique_filename = f"{file_id}{ext}"
        file_path = base_dir / unique_filename
        
        return str(file_path), str(file_id), ResponseEnum.FILE_UPLOAD_SUCCESS.value


    def get_file_loaders(self, file_path: str):
        file_ext = os.path.splitext(file_path)[1].lower()
        
        if file_ext == ".txt":
            return TextLoader(file_path, encoding="utf-8")
        elif file_ext == ".pdf":
            return PyPDFLoader(file_path) # Removed encoding
        elif file_ext == ".docx":
            return Docx2txtLoader(file_path) # Removed encoding
        else:
            raise ValueError(f"Unsupported file type: {file_ext}")

    def get_file_content(self, file_path: str):
        loaders = self.get_file_loaders(file_path=file_path)
        return loaders.load()

    def process_file_content(self, file_content: list, chunk_size: int = 100, overlap_size: int = 20):
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=overlap_size, # Fixed parameter name
            length_function=len          # Fixed typo
        )

        file_content_list = [rec.page_content for rec in file_content]
        file_meta_data = [rec.metadata for rec in file_content]
        
        chunks = text_splitter.create_documents(
            file_content_list,
            metadatas=file_meta_data
        )
        return chunks
    