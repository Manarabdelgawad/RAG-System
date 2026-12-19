from enum import Enum

class ResponseEnum(str, Enum):
    FILE_NOT_FOUND = "File not found"
    FILE_NOT_ALLOWED_EXTENSION = "Extension File not allowed"
    FILE_SIZE_EXCEEDED = "File size exceeded"
    FILE_VALDATION_SUCCESS = "File validation successful"
    FILE_UPLOAD_SUCCESS = "File uploaded successfully"
    FILE_CHUNK_ERROR="File chunks error "
