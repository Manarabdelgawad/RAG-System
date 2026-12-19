import shutil
from fastapi import APIRouter, UploadFile, File, status, Request
from fastapi.responses import JSONResponse
from src.controllers.data_logic import DataController
from src.routes.schema.data import Process_Request
from src.models.enums.response_enum import ResponseEnum
from src.models.ProjectModel import ProjectModel
from src.models.ChunkModel import ChunkModel 
from src.routes.schema.embed_request import EmbedRequest, SearchRequest
from src.controllers.llm_logic import LLMController
from src.models.db_schemas.chunk import DataChunk 
from src.controllers.embed_logic import EmbedController
from src.routes.schema.embed_request import EmbedRequest


data_router = APIRouter()

@data_router.post("/upload")
async def upload_file(
    request: Request, 
    project_id: str, 
    file: UploadFile = File(...)
):
    
    project_model = await ProjectModel.create_instance(db_client=request.app.db_client)
    await project_model.create_or_get(project_id=project_id)

    controller = DataController()
    is_valid, result_signal = controller.validate_file(file=file)
    
    if not is_valid:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"signal": result_signal}
        )

    file_path, file_id, result_signal = controller.generate_unique_filepath(file.filename)
    
    with open(file_path, "wb") as f:
        shutil.copyfileobj(file.file, f)
   
    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content={
            "signal": result_signal,
            "file_path": file_path,
            "file_id": file_id
        }
    )

@data_router.post("/process")
async def process_file(request: Request, process_request: Process_Request):
    controller = DataController()
    
    try:
        # Load and Chunk
        file_content = controller.get_file_content(file_path=process_request.file_path)
        
        file_chunks = controller.process_file_content(
            file_content=file_content,
            chunk_size=process_request.chunk_size,
            overlap_size=process_request.overlap,
        )

        if not file_chunks:
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={"signal": ResponseEnum.FILE_CHUNK_ERROR.value}
            )

        db_chunks = []
        for i, chunk in enumerate(file_chunks):
            db_chunk = DataChunk(
                chunk_text=chunk.page_content,
                chunk_metadata=chunk.metadata,
                chunk_order=i,
                project_id=process_request.project_id
            )
            db_chunks.append(db_chunk)

        chunk_model = await ChunkModel.create_instance(db_client=request.app.db_client)
        
        inserted_count = await chunk_model.insert_many_chunks(chunks=db_chunks)

        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "success": True,
                "total_chunks": inserted_count,
                "message": "Chunks saved to database successfully"
            }
        )
        
    except Exception as e:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"success": False, "error": str(e)}
        )


@data_router.post("/embed")
async def embed_chunks(request: Request, embed_request: EmbedRequest):
    try:
        controller = EmbedController(
            db_client=request.app.db_client,
            vectordb_client=request.app.vectordb_client,
            collection_name="rag_chunks"
        )
        
        result = await controller.embed_project_chunks(project_id=embed_request.project_id)
        
        if not result["success"]:
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=result
            )

        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content=result
        )
        
    except Exception as e:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"success": False, "error": str(e)}
        )


@data_router.post("/search")
async def search_chunks(request: Request, search_request: SearchRequest):
    try:
        controller = EmbedController(
            db_client=request.app.db_client,
            vectordb_client=request.app.vectordb_client,
            collection_name="rag_chunks"
        )

        
        project_id = request.query_params.get("project_id")

        result = await controller.search_chunks(
            query_text=search_request.text,
            limit=search_request.limit,
            project_id=project_id
        )

        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content=result
        )

    except Exception as e:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"success": False, "error": str(e)}
        )



@data_router.post("/ask")
async def ask_question(request: Request, search_request: SearchRequest):
    try:
        embed_controller = EmbedController(
            db_client=request.app.db_client,
            vectordb_client=request.app.vectordb_client,
            collection_name="rag_chunks"
        )

        project_id = request.query_params.get("project_id")

        search_res = await embed_controller.search_chunks(
            query_text=search_request.text,
            limit=search_request.limit,
            project_id=project_id
        )

        llm_controller = LLMController()
        result = await llm_controller.generate_answer(
            query=search_request.text,
            results=search_res["results"]
        )

        if not result["success"]:
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content=result
            )

        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content=result
        )

    except Exception as e:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"success": False, "error": str(e)}
        )