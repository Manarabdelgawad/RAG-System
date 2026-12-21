# Production RAG System

An end-to-end **Retrieval-Augmented Generation (RAG)** platform built with **FastAPI, MongoDB, Qdrant, LangChain, Groq, and React**, fully containerized with **Docker Compose** and monitored with **Prometheus & Grafana**.

<img src="images-test/image.png" width="900" alt="Project Screenshot" />


## Architecture Overview

```text
Upload (PDF/DOCX/TXT)
        │
        ▼
   FastAPI Backend
        │
        ├──► MongoDB (metadata + raw chunks)
        ├──► Local Embeddings (BAAI/bge-small-en-v1.5)
        └──► Qdrant (vector storage + semantic search)
        │
        ▼
   Groq LLM (grounded answer generation)
        │
        ▼
   React UI (Nginx)
```
# Pipeline Steps
Upload — Validate extension/size and save file with unique ID.

Process — Load (PDF/DOCX/TXT) → recursive chunking → MongoDB.

Embed — Generate vectors locally → upsert into Qdrant.

Search — Semantic similarity search filtered by project_id.

Ask — Augment prompt with retrieved chunks → Groq LLM answer.

Monitor — Prometheus scrapes FastAPI /metrics, Qdrant, Node Exporter → Grafana.

# Project Structure 
```
Rag_prod/
├── src/
│   ├── controllers/          # DataController, EmbedController, LLMController
│   ├── models/               # DataChunk, Project, EmbeddingModel
│   ├── routes/               # /upload, /process, /embed, /search, /ask
│   └── stores/vectordb/      # VectorDB interface + Qdrant provider
├── view/                     # React + Vite frontend
│   ├── nginx/default.conf
│   └── Dockerfile
├── prometheus/
│   └── prometheus.yml
├── images-test/              # Screenshots for README
├── assets/uploads/           # Uploaded documents
├── main.py                   # FastAPI entrypoint
├── config.py                 # Pydantic settings
├── Dockerfile                # Backend image
├── docker-compose.yml        # Full stack orchestration
├── requirements.txt
├── .env.example
└── README.md
```

# Response output 

<img src="images-test/response.png" width="700" alt="Project Screenshot" />

# Grafana Dashboard

<img src="images-test\grafana1.jpeg" width="700" alt="Project Screenshot" />

<img src="images-test\grafana2.jpeg" width="700" alt="Project Screenshot" />


# Fastapi Docs 

<img src="images-test\fastapi-docs.jpeg" width="700" alt="Project Screenshot" />

# Start everything
```
docker compose up -d --build
```
# Services & URLs

# Service	                 URL	

React UI       	      http://localhost:5173	

FastAPI Docs          http://localhost:8000/docs	

FastAPI Metrics       http://localhost:8000/metrics

Prometheus	       http://localhost:9090	

Grafana	                http://localhost:3000	

Qdrant Dashboard	http://localhost:6333/dashboard

MongoDB	                 mongodb://localhost:27017	

# Stop everything
```
docker compose down
```

# Local Development

# Backend
```
cd D:\Rag_prod
.\venv\Scripts\Activate
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```
# Frontend
```
cd view
npm install
npm run dev
```

# Databases + Monitoring only
```
docker compose up -d mongodb qdrant prometheus grafana node-exporter
```

# API Endpoints
Method	  Endpoint          	                  Description

POST 	    /upload?project_id=500   =========>	    Upload PDF/DOCX/TXT (form-data file)

POST  	    /process	            ==========>          Chunk document and store in MongoDB

POST	     /embed	            ===========>       Embed chunks and store in Qdrant

POST	    /search?project_id=500  ===========>       Semantic search ({ "text", "limit" })

POST	    /ask?project_id=500	    ===========>         Retrieve + generate answer via Groq

GET	    /metrics                ===========>            	Prometheus metrics

# 📊 Monitoring

FastAPI: http_requests_total, http_request_duration_seconds

Prometheus targets: api:8000, qdrant:6333, node-exporter:9100

Grafana dashboards:

Node Exporter Full (1860)

FastAPI Observability (16451 / 16110)

Qdrant (24603)



# Tech Stack
Backend: FastAPI, Pydantic Settings, Motor, Qdrant Client, LangChain, SentenceTransformers, Groq

Frontend: React (Vite), Tailwind CSS, Axios, Lucide Icons

Databases: MongoDB, Qdrant

DevOps: Docker, Docker Compose, Prometheus, Grafana, Node Exporter





