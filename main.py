from fastapi import FastAPI
from src.routes.data import data_router
from motor.motor_asyncio import AsyncIOMotorClient
from config import get_settings
from src.stores.vectordb.VectordbProvider import VectordbProvider
from src.stores.vectordb.VectordbEnum import VectordbEnum
from src.utils.metrics import setup_metrics
from fastapi.middleware.cors import CORSMiddleware
app = FastAPI()
setup_metrics(app)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup_db_client():
    settings = get_settings()
    
    # 1. MongoDB connection
    app.mongo_conn = AsyncIOMotorClient(settings.MONGO_URL)
    app.db_client = app.mongo_conn[settings.MONGODB_DATABASE]

    # 2. VectorDB connection (FIXED: no VectordbProvider(settings))
    app.vectordb_client = VectordbProvider.create(
        provider=VectordbEnum(settings.VECTORDB),
        url=settings.VECTORDB_PATH
    )
    app.vectordb_client.connect()
    
    # 3. Ping MongoDB
    try:
        await app.mongo_conn.admin.command("ping")
        print("✅ Successfully connected to MongoDB!")
        print(f"✅ Successfully connected to VectorDB: {settings.VECTORDB}")
    except Exception as e:
        print(f"❌ Failed to connect to MongoDB: {e}")

@app.on_event("shutdown")
async def shutdown_db_client():
    app.mongo_conn.close()
    if hasattr(app, "vectordb_client") and app.vectordb_client:
        app.vectordb_client.disconnect()
    print("Connections closed.")

app.include_router(data_router)